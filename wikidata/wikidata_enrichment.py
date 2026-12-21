"""
Task 6 – External knowledge base enrichment with Wikidata.

  a. Entity linking   : node name -> Wikidata QID (Wikidata Search API + disambiguation)
  b. Data retrieval   : SPARQL (https://query.wikidata.org/sparql), >= 2 properties per node
  c. Integration      : wd_* properties on the nodes, new :Actor nodes, and new
                        relationships tagged  source: 'wikidata'
  d. Reporting        : linking table (CSV/Markdown) with the reason for every choice

Run it from the notebook (section 3) or on the command line:
    python wikidata/wikidata_enrichment.py          (needs NEO4J_* env vars)

Disambiguation strategy (for the report):
  * Search with the node name, then its alias (e.g. 'Talisa Stark' -> 'Talisa Maegyr').
  * A candidate only counts if it belongs to the Game of Thrones / A Song of Ice and Fire
    universe: one of its P1441 (present in work), P1080 (from narrative universe),
    P179 (part of the series) or P8345 (media franchise) values has a label containing
    "Thrones" or "Ice and Fire", or its description mentions them / Westeros.
  * TV episodes, books, songs and seasons are rejected (several of our nodes share a
    name with an episode: "Winterfell", "Dragonstone", "Blackwater", "The Red Woman").
  * The remaining candidates are scored by how well the description fits the node's
    type (character / house / castle / battle ...); the best score wins, ties go to the
    higher search rank. MANUAL_QIDS overrides the automatic choice when needed.
"""
import os, re, json, time, csv
import requests

API = "https://www.wikidata.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"
# Wikimedia asks every client for a descriptive User-Agent with contact information;
# requests without one are rate-limited much harder (HTTP 429), especially from Colab.
HEADERS = {"User-Agent": "INF528-GoT-KnowledgeGraph/1.0 (https://github.com/turhansultan/INF528; "
                         "university course project) python-requests"}
SEARCH_SLEEP = 1.0          # seconds between search calls
_CACHE, _CACHE_FILE = {}, None

UNIVERSE_PROPS = ["P1441", "P1080", "P179", "P8345"]
UNIVERSE_WORDS = re.compile(r"thrones|ice and fire|westeros", re.I)
# rejected when an instance-of (P31) label matches, or the description says "episode"
# Only whole type names count: "A Song of Ice and Fire character" must NOT be rejected because it contains "Song".
REJECT_TYPES = re.compile(r"^(television series episode|episode|television series season|season|novel|"
                          r"literary work|written work|book|song|single|album|soundtrack album|video game|film|"
                          r"television series)$|episode", re.I)
REJECT_DESC = re.compile(r"\bepisode\b", re.I)
TYPE_WORDS = {
    "Character": re.compile(r"character|person|human|king|queen|lord|lady|knight|prince|princess", re.I),
    "House":     re.compile(r"house|family|dynasty|noble", re.I),
    "Location":  re.compile(r"castle|city|fortress|location|place|river|forest|island|stronghold|seat|capital", re.I),
    "Event":     re.compile(r"battle|war|wedding|siege|massacre|event|execution|conflict", re.I),
}

# A candidate whose description / instance-of names another kind of thing is rejected
# (e.g. searching "Balon Greyjoy" also returns House Greyjoy).
NOT_FOR = {
    "Character": re.compile(r"noble house|\bhouse\b|family|dynasty|castle|city|battle|\bwar\b|location", re.I),
    "House":     re.compile(r"\bcharacter\b|\bhuman\b|castle|battle", re.I),
    "Location":  re.compile(r"\bcharacter\b|\bhuman\b|noble house|family|battle", re.I),
    "Event":     re.compile(r"\bcharacter\b|\bhuman\b|noble house|castle", re.I),
}

# Fill in if the automatic choice is wrong (node name -> QID). Leave empty to rely on the search.
MANUAL_QIDS = {
    # 'Winterfell': 'Q...',
}


def _get(url, params, tries=8):
    """GET with polite back-off: honours Retry-After on 429 / 5xx and retries up to `tries` times."""
    for k in range(tries):
        r = requests.get(url, params=params, headers=HEADERS, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            ra = r.headers.get("Retry-After", "")
            wait = int(ra) if ra.isdigit() else min(120, 5 * 2 ** k)
            print(f"   Wikidata answered {r.status_code} - waiting {wait} s (try {k + 1}/{tries})")
            time.sleep(wait); continue
        r.raise_for_status()
        return r.json()
    r.raise_for_status()


def _load_cache(path):
    global _CACHE, _CACHE_FILE
    _CACHE_FILE = path
    if os.path.exists(path):
        _CACHE = json.load(open(path, encoding="utf-8"))


def _save_cache():
    if _CACHE_FILE:
        json.dump(_CACHE, open(_CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)


def search(term, limit=7):
    """Wikidata Search API; results are cached on disk so a re-run does not hit the API again."""
    if term in _CACHE:
        return [dict(h) for h in _CACHE[term]]
    js = _get(API, {"action": "wbsearchentities", "search": term, "language": "en",
                    "uselang": "en", "type": "item", "limit": limit, "format": "json"})
    hits = [{"qid": h["id"], "label": h.get("label", ""), "description": h.get("description", "")}
            for h in js.get("search", [])]
    _CACHE[term] = hits
    _save_cache()
    time.sleep(SEARCH_SLEEP)
    return [dict(h) for h in hits]


def get_entities(qids, props="claims|labels|descriptions"):
    out = {}
    qids = list(dict.fromkeys(qids))
    for i in range(0, len(qids), 50):
        js = _get(API, {"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]),
                        "props": props, "languages": "en", "format": "json"})
        out.update(js.get("entities", {}))
        time.sleep(0.2)
    return out


def _claim_qids(entity, prop):
    vals = []
    for c in entity.get("claims", {}).get(prop, []):
        dv = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(dv, dict) and "id" in dv:
            vals.append(dv["id"])
    return vals


def node_type(labels):
    for t in ("Character", "House", "Location", "Event"):
        if t in labels:
            return t
    return None


def link_entities(nodes, verbose=True):
    """nodes: list of dicts {name, alias, labels}. Returns list of linking rows."""
    # 1) search
    cand = {}
    for n in nodes:
        terms = [n["name"]] + ([n["alias"]] if n.get("alias") else [])
        hits, seen = [], set()
        for t in terms:
            for rank, h in enumerate(search(t)):
                if h["qid"] not in seen:
                    seen.add(h["qid"]); h["rank"] = rank + (0 if t == n["name"] else 10); h["term"] = t
                    hits.append(h)
        cand[n["name"]] = hits
    # 2) claims of every candidate, plus labels of their universe values
    ents = get_entities([h["qid"] for hs in cand.values() for h in hs])
    uni_vals = {v for e in ents.values() for p in UNIVERSE_PROPS + ["P31"] for v in _claim_qids(e, p)}
    uni_labels = {q: e.get("labels", {}).get("en", {}).get("value", "")
                  for q, e in get_entities(list(uni_vals), props="labels").items()}
    # 3) choose
    rows = []
    for n in nodes:
        t, hits = node_type(n["labels"]), cand[n["name"]]
        scored = []
        for h in hits:
            e = ents.get(h["qid"], {})
            desc = h["description"] or ""
            uni = [uni_labels.get(v, "") for p in UNIVERSE_PROPS for v in _claim_qids(e, p)]
            types = [uni_labels.get(v, "") for v in _claim_qids(e, "P31")]
            in_universe = any(UNIVERSE_WORDS.search(u) for u in uni) or bool(UNIVERSE_WORDS.search(desc))
            if not in_universe or REJECT_DESC.search(desc) or any(REJECT_TYPES.search(x) for x in types):
                continue
            text = desc + " " + " ".join(types)
            type_ok = bool(TYPE_WORDS[t].search(text))
            # a character must not be linked to a house/place and vice versa (e.g. "Balon Greyjoy" -> House Greyjoy)
            if NOT_FOR[t].search(text) or (not type_ok and h["label"].lower() not in (n["name"].lower(), (n.get("alias") or "").lower())):
                continue
            score = 2 * type_ok \
                    + (h["label"].lower() == n["name"].lower()) \
                    + (h["label"].lower() == (n.get("alias") or "").lower()) - 0.1 * h["rank"]
            scored.append((score, h))
        scored.sort(key=lambda x: -x[0])
        rejected = [f'{h["qid"]} ({h["description"] or "no description"})' for h in hits
                    if not scored or h["qid"] != scored[0][1]["qid"]]
        if n["name"] in MANUAL_QIDS:
            qid, why = MANUAL_QIDS[n["name"]], "manual override"
            label = desc = ""
        elif scored:
            best = scored[0][1]
            qid, label, desc = best["qid"], best["label"], best["description"]
            why = ("only GoT/ASOIAF candidate" if len(scored) == 1 else
                   f"{len(scored)} GoT/ASOIAF candidates; best type match ({t}) and label match")
            if len(hits) > len(scored):
                why += f"; rejected {len(hits) - len(scored)} candidate(s): outside the universe, an episode/book, or a different kind of entity"
        else:
            qid, label, desc, why = None, "", "", "no candidate from the GoT/ASOIAF universe"
        rows.append({"node": n["name"], "type": t, "qid": qid, "wikidata_label": label,
                     "wikidata_description": desc, "candidates": len(hits), "decision": why,
                     "other_candidates": "; ".join(rejected[:5])})
    # 4) one QID per node: if two nodes got the same item, keep the one whose name equals its label
    by_qid = {}
    for r in rows:
        if r["qid"]:
            by_qid.setdefault(r["qid"], []).append(r)
    for q, rs in by_qid.items():
        if len(rs) > 1:
            keep = next((r for r in rs if r["wikidata_label"].lower() == r["node"].lower()), rs[0])
            for r in rs:
                if r is not keep:
                    r.update(qid=None, decision=f"same item as {keep['node']} ({q}); left unlinked")
    if verbose:
        for r in rows:
            print(f'{r["node"]:<34} -> {r["qid"] or "-":<10} {r["decision"]}')
    return rows


# --------------------------------------------------------------------------- b. retrieval
def sparql(query):
    return _get(SPARQL, {"query": query, "format": "json"})["results"]["bindings"]


PROPS_QUERY = """
SELECT ?item ?desc
       (GROUP_CONCAT(DISTINCT ?typeLabel; separator="|")   AS ?types)
       (GROUP_CONCAT(DISTINCT ?genderLabel; separator="|") AS ?genders)
       (GROUP_CONCAT(DISTINCT ?familyLabel; separator="|") AS ?families)
       (GROUP_CONCAT(DISTINCT ?firstLabel; separator="|")  AS ?firsts)
       (GROUP_CONCAT(DISTINCT ?codLabel; separator="|")    AS ?causes)
       (GROUP_CONCAT(DISTINCT ?locLabel; separator="|")    AS ?locatedIn)
WHERE {
  VALUES ?item { %s }
  OPTIONAL { ?item schema:description ?desc FILTER(lang(?desc) = "en") }
  OPTIONAL { ?item wdt:P31  ?type.   ?type   rdfs:label ?typeLabel   FILTER(lang(?typeLabel) = "en") }
  OPTIONAL { ?item wdt:P21  ?gender. ?gender rdfs:label ?genderLabel FILTER(lang(?genderLabel) = "en") }
  OPTIONAL { ?item wdt:P53  ?family. ?family rdfs:label ?familyLabel FILTER(lang(?familyLabel) = "en") }
  OPTIONAL { ?item wdt:P4584 ?first. ?first  rdfs:label ?firstLabel  FILTER(lang(?firstLabel) = "en") }
  OPTIONAL { ?item wdt:P509 ?cod.    ?cod    rdfs:label ?codLabel    FILTER(lang(?codLabel) = "en") }
  OPTIONAL { ?item wdt:P131 ?loc.    ?loc    rdfs:label ?locLabel    FILTER(lang(?locLabel) = "en") }
}
GROUP BY ?item ?desc
"""

ACTOR_QUERY = """
SELECT ?item ?actor ?actorLabel ?birth ?countryLabel WHERE {
  VALUES ?item { %s }
  ?item wdt:P175 ?actor .
  OPTIONAL { ?actor wdt:P569 ?birth }
  OPTIONAL { ?actor wdt:P27 ?country }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""

KIN_QUERY = """
SELECT ?item ?p ?other WHERE {
  VALUES ?item  { %s }
  VALUES ?other { %s }
  VALUES ?p { wdt:P22 wdt:P25 wdt:P3373 wdt:P26 }
  ?item ?p ?other .
}
"""


def retrieve(qids):
    vals = " ".join("wd:" + q for q in qids)
    props = {}
    for b in sparql(PROPS_QUERY % vals):
        q = b["item"]["value"].rsplit("/", 1)[1]
        g = lambda k: [x for x in b.get(k, {}).get("value", "").split("|") if x]
        props[q] = {"wd_description": b.get("desc", {}).get("value"),
                    "wd_instance_of": g("types"), "wd_gender": (g("genders") or [None])[0],
                    "wd_family": g("families"), "wd_first_appearance": (g("firsts") or [None])[0],
                    "wd_cause_of_death": g("causes"), "wd_located_in": g("locatedIn")}
    actors = []
    for b in sparql(ACTOR_QUERY % vals):
        actors.append({"item": b["item"]["value"].rsplit("/", 1)[1],
                       "actor_qid": b["actor"]["value"].rsplit("/", 1)[1],
                       "actor_name": b["actorLabel"]["value"],
                       "birth_date": b.get("birth", {}).get("value", "")[:10] or None,
                       "country": b.get("countryLabel", {}).get("value")})
    kin = []
    for b in sparql(KIN_QUERY % (vals, vals)):
        kin.append({"item": b["item"]["value"].rsplit("/", 1)[1],
                    "prop": b["p"]["value"].rsplit("/", 1)[1],
                    "other": b["other"]["value"].rsplit("/", 1)[1]})
    return props, actors, kin


# --------------------------------------------------------------------------- c. integration
WD_NODE_PROPS = ["wikidata_id", "wikidata_url", "wd_description", "wd_instance_of", "wd_gender", "wd_family",
                 "wd_first_appearance", "wd_cause_of_death", "wd_located_in"]


def reset_wikidata(driver, database=None):
    """Removes everything a previous enrichment run added, so the run can be repeated safely."""
    with driver.session(database=database) as s:
        s.run("MATCH ()-[r]->() WHERE r.source = 'wikidata' DELETE r")
        s.run("MATCH (x) WHERE 'Actor' IN labels(x) DETACH DELETE x")
        s.run("MATCH ()-[r]->() WHERE r.wikidata_confirmed IS NOT NULL REMOVE r.wikidata_confirmed")
        s.run("MATCH (n) WHERE n.wikidata_id IS NOT NULL REMOVE " + ", ".join("n." + p for p in WD_NODE_PROPS))


def integrate(driver, rows, props, actors, kin, database=None):
    reset_wikidata(driver, database)
    linked = {r["qid"]: r["node"] for r in rows if r["qid"]}
    stats = {"nodes_enriched": 0, "actors": 0, "played_by": 0, "kin_new": 0, "kin_confirmed": 0}
    with driver.session(database=database) as s:
        for q, name in linked.items():
            p = {k: v for k, v in props.get(q, {}).items() if v not in (None, [], "")}
            s.run("""MATCH (n {name:$name}) WHERE NOT n:Resource
                     SET n.wikidata_id = $qid, n.wikidata_url = 'https://www.wikidata.org/wiki/' + $qid, n += $p""",
                  name=name, qid=q, p=p)
            stats["nodes_enriched"] += 1
        for a in actors:
            if a["item"] not in linked:
                continue
            res = s.run("""
                MATCH (c:Character {name:$cname})
                MERGE (x:Actor {wikidata_id:$aq})
                ON CREATE SET x.name = $aname, x.birth_date = CASE WHEN $birth IS NULL THEN null ELSE date($birth) END,
                              x.country_of_citizenship = $country, x.source = 'wikidata',
                              x.wikidata_url = 'https://www.wikidata.org/wiki/' + $aq
                WITH c, x
                OPTIONAL MATCH (cls:Class {name:'Actor'})
                FOREACH (_ IN CASE WHEN cls IS NULL THEN [] ELSE [1] END |
                    MERGE (x)-[i:INSTANCE_OF]->(cls) ON CREATE SET i.inferred = false, i.source = 'wikidata')
                MERGE (c)-[r:PLAYED_BY]->(x)
                ON CREATE SET r.inferred = false, r.source = 'wikidata', r.wikidata_property = 'P175'
                RETURN count(r) AS n""", cname=linked[a["item"]], aq=a["actor_qid"], aname=a["actor_name"],
                birth=a["birth_date"], country=a["country"]).single()["n"]
            stats["played_by"] += res
        stats["actors"] = s.run("MATCH (x:Actor) RETURN count(x) AS n").single()["n"]
        # kinship: P22 father / P25 mother -> PARENT_OF (parent -> child); P3373 sibling; P26 spouse
        done = set()
        for k in kin:
            a, b, prop = linked.get(k["item"]), linked.get(k["other"]), k["prop"]
            if not a or not b or a == b:
                continue
            if prop in ("P22", "P25"):
                start, end, rel, undirected = b, a, "PARENT_OF", False
            else:
                start, end, rel, undirected = a, b, {"P3373": "SIBLING_OF", "P26": "MARRIED_TO"}[prop], True
            key = (rel,) + (tuple(sorted((start, end))) if undirected else (start, end))
            if key in done:          # Wikidata states symmetric facts on both items
                continue
            done.add(key)
            pattern = f"(x)-[r:{rel}]-(y)" if undirected else f"(x)-[r:{rel}]->(y)"
            existing = s.run(f"""MATCH (x:Character {{name:$a}}), (y:Character {{name:$b}})
                                 OPTIONAL MATCH {pattern}
                                 WITH x, y, collect(r) AS rs
                                 FOREACH (r IN rs | SET r.wikidata_confirmed = true)
                                 RETURN size(rs) AS n""", a=start, b=end).single()
            if existing and existing["n"] > 0:
                stats["kin_confirmed"] += 1
            elif existing is not None:
                s.run(f"""MATCH (x:Character {{name:$a}}), (y:Character {{name:$b}})
                          CREATE (x)-[r:{rel} {{inferred:false, source:'wikidata', wikidata_property:$p}}]->(y)""",
                      a=start, b=end, p=prop)
                stats["kin_new"] += 1
    return stats


def nodes_from_graph(driver, database=None):
    with driver.session(database=database) as s:
        return s.run("""MATCH (n) WHERE NOT n:Resource AND NOT 'Actor' IN labels(n) AND n.name IS NOT NULL
                        WITH n.name AS name, n.alias AS alias, labels(n) AS labels
                        RETURN name, alias, labels ORDER BY labels[0], name""").data()


def save_table(rows, folder):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "wikidata_linking_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with open(os.path.join(folder, "wikidata_linking_table.md"), "w", encoding="utf-8") as f:
        f.write("| Node | Type | Wikidata QID | Wikidata label | Decision |\n|---|---|---|---|---|\n")
        for r in rows:
            q = f'[{r["qid"]}](https://www.wikidata.org/wiki/{r["qid"]})' if r["qid"] else "–"
            f.write(f'| {r["node"]} | {r["type"]} | {q} | {r["wikidata_label"]} | {r["decision"]} |\n')


def enrich(driver, out_folder, database=None):
    os.makedirs(out_folder, exist_ok=True)
    _load_cache(os.path.join(out_folder, "search_cache.json"))
    nodes = nodes_from_graph(driver, database)
    print(f"Linking {len(nodes)} nodes ...")
    rows = link_entities(nodes)
    save_table(rows, out_folder)
    qids = [r["qid"] for r in rows if r["qid"]]
    print(f"Linked {len(qids)}/{len(rows)} nodes. Retrieving properties with SPARQL ...")
    props, actors, kin = retrieve(qids)
    with open(os.path.join(out_folder, "wikidata_raw.json"), "w", encoding="utf-8") as f:
        json.dump({"props": props, "actors": actors, "kin": kin}, f, ensure_ascii=False, indent=1)
    stats = integrate(driver, rows, props, actors, kin, database)
    print("Integration:", stats)
    return rows, stats


if __name__ == "__main__":
    from neo4j import GraphDatabase
    drv = GraphDatabase.driver(os.environ["NEO4J_URI"],
                               auth=(os.environ.get("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]))
    here = os.path.dirname(os.path.abspath(__file__))
    enrich(drv, os.path.join(here, "output"))
    drv.close()

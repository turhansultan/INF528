"""Wikidata entity linking, data retrieval and integration.

    python -m src.wikidata link       # search candidates, resolve, write wikidata/links.tsv
    python -m src.wikidata fetch      # retrieve properties/relations for linked QIDs
    python -m src.wikidata integrate  # add them to Neo4j (source: "wikidata")

Every SPARQL response is cached under wikidata/raw/ so that `integrate` can be rerun
offline (set WIKIDATA_OFFLINE=1 to forbid network access and use only the cache).
"""
import csv
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from .db import DATABASE, ROOT, connect, statements

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "INF528-HogwartsGraphRAG/1.0 (Galatasaray University course project)"
WD = ROOT / "wikidata"
RAW = WD / "raw"
WIZARDING_WORLD = "Q30739117"   # media franchise of the Harry Potter books and films
HP_WORDS = ("harry potter", "wizarding world", "fantastic beasts", "hogwarts")

# Ambiguities resolved by hand after inspecting the candidate list (see wikidata/candidates.json).
OVERRIDES = json.loads((WD / "overrides.json").read_text(encoding="utf-8")) if (WD / "overrides.json").exists() else {}

LINK_CLASSES = ("Student", "Staff", "Headmaster", "Founder", "Person", "Ghost",
                "House", "School", "Organization", "Subject")


def sparql(query, tag):
    """POST a SPARQL query, cache the raw JSON response by tag + query hash."""
    RAW.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(query.encode()).hexdigest()[:10]
    path = RAW / f"{tag}_{key}.json"
    live = os.getenv("WIKIDATA_LIVE") == "1"
    offline = os.getenv("WIKIDATA_OFFLINE") == "1"
    if live and offline:
        raise ValueError("Choose either WIKIDATA_LIVE or WIKIDATA_OFFLINE.")
    if path.exists() and not live:
        return json.loads(path.read_text(encoding="utf-8"))["results"]["bindings"]
    if offline:
        raise FileNotFoundError(f"No cached response for {tag}; unset WIKIDATA_OFFLINE")
    body = urllib.parse.urlencode({"query": query}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        "User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                payload = json.load(resp)
            break
        except urllib.error.HTTPError as err:          # 429/5xx: back off and retry
            if err.code not in (429, 500, 502, 503, 504) or attempt == 4:
                raise
            time.sleep(int(err.headers.get("Retry-After", 0) or 0) or 5 * (attempt + 1))
    payload["retrieved"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    payload["query"] = query
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    time.sleep(1.0)                                    # be polite to the public endpoint
    return payload["results"]["bindings"]


def val(row, key):
    v = row.get(key, {}).get("value")
    return v.rsplit("/", 1)[-1] if v and v.startswith("http://www.wikidata.org/entity/") else v


def nodes_to_link():
    with (ROOT / "data" / "entities.tsv").open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r["class"] in LINK_CLASSES]


CANDIDATE_QUERY = """
SELECT ?item ?label ?desc ?ord (GROUP_CONCAT(DISTINCT ?franchise; separator=" ") AS ?franchises)
       (GROUP_CONCAT(DISTINCT ?typeLabel; separator="; ") AS ?types) WHERE {
  SERVICE wikibase:mwapi {
    bd:serviceParam wikibase:endpoint "www.wikidata.org"; wikibase:api "EntitySearch";
                    mwapi:search "%s"; mwapi:language "en"; mwapi:limit "12" .
    ?item wikibase:apiOutputItem mwapi:item . ?ord wikibase:apiOrdinal true . }
  OPTIONAL { ?item rdfs:label ?label FILTER(lang(?label) = "en") }
  OPTIONAL { ?item schema:description ?desc FILTER(lang(?desc) = "en") }
  OPTIONAL { ?item wdt:P8345 ?franchise }
  OPTIONAL { ?item wdt:P31 ?type . ?type rdfs:label ?typeLabel FILTER(lang(?typeLabel) = "en") }
} GROUP BY ?item ?label ?desc ?ord ORDER BY ?ord
"""


def candidates(term):
    rows = sparql(CANDIDATE_QUERY % term.replace('"', '\\"'), "search")
    out = []
    for r in rows:
        desc = (val(r, "desc") or "")
        in_ww = WIZARDING_WORLD in (val(r, "franchises") or "") or any(w in desc.lower() for w in HP_WORDS)
        out.append({"qid": val(r, "item"), "label": val(r, "label"), "description": desc,
                    "types": val(r, "types"), "rank": int(val(r, "ord")), "in_wizarding_world": in_ww})
    return out


def link():
    """Rule: keep candidates from the Wizarding World; prefer an exact label match,
    then the search rank. A node with several in-universe exact matches is flagged."""
    report, rows = {}, []
    for n in nodes_to_link():
        terms = [n["name"]] + ([n["alias"]] if n["alias"] else [])
        cands = []
        for t in terms:
            for c in candidates(t):
                if c["qid"] not in {x["qid"] for x in cands}:
                    cands.append(c)
        ww = [c for c in cands if c["in_wizarding_world"]]
        exact = [c for c in ww if (c["label"] or "").lower() in {t.lower() for t in terms}]
        pool = exact or ww
        choice, method = (pool[0], "exact label" if exact else "first in-universe hit") if pool else (None, "none")
        if len(exact) > 1:
            method = f"ambiguous: {len(exact)} exact in-universe matches"
        if n["id"] in OVERRIDES:
            o = OVERRIDES[n["id"]]
            choice = next((c for c in cands if c["qid"] == o["qid"]), {"qid": o["qid"], "label": o.get("label"), "description": ""})
            method = "manual: " + o["reason"]
        report[n["id"]] = {"name": n["name"], "candidates": cands[:8], "method": method,
                           "qid": choice["qid"] if choice else None}
        rows.append([n["id"], n["name"], n["class"], choice["qid"] if choice else "",
                     (choice or {}).get("label") or "", (choice or {}).get("description") or "", method])
        print(f"{n['name']:<32} {rows[-1][3]:<11} {method}")
    (WD / "candidates.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    with (WD / "links.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "name", "class", "qid", "wikidata_label", "wikidata_description", "method"])
        w.writerows(rows)


def linked():
    with (WD / "links.tsv").open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r["qid"]]


DETAIL_QUERY = """
SELECT ?item ?label ?desc ?genderLabel ?birthplaceLabel ?familyLabel ?founderLabel ?inception
       (COUNT(DISTINCT ?work) AS ?works) (GROUP_CONCAT(DISTINCT ?typeLabel; separator="; ") AS ?types) WHERE {
  VALUES ?item { %s }
  OPTIONAL { ?item rdfs:label ?label FILTER(lang(?label) = "en") }
  OPTIONAL { ?item wdt:P31 ?type . ?type rdfs:label ?typeLabel FILTER(lang(?typeLabel) = "en") }
  OPTIONAL { ?item schema:description ?desc FILTER(lang(?desc) = "en") }
  OPTIONAL { ?item wdt:P21 ?gender . ?gender rdfs:label ?genderLabel FILTER(lang(?genderLabel) = "en") }
  OPTIONAL { ?item wdt:P19 ?birthplace . ?birthplace rdfs:label ?birthplaceLabel FILTER(lang(?birthplaceLabel) = "en") }
  OPTIONAL { ?item wdt:P53 ?family . ?family rdfs:label ?familyLabel FILTER(lang(?familyLabel) = "en") }
  OPTIONAL { ?item wdt:P112 ?founder . ?founder rdfs:label ?founderLabel FILTER(lang(?founderLabel) = "en") }
  OPTIONAL { ?item wdt:P571 ?inception }
  OPTIONAL { ?item wdt:P1441 ?work }
} GROUP BY ?item ?label ?desc ?genderLabel ?birthplaceLabel ?familyLabel ?founderLabel ?inception
"""

# Wikidata property -> our relationship type (subject -> object), symmetric flag
REL_MAP = {"P22": ("CHILD_OF", False), "P25": ("CHILD_OF", False), "P26": ("MARRIED_TO", True),
           "P3373": ("SIBLING_OF", True), "P463": ("MEMBER", False), "P7047": ("ENEMY_OF", True)}

RELATION_QUERY = """
SELECT ?item ?prop ?target ?targetLabel WHERE {
  VALUES ?item { %s }
  VALUES ?prop { %s }
  ?item ?direct ?target . ?p wikibase:directClaim ?direct . BIND(STRAFTER(STR(?p), "entity/") AS ?prop)
  OPTIONAL { ?target rdfs:label ?targetLabel FILTER(lang(?targetLabel) = "en") }
}
"""

PERFORMER_QUERY = """
SELECT ?item ?actor ?actorLabel WHERE {
  VALUES ?item { %s }
  ?item wdt:P175 ?actor .
  ?actor wdt:P31 wd:Q5 .
  OPTIONAL { ?actor rdfs:label ?actorLabel FILTER(lang(?actorLabel) = "en") }
}
"""


def chunks(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def fetch():
    links = linked()
    qids = sorted({r["qid"] for r in links})
    details, relations, performers = {}, [], []
    for part in chunks(qids, 40):
        values = " ".join(f"wd:{q}" for q in part)
        for r in sparql(DETAIL_QUERY % values, "details"):
            q = val(r, "item")
            d = details.setdefault(q, {"label": None, "instance_of": set(), "description": None, "gender": set(), "place_of_birth": set(),
                                       "family": set(), "founded_by": set(), "inception": None, "work_count": 0})
            d["description"] = d["description"] or val(r, "desc")
            d["label"] = d["label"] or val(r, "label")
            d["instance_of"].update(x for x in (val(r, "types") or "").split("; ") if x)
            for k, col in (("gender", "genderLabel"), ("place_of_birth", "birthplaceLabel"),
                           ("family", "familyLabel"), ("founded_by", "founderLabel")):
                if val(r, col):
                    d[k].add(val(r, col))
            d["inception"] = d["inception"] or (val(r, "inception") or "")[:4] or None
            d["work_count"] = max(d["work_count"], int(val(r, "works") or 0))
        props = " ".join(f'"{p}"' for p in REL_MAP)
        relations += [{"item": val(r, "item"), "prop": val(r, "prop"), "target": val(r, "target"),
                       "target_label": val(r, "targetLabel")} for r in sparql(RELATION_QUERY % (values, props), "relations")]
        performers += [{"item": val(r, "item"), "actor": val(r, "actor"), "actor_label": val(r, "actorLabel")}
                       for r in sparql(PERFORMER_QUERY % values, "performers")]
    details = {q: {k: (sorted(v) if isinstance(v, set) else v) for k, v in d.items()} for q, d in details.items()}
    out = {"retrieved_from": ENDPOINT, "details": details, "relations": relations, "performers": performers}
    (WD / "retrieved.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(details), "items,", len(relations), "relation statements,", len(performers), "performer statements")


def integrate(driver, database=DATABASE):
    data = json.loads((WD / "retrieved.json").read_text(encoding="utf-8"))
    links = linked()
    by_qid = {r["qid"]: r["id"] for r in links}
    if len(links) != len(nodes_to_link()) or len(by_qid) != len(links):
        raise ValueError("Each main node must have its own QID.")
    stats = {"linked_nodes": len(links), "node_properties_set": 0, "actors_created": 0,
             "portrayed_by": 0, "relations_added": {}, "relations_confirmed": {"explicit": 0, "inferred": 0},
             "relations_outside_graph": 0}
    added_examples, confirmed_examples, seen_pairs = [], [], set()
    with driver.session(database=database) as s, s.begin_transaction() as tx:
        for r in links:
            d = data["details"].get(r["qid"], {})
            props = {"wikidata_id": r["qid"], "wd_label": d.get("label"),
                     "wd_instance_of": d.get("instance_of") or None,
                     "wd_description": d.get("description"),
                     "wd_gender": ", ".join(d.get("gender") or []) or None,
                     "wd_place_of_birth": ", ".join(d.get("place_of_birth") or []) or None,
                     "wd_family": ", ".join(d.get("family") or []) or None,
                     "wd_founded_by": ", ".join(d.get("founded_by") or []) or None,
                     "wd_inception": d.get("inception"),
                     "wd_work_count": d.get("work_count") or None}
            props = {k: v for k, v in props.items() if v is not None}
            if sum(k.startswith("wd_") for k in props) < 2:
                raise ValueError(f"Missing enrichment for {r['id']}")
            match = tx.run("MATCH (n {id: $id}) WHERE NOT n:Class SET n += $props RETURN count(n)",
                           id=r["id"], props=props).single()[0]
            if match != 1:
                raise ValueError(f"Expected one node for {r['id']}")
            stats["node_properties_set"] += len(props)
        for p in data["performers"]:
            if p["item"] not in by_qid or not p["actor_label"]:
                continue
            c = tx.run("""
                MATCH (c {id: $cid}) WHERE NOT c:Class
                MERGE (a:Actor {wikidata_id: $aqid})
                ON CREATE SET a.name = $name, a.id = 'wd_' + $aqid, a.source = 'wikidata'
                MERGE (c)-[r:PORTRAYED_BY]->(a)
                ON CREATE SET r.source = 'wikidata', r.inferred = false, r.wikidata_property = 'P175'
                """, cid=by_qid[p["item"]], aqid=p["actor"], name=p["actor_label"]).consume().counters
            stats["actors_created"] += c.nodes_created
            stats["portrayed_by"] += c.relationships_created
        for rel in data["relations"]:
            a, b = by_qid.get(rel["item"]), by_qid.get(rel["target"])
            if not a or not b:
                stats["relations_outside_graph"] += 1
                continue
            rtype, symmetric = REL_MAP[rel["prop"]]
            if rtype == "MEMBER":
                cls = tx.run("MATCH (t {id: $b}) RETURN labels(t) AS l", b=b).single()["l"]
                rtype = "MEMBER_OF" if "House" in cls else "BELONGS_TO" if "Organization" in cls else None
                if rtype is None:
                    continue
            pattern = "-[x:%s]-" if symmetric else "-[x:%s]->"
            existing = tx.run(f"MATCH (a {{id: $a}}){pattern % rtype}(b {{id: $b}}) "
                              "RETURN x.inferred AS inferred, x.source AS source", a=a, b=b).data()
            pair = (rtype, *sorted((a, b))) if symmetric else (rtype, a, b)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            if existing:
                kinds = {"wikidata" if e["source"] == "wikidata" else "inferred" if e["inferred"] else "explicit"
                         for e in existing}
                for k in kinds - {"wikidata"}:
                    stats["relations_confirmed"][k] += 1
                    confirmed_examples.append([a, rtype, b, k, rel["prop"]])
                continue
            # Only add relations whose signature passes the ontology (domain/range check).
            ok = tx.run(f"""
                MATCH (a {{id: $a}}), (b {{id: $b}}), (p:Property {{name: '{rtype}'}})-[:DOMAIN]->(d), (p)-[:RANGE]->(v)
                RETURN EXISTS {{ (a)-[:INSTANCE_OF]->()-[:SUBCLASS_OF*0..]->(d) }}
                   AND EXISTS {{ (b)-[:INSTANCE_OF]->()-[:SUBCLASS_OF*0..]->(v) }} AS ok""", a=a, b=b).single()["ok"]
            if not ok:
                continue
            tx.run(f"MATCH (a {{id: $a}}), (b {{id: $b}}) CREATE (a)-[:{rtype} "
                   "{source: 'wikidata', inferred: false, wikidata_property: $p}]->(b)", a=a, b=b, p=rel["prop"]).consume()
            stats["relations_added"][rtype] = stats["relations_added"].get(rtype, 0) + 1
            added_examples.append([a, rtype, b, rel["prop"]])
        # Type the new Actor nodes and re-check every relationship against the ontology.
        stats["actor_instance_of"] = tx.run(statements("instances")[0]).consume().counters.relationships_created
        stats["violations_after_wikidata"] = tx.run(statements("validate")[0]).data()
        if stats["violations_after_wikidata"]:
            raise ValueError(f"Domain/range violations after Wikidata: {stats['violations_after_wikidata']}")
        tx.commit()
    stats["relations_added_total"] = sum(stats["relations_added"].values())
    stats["added"] = added_examples
    stats["confirmed"] = confirmed_examples
    with driver.session(database=database) as s:
        stats["coverage"] = s.run("""
            MATCH (n) WHERE n.wikidata_id IS NOT NULL AND NOT n:Actor
            WITH n, size([k IN keys(n) WHERE k STARTS WITH 'wd_']) AS extra
            RETURN min(extra) AS min_wd_properties, avg(extra) AS avg_wd_properties,
                   sum(CASE WHEN extra >= 2 THEN 1 ELSE 0 END) AS nodes_with_2plus, count(n) AS linked""").single().data()
        actors = s.run("MATCH (a:Actor) RETURN a.id, a.name, a.wikidata_id ORDER BY a.name, a.id").values()
    with (WD / "actors.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "name", "qid"])
        w.writerows(actors)
    lines = ["# Wikidata matching", "", "The main table lists the original entities. "
             "[actors.tsv](actors.tsv) lists the additional human performers from P175. "
             "The query has no film or year filter.", "",
             "| Node | Class | QID | Method |", "|---|---|---|---|"]
    for r in links:
        lines.append(f"| {r['name']} | {r['class']} | [{r['qid']}](https://www.wikidata.org/wiki/{r['qid']}) | {r['method']} |")
    (WD / "links.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return stats


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("link", "all"):
        link()
    if cmd in ("fetch", "all"):
        fetch()
    if cmd in ("integrate", "all"):
        with connect() as driver:
            result = integrate(driver)
        (ROOT / "results" / "wikidata_audit.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k not in ("added", "confirmed")}, indent=1))

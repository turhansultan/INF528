"""
INF 528 - Final Project: Live Wikidata Entity Linking, SPARQL Retrieval & Neo4j Integration
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Modes:
  python wikidata/enrich_from_wikidata.py --fetch-only     # Query live Wikidata SPARQL & save JSON/MD/Cypher
  python wikidata/enrich_from_wikidata.py --apply-neo4j    # Apply saved Wikidata enrichment into local Neo4j
  python wikidata/enrich_from_wikidata.py                  # Both fetch & apply to Neo4j
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

ROOT_DIR = Path(__file__).resolve().parent.parent
WIKIDATA_DIR = ROOT_DIR / "wikidata"
OUT_JSON = WIKIDATA_DIR / "wikidata_entities.json"
OUT_TABLE_MD = WIKIDATA_DIR / "entity_linking_table.md"
OUT_CYPHER = ROOT_DIR / "cypher" / "04_wikidata_enrichment.cypher"
OUT_SUMMARY = ROOT_DIR / "outputs" / "wikidata_enrichment_summary.json"

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"

# ---------------------------------------------------------------------------
# Verified Entity Linking Registry (32 Major Nodes -> Wikidata QID)
# Includes explicit disambiguation notes for ambiguous names (Section 6d)
# ---------------------------------------------------------------------------
ENTITY_LINKS = [
    # Star (1)
    {"name": "Sun", "label": "Star", "qid": "Q525",
     "disambiguation": "Verified via P31=G-type main-sequence star (excluded UK newspaper 'The Sun' Q208875 and Sun Microsystems Q14647)."},
    # Planets (8)
    {"name": "Mercury", "label": "Planet", "qid": "Q308",
     "disambiguation": "Verified via P31=inferior/inner planet (excluded chemical element mercury Q925 and Roman deity Q1150)."},
    {"name": "Venus", "label": "Planet", "qid": "Q313",
     "disambiguation": "Verified via P31=inner planet (excluded Roman goddess Venus Q47652)."},
    {"name": "Earth", "label": "Planet", "qid": "Q2",
     "disambiguation": "Verified via P31=terrestrial planet (excluded classical element earth and soil)."},
    {"name": "Mars", "label": "Planet", "qid": "Q111",
     "disambiguation": "Verified via P31=superior/inner planet (excluded Roman god Mars Q112 and Mars Inc. Q220780)."},
    {"name": "Jupiter", "label": "Planet", "qid": "Q319",
     "disambiguation": "Verified via P31=gas giant (excluded Roman god Jupiter Q4649)."},
    {"name": "Saturn", "label": "Planet", "qid": "Q193",
     "disambiguation": "Verified via P31=gas giant (excluded Roman god Q134388 and Sega Saturn console)."},
    {"name": "Uranus", "label": "Planet", "qid": "Q324",
     "disambiguation": "Verified via P31=ice giant (excluded Greek primordial deity Uranus Q79999)."},
    {"name": "Neptune", "label": "Planet", "qid": "Q332",
     "disambiguation": "Verified via P31=ice giant (excluded Roman god Neptune Q3954)."},
    # Dwarf Planets (2)
    {"name": "Ceres", "label": "DwarfPlanet", "qid": "Q596",
     "disambiguation": "Verified via P31=dwarf planet in Asteroid Belt (excluded Roman goddess Ceres Q32102)."},
    {"name": "Pluto", "label": "DwarfPlanet", "qid": "Q339",
     "disambiguation": "Verified via P31=dwarf planet (excluded Disney character Pluto Q19037 and Roman deity Q152262)."},
    # Moons (12)
    {"name": "Moon", "label": "Moon", "qid": "Q405",
     "disambiguation": "Verified via P397=Earth (excluded generic 'natural satellite' class Q2537 and 2009 film 'Moon' Q26751)."},
    {"name": "Phobos", "label": "Moon", "qid": "Q7547",
     "disambiguation": "Verified via P397=Mars (excluded Greek deity Phobos Q105019)."},
    {"name": "Deimos", "label": "Moon", "qid": "Q7548",
     "disambiguation": "Verified via P397=Mars (excluded Greek deity Deimos Q106240)."},
    {"name": "Io", "label": "Moon", "qid": "Q3123",
     "disambiguation": "Verified via P397=Jupiter (excluded Greek mythological nymph Io Q179014)."},
    {"name": "Europa", "label": "Moon", "qid": "Q3143",
     "disambiguation": "Verified via P397=Jupiter (excluded continent Europe Q46 and mythological Europa Q165170)."},
    {"name": "Ganymede", "label": "Moon", "qid": "Q3169",
     "disambiguation": "Verified via P397=Jupiter (excluded mythological hero Ganymede Q131581)."},
    {"name": "Callisto", "label": "Moon", "qid": "Q3134",
     "disambiguation": "Verified via P397=Jupiter (excluded mythological nymph Callisto Q193005)."},
    {"name": "Titan", "label": "Moon", "qid": "Q2565",
     "disambiguation": "Verified via P397=Saturn (excluded Greek Titans Q45713 and Titan rocket family)."},
    {"name": "Enceladus", "label": "Moon", "qid": "Q3303",
     "disambiguation": "Verified via P397=Saturn (excluded mythological giant Enceladus Q190150)."},
    {"name": "Rhea", "label": "Moon", "qid": "Q15050",
     "disambiguation": "Verified via P397=Saturn (excluded Greek Titaness Rhea Q108280 and flightless bird genus Q19184)."},
    {"name": "Triton", "label": "Moon", "qid": "Q3359",
     "disambiguation": "Verified via P397=Neptune (excluded Greek sea god Triton Q161259)."},
    {"name": "Charon", "label": "Moon", "qid": "Q6604",
     "disambiguation": "Verified via P397=Pluto (excluded mythological ferryman Charon Q6612)."},
    # Space Missions (9)
    {"name": "Apollo 11", "label": "SpaceMission", "qid": "Q43653",
     "disambiguation": "Verified via P31=human spaceflight / lunar landing (excluded 2019 documentary film Q59551535)."},
    {"name": "Mariner 10", "label": "SpaceMission", "qid": "Q59131",
     "disambiguation": "Verified via Wikipedia wikibase_item & P31=space probe (excluded flight spare Q123496887)."},
    {"name": "Voyager 1", "label": "SpaceMission", "qid": "Q48469",
     "disambiguation": "Verified via P31=space probe & P247 COSPAR ID 1977-084A."},
    {"name": "Voyager 2", "label": "SpaceMission", "qid": "Q48475",
     "disambiguation": "Verified via Wikipedia wikibase_item, P31=space probe & P247 COSPAR ID 1977-076A."},
    {"name": "Galileo", "label": "SpaceMission", "qid": "Q105425030",
     "disambiguation": "Verified via Wikipedia wikibase_item (NASA space probe to Jupiter; excluded astronomer Galileo Galilei Q307, Galileo project Q182008, and EU GNSS Q193701)."},
    {"name": "Cassini-Huygens", "label": "SpaceMission", "qid": "Q165585",
     "disambiguation": "Verified via Wikipedia wikibase_item (Saturn mission; distinguished from Huygens lander Q182994)."},
    {"name": "MESSENGER", "label": "SpaceMission", "qid": "Q182539",
     "disambiguation": "Verified via Wikipedia wikibase_item (NASA Mercury orbiter; excluded Lois Lowry novel Q3794663 and Facebook Messenger Q151935)."},
    {"name": "New Horizons", "label": "SpaceMission", "qid": "Q48461",
     "disambiguation": "Verified via P31=space probe to Pluto (excluded musical albums and video games)."},
    {"name": "Juno", "label": "SpaceMission", "qid": "Q48546",
     "disambiguation": "Verified via P31=space probe to Jupiter (excluded Roman goddess Q125046, 2007 film Q215826, and asteroid 3 Juno Q107556)."},
]


def run_sparql(query: str) -> list[dict]:
    params = urllib.parse.urlencode({"query": query, "format": "json"})
    url = f"{SPARQL_ENDPOINT}?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/sparql-results+json",
            "User-Agent": "INF528-GSU-SolarSystemKG-FinalProject/1.0 (https://github.com/SB1lal/Solar-System-KG)",
        },
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("results", {}).get("bindings", [])


def qid_from_uri(uri: str | None) -> str | None:
    if not uri:
        return None
    return uri.rsplit("/", 1)[-1]


def to_float(val: str | None) -> float | None:
    if val is None:
        return None
    try:
        return round(float(val), 4)
    except (ValueError, TypeError):
        return None


def clean_iso_date(val: str | None) -> str | None:
    if not val or val.startswith("http"):
        return None
    s = val.lstrip("+")[:10]
    if len(s) == 10 and s[4] == "-" and s[7] == "-" and s[:4].isdigit():
        return s
    return None


def fetch_wikidata() -> dict:
    celestial_qids = [e["qid"] for e in ENTITY_LINKS if e["label"] != "SpaceMission"]
    mission_qids = [e["qid"] for e in ENTITY_LINKS if e["label"] == "SpaceMission"]

    # 1. Fetch Celestial Body scalar properties using normalized SI units where available
    q_celestial = f"""
    SELECT ?item ?itemLabel ?itemDescription
           (SAMPLE(?ecc) AS ?eccentricity)
           (SAMPLE(?grav) AS ?surface_gravity)
           (SAMPLE(?dens_si) AS ?density_kgm3)
           (SAMPLE(?discDate) AS ?discovery_date)
    WHERE {{
      VALUES ?item {{ {' '.join('wd:' + q for q in celestial_qids)} }}
      OPTIONAL {{ ?item wdt:P1096 ?ecc . }}
      OPTIONAL {{ ?item wdt:P7015 ?grav . }}
      OPTIONAL {{ ?item p:P2054/psn:P2054/wikibase:quantityAmount ?dens_si . }}
      OPTIONAL {{ ?item wdt:P575 ?discDate . FILTER(!isBlank(?discDate)) }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    GROUP BY ?item ?itemLabel ?itemDescription
    """
    cel_rows = run_sparql(q_celestial)

    # 2. Fetch Discoverers (wdt:P61) for Celestial Bodies -> DISCOVERED_BY relationships
    q_discoverers = f"""
    SELECT DISTINCT ?item ?disc ?discLabel ?birth ?countryLabel
    WHERE {{
      VALUES ?item {{ {' '.join('wd:' + q for q in celestial_qids)} }}
      ?item wdt:P61 ?disc .
      ?disc wdt:P31 wd:Q5 .
      OPTIONAL {{ ?disc wdt:P569 ?birth . FILTER(!isBlank(?birth)) }}
      OPTIONAL {{ ?disc wdt:P27 ?country . }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    """
    disc_rows = run_sparql(q_discoverers)

    # 3. Fetch Space Mission scalar properties (launch date P619, COSPAR ID P247, mass P2067, launch site P1427)
    q_missions = f"""
    SELECT ?item ?itemLabel ?itemDescription
           (SAMPLE(?launch) AS ?launch_date)
           (SAMPLE(?cospar) AS ?cospar_id)
           (SAMPLE(?mass) AS ?launch_mass_kg)
           (SAMPLE(?siteLabel) AS ?launch_site)
    WHERE {{
      VALUES ?item {{ {' '.join('wd:' + q for q in mission_qids)} }}
      OPTIONAL {{ ?item wdt:P619 ?launch . FILTER(!isBlank(?launch)) }}
      OPTIONAL {{ ?item wdt:P247 ?cospar . }}
      OPTIONAL {{ ?item wdt:P2067 ?mass . }}
      OPTIONAL {{
        ?item wdt:P1427 ?site .
        ?site rdfs:label ?siteLabel . FILTER(LANG(?siteLabel) = "en")
      }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    GROUP BY ?item ?itemLabel ?itemDescription
    """
    mis_rows = run_sparql(q_missions)

    # 4. Fetch Operating Agencies (wdt:P137) for Space Missions -> OPERATED_BY relationships
    q_operators = f"""
    SELECT DISTINCT ?item ?op ?opLabel ?countryLabel
    WHERE {{
      VALUES ?item {{ {' '.join('wd:' + q for q in mission_qids)} }}
      ?item wdt:P137 ?op .
      OPTIONAL {{ ?op wdt:P17 ?country . }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
    }}
    """
    op_rows = run_sparql(q_operators)

    # Index SPARQL results by QID
    by_qid: dict[str, dict] = {}
    for e in ENTITY_LINKS:
        by_qid[e["qid"]] = {
            **e,
            "wikidata_label": None,
            "wikidata_description": None,
            "properties": {},
            "discovered_by": [],
            "operated_by": [],
        }

    for r in cel_rows:
        qid = qid_from_uri(r["item"]["value"])
        if qid not in by_qid:
            continue
        entry = by_qid[qid]
        entry["wikidata_label"] = r.get("itemLabel", {}).get("value")
        entry["wikidata_description"] = r.get("itemDescription", {}).get("value")
        props = entry["properties"]
        if "eccentricity" in r:
            v = to_float(r["eccentricity"]["value"])
            if v is not None:
                props["orbital_eccentricity"] = v
        if "surface_gravity" in r:
            v = to_float(r["surface_gravity"]["value"])
            if v is not None:
                props["surface_gravity_ms2"] = v
        if "density_kgm3" in r:
            v = to_float(r["density_kgm3"]["value"])
            if v is not None:
                props["density_kgm3"] = round(v, 1)
        if "discovery_date" in r:
            dt = clean_iso_date(r["discovery_date"]["value"])
            if dt:
                props["discovery_date_wikidata"] = dt

    astronomers: dict[str, dict] = {}
    seen_disc_pairs: set[tuple[str, str]] = set()
    for r in disc_rows:
        qid = qid_from_uri(r["item"]["value"])
        dqid = qid_from_uri(r["disc"]["value"])
        dname = r.get("discLabel", {}).get("value", dqid)
        if qid not in by_qid or not dqid or dname == dqid:
            continue
        birth = r.get("birth", {}).get("value", "")
        birth_year = int(birth[:4]) if len(birth) >= 4 and birth[:4].isdigit() else None
        country = r.get("countryLabel", {}).get("value")
        if dqid not in astronomers:
            astronomers[dqid] = {
                "qid": dqid,
                "name": dname,
                "birth_year": birth_year,
                "nationality": country,
            }
        elif not astronomers[dqid]["nationality"] and country:
            astronomers[dqid]["nationality"] = country
        if (qid, dqid) not in seen_disc_pairs:
            seen_disc_pairs.add((qid, dqid))
            by_qid[qid]["discovered_by"].append({"qid": dqid, "name": dname})

    for r in mis_rows:
        qid = qid_from_uri(r["item"]["value"])
        if qid not in by_qid:
            continue
        entry = by_qid[qid]
        entry["wikidata_label"] = r.get("itemLabel", {}).get("value")
        entry["wikidata_description"] = r.get("itemDescription", {}).get("value")
        props = entry["properties"]
        if "launch_date" in r:
            dt = clean_iso_date(r["launch_date"]["value"])
            if dt:
                props["launch_date_wikidata"] = dt
        if "cospar_id" in r:
            props["cospar_id"] = r["cospar_id"]["value"]
        if "launch_mass_kg" in r:
            v = to_float(r["launch_mass_kg"]["value"])
            if v is not None:
                props["launch_mass_kg"] = v
        if "launch_site" in r:
            props["launch_site_wikidata"] = r["launch_site"]["value"]

    # Map canonical agency names so Neo4j SpaceAgency nodes stay crisp
    agency_short = {
        "Q23548": "NASA",
        "Q42262": "ESA",
        "Q222253": "ASI",
        "Q189325": "JPL",
    }
    agencies: dict[str, dict] = {}
    seen_op_pairs: set[tuple[str, str]] = set()
    for r in op_rows:
        qid = qid_from_uri(r["item"]["value"])
        aqid = qid_from_uri(r["op"]["value"])
        aname_raw = r.get("opLabel", {}).get("value", aqid)
        if qid not in by_qid or not aqid or aname_raw == aqid:
            continue
        aname = agency_short.get(aqid, aname_raw)
        country = r.get("countryLabel", {}).get("value")
        if aqid not in agencies:
            agencies[aqid] = {
                "qid": aqid,
                "name": aname,
                "full_name": aname_raw,
                "country": country,
            }
        if (qid, aqid) not in seen_op_pairs:
            seen_op_pairs.add((qid, aqid))
            by_qid[qid]["operated_by"].append({"qid": aqid, "name": aname})

    payload = {
        "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sparql_endpoint": SPARQL_ENDPOINT,
        "linked_entities_count": len(by_qid),
        "astronomers_count": len(astronomers),
        "agencies_count": len(agencies),
        "discovered_by_edges_count": len(seen_disc_pairs),
        "operated_by_edges_count": len(seen_op_pairs),
        "entities": [by_qid[e["qid"]] for e in ENTITY_LINKS],
        "astronomers": sorted(astronomers.values(), key=lambda x: x["name"]),
        "agencies": sorted(agencies.values(), key=lambda x: x["name"]),
    }

    WIKIDATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_entity_linking_markdown(payload)
    write_wikidata_cypher(payload)
    print(
        f"Fetched live Wikidata for {payload['linked_entities_count']} entities | "
        f"{payload['astronomers_count']} Astronomers ({payload['discovered_by_edges_count']} DISCOVERED_BY) | "
        f"{payload['agencies_count']} SpaceAgencies ({payload['operated_by_edges_count']} OPERATED_BY)"
    )
    return payload


def cypher_str(val: str) -> str:
    clean = val.replace(";", ",").replace("\n", " ").replace("\\", "\\\\").replace("'", "\\'")
    return "'" + clean + "'"


def write_wikidata_cypher(payload: dict) -> None:
    lines = [
        "// ============================================================================",
        "// INF 528 - Final Project - Wikidata Knowledge Base Enrichment (source: 'wikidata')",
        f"// Retrieved live via SPARQL ({payload['sparql_endpoint']}) on {payload['retrieved_utc']}",
        "// ============================================================================",
        "",
        "// 1. Enrich existing domain nodes with Wikidata QID & retrieved scalar properties",
    ]
    for e in payload["entities"]:
        sets = [f"n.wikidata_id = {cypher_str(e['qid'])}"]
        if e.get("wikidata_description"):
            sets.append(f"n.wikidata_description = {cypher_str(e['wikidata_description'])}")
        for pk, pv in e["properties"].items():
            if isinstance(pv, (int, float)):
                sets.append(f"n.{pk} = {pv}")
            elif isinstance(pv, str):
                sets.append(f"n.{pk} = {cypher_str(pv)}")
        sets.append("n.wikidata_enriched = true")
        lines.append(
            f"MATCH (n:{e['label']} {{name: {cypher_str(e['name'])}}}) SET " + ", ".join(sets) + ";"
        )

    lines.append("")
    lines.append("// 2. Create Wikidata-sourced Astronomer nodes (source: 'wikidata')")
    for a in payload["astronomers"]:
        props = [
            f"name: {cypher_str(a['name'])}",
            f"wikidata_id: {cypher_str(a['qid'])}",
            "source: 'wikidata'",
        ]
        if a.get("birth_year") is not None:
            props.append(f"birth_year: {a['birth_year']}")
        if a.get("nationality"):
            props.append(f"nationality: {cypher_str(a['nationality'])}")
        lines.append(f"MERGE (a:Astronomer {{wikidata_id: {cypher_str(a['qid'])}}}) SET a += {{{', '.join(props)}}};")

    lines.append("")
    lines.append("// 3. Create Wikidata-sourced SpaceAgency nodes (source: 'wikidata')")
    for ag in payload["agencies"]:
        props = [
            f"name: {cypher_str(ag['name'])}",
            f"full_name: {cypher_str(ag['full_name'])}",
            f"wikidata_id: {cypher_str(ag['qid'])}",
            "source: 'wikidata'",
        ]
        if ag.get("country"):
            props.append(f"country: {cypher_str(ag['country'])}")
        lines.append(f"MERGE (ag:SpaceAgency {{wikidata_id: {cypher_str(ag['qid'])}}}) SET ag += {{{', '.join(props)}}};")

    lines.append("")
    lines.append("// 4. Create DISCOVERED_BY relationships tagged with source: 'wikidata'")
    for e in payload["entities"]:
        for d in e["discovered_by"]:
            lines.append(
                f"MATCH (b:{e['label']} {{name: {cypher_str(e['name'])}}}), "
                f"(a:Astronomer {{wikidata_id: {cypher_str(d['qid'])}}}) "
                f"MERGE (b)-[r:DISCOVERED_BY]->(a) "
                f"SET r.source = 'wikidata', r.wikidata_property = 'P61';"
            )

    lines.append("")
    lines.append("// 5. Create OPERATED_BY relationships tagged with source: 'wikidata'")
    for e in payload["entities"]:
        for op in e["operated_by"]:
            lines.append(
                f"MATCH (m:SpaceMission {{name: {cypher_str(e['name'])}}}), "
                f"(ag:SpaceAgency {{wikidata_id: {cypher_str(op['qid'])}}}) "
                f"MERGE (m)-[r:OPERATED_BY]->(ag) "
                f"SET r.source = 'wikidata', r.wikidata_property = 'P137';"
            )

    lines.append("")
    lines.append("// 6. Link newly created Wikidata Astronomer & SpaceAgency nodes to RDFS Ontology")
    lines.append(
        "MATCH (n) WHERE (n:Astronomer OR n:SpaceAgency) "
        "UNWIND labels(n) AS lbl "
        "MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl}) "
        "MERGE (n)-[:INSTANCE_OF]->(cls);"
    )

    OUT_CYPHER.parent.mkdir(parents=True, exist_ok=True)
    OUT_CYPHER.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote reproducible Wikidata Cypher script: {OUT_CYPHER}")


def write_entity_linking_markdown(payload: dict) -> None:
    md = [
        "# Wikidata Entity-Linking Table & Ambiguity Resolution",
        "",
        f"**SPARQL Endpoint:** `{payload['sparql_endpoint']}`  ",
        f"**Retrieved:** `{payload['retrieved_utc']}`  ",
        f"**Linked Domain Nodes:** **{payload['linked_entities_count']}**  ",
        f"**New Wikidata Nodes:** **{payload['astronomers_count']}** `:Astronomer`, **{payload['agencies_count']}** `:SpaceAgency`  ",
        f"**New Wikidata Relationships (`source: \"wikidata\"`):** **{payload['discovered_by_edges_count']}** `DISCOVERED_BY`, **{payload['operated_by_edges_count']}** `OPERATED_BY`",
        "",
        "## 1. Linked Entities (`node name -> Wikidata QID`)",
        "",
        "| Node Name | Label | Wikidata QID | Retrieved Properties (Sample) | Retrieved Wikidata Relationships | Ambiguity Resolution |",
        "|---|---|---|---|---|---|",
    ]
    for e in payload["entities"]:
        props_str = ", ".join(f"`{k}={v}`" for k, v in e["properties"].items()) or "`wikidata_description`"
        rels = []
        if e["discovered_by"]:
            rels.append("DISCOVERED_BY: " + ", ".join(d["name"] for d in e["discovered_by"]))
        if e["operated_by"]:
            rels.append("OPERATED_BY: " + ", ".join(o["name"] for o in e["operated_by"]))
        rels_str = "; ".join(rels) if rels else "—"
        md.append(
            f"| **{e['name']}** | `{e['label']}` | [{e['qid']}](https://www.wikidata.org/wiki/{e['qid']}) | "
            f"{props_str} | {rels_str} | {e['disambiguation']} |"
        )

    md.extend([
        "",
        "## 2. Ambiguity Resolution Strategy",
        "",
        "Many Solar System names are highly polysemous in Wikidata (shared with Greco-Roman deities, chemical elements, continents, films, and organizations). "
        "Every QID was verified using Wikidata structural constraints before SPARQL retrieval:",
        "",
        "1. **Instance-of (`P31`) astronomical typing:** Filtered candidates to astronomical classes (e.g., `Mercury` -> `Q308` planet vs. chemical element `Q925`; `Pluto` -> `Q339` dwarf planet vs. Disney character `Q19037`; `Apollo 11` -> `Q43653` spaceflight vs. 2019 documentary `Q59551535`).",
        "2. **Parent astronomical body (`P397`) verification for moons:** Disambiguated moons from mythological namesakes and geographical places (`Europa` -> `Q3143` with `P397=Q319` Jupiter vs. continent Europe `Q46`; `Moon` -> `Q405` with `P397=Q2` Earth vs. generic natural satellite class `Q2537`).",
        "3. **Mission cross-checks (`P137` operator & `P247` COSPAR ID):** Disambiguated spacecraft sharing names with astronomers or deities (`Galileo` spacecraft `Q105425030` vs. astronomer Galileo Galilei `Q307`, Galileo project `Q182008`, and EU Galileo GNSS `Q193701`; `Juno` spacecraft `Q48546` vs. asteroid 3 Juno `Q107556` and Roman goddess `Q125046`).",
    ])
    OUT_TABLE_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote entity-linking table: {OUT_TABLE_MD}")


def apply_to_neo4j() -> dict:
    load_dotenv(ROOT_DIR / ".env")
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "")
    database = os.getenv("NEO4J_DATABASE", "solarsystem")

    cypher_text = OUT_CYPHER.read_text(encoding="utf-8")
    statements = [
        s.strip()
        for s in cypher_text.split(";")
        if s.strip() and not all(ln.strip().startswith("//") or not ln.strip() for ln in s.splitlines())
    ]

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        with driver.session(database=database) as session:
            for stmt in statements:
                session.run(stmt).consume()
            counts = session.run(
                """
                RETURN
                  COUNT { MATCH (n) WHERE n.wikidata_enriched = true } AS enriched_domain_nodes,
                  COUNT { MATCH (a:Astronomer) } AS astronomer_nodes,
                  COUNT { MATCH (ag:SpaceAgency) } AS agency_nodes,
                  COUNT { MATCH ()-[r:DISCOVERED_BY]->() WHERE r.source = 'wikidata' } AS discovered_by_rels,
                  COUNT { MATCH ()-[r:OPERATED_BY]->() WHERE r.source = 'wikidata' } AS operated_by_rels,
                  COUNT { MATCH ()-[r]->() WHERE r.source = 'wikidata' } AS total_wikidata_rels
                """
            ).single().data()
    finally:
        driver.close()

    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY.write_text(json.dumps(counts, indent=2), encoding="utf-8")
    print("Applied Wikidata enrichment to Neo4j:", counts)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-only", action="store_true")
    parser.add_argument("--apply-neo4j", action="store_true")
    args = parser.parse_args()

    if args.fetch_only:
        fetch_wikidata()
    elif args.apply_neo4j:
        apply_to_neo4j()
    else:
        fetch_wikidata()
        apply_to_neo4j()

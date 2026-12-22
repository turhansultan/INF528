#!/usr/bin/env python3
"""
INF 528 - Final Project - Task 6: External Knowledge Base Enrichment (Wikidata)
  a. Entity Linking     : Maps 15 major KVKK KG nodes to verified Wikidata QIDs with
                          explicit ambiguity resolution notes.
  b. Data Retrieval     : Queries the live Wikidata SPARQL endpoint
                          (https://query.wikidata.org/sparql) to fetch >=2 additional
                          properties/relationships per linked node.
  c. Neo4j Integration  : Adds retrieved properties directly onto linked domain nodes
                          (`wikidata_id`, `wd_*`) and creates new `:ExternalEntity` nodes
                          plus relationships tagged with `source: "wikidata"`.
  d. Artifacts Emitted  :
      - wikidata/wikidata_enrichment.json
      - wikidata/entity_linking_table.md
      - cypher/03_wikidata_enrichment.cypher (deterministic offline replay)
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from neo4j import GraphDatabase

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "INF528-KVKK-GraphRAG/2.0 (https://github.com/turhansultan/INF528; academic course project)"

# Verified Entity-Linking Registry (15 major KG nodes -> Wikidata QIDs)
# Each entry records the real ambiguity candidates observed via Wikidata Search API
# and the exact disambiguation rationale.
ENTITY_LINKS: list[dict[str, str]] = [
    {
        "node_id": "doc_anayasa",
        "node_label": "Constitution",
        "qid": "Q646519",
        "ambiguity_note": "Distinguished current 1982 Constitution of Turkey (Q646519) from historical 1921, 1924, and 1961 Turkish Constitutions via enactment date (1982) and P1365 (replaces) chain.",
    },
    {
        "node_id": "doc_kvkk",
        "node_label": "Statute",
        "qid": "Q12808674",
        "ambiguity_note": "Wikidata Search returned two duplicate Turkish items (Q12808674 vs. Q115912206) plus unrelated acronyms for 'KVKK'. Selected Q12808674 as the primary established Turkish statutory item (linked to Wikipedia trwiki).",
    },
    {
        "node_id": "doc_tck",
        "node_label": "Statute",
        "qid": "Q1747281",
        "ambiguity_note": "Disambiguated Law No. 5237 Turkish Penal Code of 2004 (Q1747281) from repealed Turkish Penal Code of 1926 / Law No. 765 (Q6034247) and individual articles (Article 301 Q43410, Article 299 Q25393029).",
    },
    {
        "node_id": "doc_gdpr",
        "node_label": "InternationalInstrument",
        "qid": "Q1172506",
        "ambiguity_note": "Disambiguated EU Regulation (EU) 2016/679 (Q1172506) from numerous academic papers titled 'General Data Protection Regulation ...' (Q50208768, Q114598701, Q92566026) by checking P31 (instance of: EU regulation).",
    },
    {
        "node_id": "doc_coe_108",
        "node_label": "InternationalInstrument",
        "qid": "Q2996334",
        "ambiguity_note": "Matched the exact 1981 Council of Europe treaty ETS No. 108 (Q2996334) using full treaty title and P31 (international treaty).",
    },
    {
        "node_id": "doc_eu_dir_95_46",
        "node_label": "InternationalInstrument",
        "qid": "Q911488",
        "ambiguity_note": "Disambiguated EU Directive 95/46/EC (Q911488) from 2003 scholarly report 'Data protection directive gets its first progress report' (Q113440638) via P31 (European Union directive).",
    },
    {
        "node_id": "actor_kurul",
        "node_label": "SupervisoryAuthority",
        "qid": "Q61072436",
        "ambiguity_note": "Disambiguated Personal Data Protection Authority of Turkey (Q61072436, regulatory body) from Law No. 6698 itself (Q12808674) and foreign DPAs.",
    },
    {
        "node_id": "actor_tbmm",
        "node_label": "LegislativeBody",
        "qid": "Q274918",
        "ambiguity_note": "Verified unicameral legislature Grand National Assembly of Turkey (Q274918) via P17 (Turkey) and P31 (parliament).",
    },
    {
        "node_id": "actor_aym",
        "node_label": "JudicialBody",
        "qid": "Q2037815",
        "ambiguity_note": "Disambiguated Constitutional Court of Turkey (Q2037815) from generic 'constitutional court' class and other national constitutional courts via P17 (Turkey) and P159 (Ankara).",
    },
    {
        "node_id": "actor_adalet_bak",
        "node_label": "Ministry",
        "qid": "Q4294877",
        "ambiguity_note": "English search 'Ministry of Justice' returned UK (Q2983190), Niger (Q112575540), Finland (Q4294879), and generic class (Q1413677). Resolved to Turkey's Ministry of Justice (Q4294877) via Turkish query and P17=Q43.",
    },
    {
        "node_id": "actor_coe",
        "node_label": "InternationalOrganization",
        "qid": "Q8908",
        "ambiguity_note": "Disambiguated intergovernmental Council of Europe (Q8908, founded 1949, HQ Strasbourg) from European Council / Council of the EU and sectoral bodies (Q65233178, Q5176400).",
    },
    {
        "node_id": "data_biyometrik",
        "node_label": "SpecialCategoryData",
        "qid": "Q177765",
        "ambiguity_note": "Disambiguated biometric identification concept (Q177765) from academic journal 'Biometrics' (Q2025724) and ISO subcommittee (Q11224350).",
    },
    {
        "node_id": "data_saglik",
        "node_label": "SpecialCategoryData",
        "qid": "Q1324077",
        "ambiguity_note": "Disambiguated medical record / health data concept (Q1324077) from identically named historical journals (Q27722102, Q6806409).",
    },
    {
        "node_id": "data_genetik",
        "node_label": "SpecialCategoryData",
        "qid": "Q25636934",
        "ambiguity_note": "Disambiguated genetic data concept (Q25636934) from 'gene database' (Q1501313) and scientific articles (Q30664581, Q31123407).",
    },
    {
        "node_id": "basis_acik_riza",
        "node_label": "ConsentBasedBasis",
        "qid": "Q764527",
        "ambiguity_note": "Disambiguated legal/ethical informed consent concept (Q764527) from House TV episode 'Informed Consent' (Q6031320) and physical consent form items (Q52933767, Q57191389).",
    },
]


def get_neo4j_config() -> tuple[str, str, str, str]:
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USERNAME", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "")
    database = os.getenv("NEO4J_DATABASE", "kvkkfinal")

    if not password or "change_me" in password or "DUMMY" in password:
        for rel in (".runtime/connection.json", "../.runtime/connection.json", "../../.runtime/connection.json"):
            candidate = (PROJECT_ROOT / rel).resolve()
            if candidate.exists():
                data = json.loads(candidate.read_text(encoding="utf-8"))
                uri = data.get("uri", uri)
                user = data.get("username", user)
                password = data.get("password", password)
                break

    return uri, user, password, database


def run_sparql(query: str) -> list[dict[str, Any]]:
    resp = requests.get(
        SPARQL_ENDPOINT,
        params={"query": query, "format": "json"},
        headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"},
        timeout=45,
    )
    resp.raise_for_status()
    return resp.json()["results"]["bindings"]


def fetch_wikidata_batch(qids: list[str]) -> dict[str, dict[str, Any]]:
    values_clause = " ".join(f"wd:{q}" for q in qids)

    # Query 1: Core scalar metadata (labels, descriptions, inception, dates, website, shortName, seats/members)
    q_scalars = f"""
    SELECT ?item ?labelEn ?labelTr ?descEn ?descTr
           ?inception ?pubDate ?effectiveDate ?website ?shortName ?seats ?eurlex
    WHERE {{
      VALUES ?item {{ {values_clause} }}
      OPTIONAL {{ ?item rdfs:label ?labelEn . FILTER(LANG(?labelEn) = "en") }}
      OPTIONAL {{ ?item rdfs:label ?labelTr . FILTER(LANG(?labelTr) = "tr") }}
      OPTIONAL {{ ?item schema:description ?descEn . FILTER(LANG(?descEn) = "en") }}
      OPTIONAL {{ ?item schema:description ?descTr . FILTER(LANG(?descTr) = "tr") }}
      OPTIONAL {{ ?item wdt:P571 ?inception . }}
      OPTIONAL {{ ?item wdt:P577 ?pubDate . }}
      OPTIONAL {{ ?item wdt:P7588 ?effectiveDate . }}
      OPTIONAL {{ ?item wdt:P856 ?website . }}
      OPTIONAL {{ ?item wdt:P1813 ?shortName . FILTER(LANG(?shortName) = "en" || LANG(?shortName) = "tr") }}
      OPTIONAL {{ ?item wdt:P1342 ?seats . }}
      OPTIONAL {{ ?item wdt:P4768 ?eurlex . }}
    }}
    """

    # Query 2: Object relationships (P17 country, P1001 jurisdiction, P159 HQ, P131 admin loc, P1365 replaces, P155 follows, P31 instanceOf, P279 subclassOf, P361 partOf)
    q_rels = f"""
    SELECT ?item ?prop ?target ?targetLabelEn ?targetLabelTr
    WHERE {{
      VALUES ?item {{ {values_clause} }}
      VALUES ?prop {{ wdt:P17 wdt:P1001 wdt:P159 wdt:P131 wdt:P1365 wdt:P155 wdt:P31 wdt:P279 wdt:P361 }}
      ?item ?prop ?target .
      OPTIONAL {{ ?target rdfs:label ?targetLabelEn . FILTER(LANG(?targetLabelEn) = "en") }}
      OPTIONAL {{ ?target rdfs:label ?targetLabelTr . FILTER(LANG(?targetLabelTr) = "tr") }}
    }}
    """

    scalar_rows = run_sparql(q_scalars)
    rel_rows = run_sparql(q_rels)

    records: dict[str, dict[str, Any]] = {
        q: {
            "qid": q,
            "label_en": None,
            "label_tr": None,
            "desc_en": None,
            "desc_tr": None,
            "inception": None,
            "pub_date": None,
            "effective_date": None,
            "website": None,
            "short_names": [],
            "seats": None,
            "eurlex": None,
            "relations": {
                "P17": [],
                "P1001": [],
                "P159": [],
                "P131": [],
                "P1365": [],
                "P155": [],
                "P31": [],
                "P279": [],
                "P361": [],
            },
        }
        for q in qids
    }

    def val(row: dict[str, Any], key: str) -> str | None:
        return row[key]["value"] if key in row else None

    for row in scalar_rows:
        qid = row["item"]["value"].rsplit("/", 1)[-1]
        rec = records[qid]
        for dst, src in [
            ("label_en", "labelEn"),
            ("label_tr", "labelTr"),
            ("desc_en", "descEn"),
            ("desc_tr", "descTr"),
            ("inception", "inception"),
            ("pub_date", "pubDate"),
            ("effective_date", "effectiveDate"),
            ("website", "website"),
            ("seats", "seats"),
            ("eurlex", "eurlex"),
        ]:
            v = val(row, src)
            if v and not rec[dst]:
                # Normalize ISO dates to YYYY-MM-DD
                if dst in {"inception", "pub_date", "effective_date"} and "T" in v:
                    v = v.split("T")[0]
                rec[dst] = v
        sn = val(row, "shortName")
        if sn and sn not in rec["short_names"]:
            rec["short_names"].append(sn)

    for row in rel_rows:
        qid = row["item"]["value"].rsplit("/", 1)[-1]
        prop = row["prop"]["value"].rsplit("/", 1)[-1]
        target_qid = row["target"]["value"].rsplit("/", 1)[-1]
        t_en = val(row, "targetLabelEn")
        t_tr = val(row, "targetLabelTr")
        if prop in records[qid]["relations"]:
            existing_qids = {x["qid"] for x in records[qid]["relations"][prop]}
            if target_qid not in existing_qids:
                records[qid]["relations"][prop].append(
                    {
                        "qid": target_qid,
                        "label_en": t_en or target_qid,
                        "label_tr": t_tr or t_en or target_qid,
                    }
                )

    return records


def cypher_str(val: Any) -> str:
    return json.dumps(val, ensure_ascii=False)


def build_enrichment_cypher(
    links: list[dict[str, str]],
    wd_records: dict[str, dict[str, Any]],
    retrieved_at: str,
) -> tuple[str, list[dict[str, Any]]]:
    """Build deterministic Cypher statements to enrich Neo4j and return summary metadata."""
    qid_to_domain_node = {link["qid"]: link["node_id"] for link in links}
    external_entities: dict[str, dict[str, str]] = {}
    cypher_lines: list[str] = [
        "// ============================================================================",
        "// INF 528 - Final Project - Task 6: Wikidata External Knowledge Base Enrichment",
        f"// Retrieved live from {SPARQL_ENDPOINT} at {retrieved_at}",
        "// Provenance tagging: all Wikidata edges carry `source: \"wikidata\"`",
        "// ============================================================================",
        "",
    ]

    summary_rows: list[dict[str, Any]] = []

    for link in links:
        nid = link["node_id"]
        nlabel = link["node_label"]
        qid = link["qid"]
        rec = wd_records[qid]

        props_to_set: dict[str, Any] = {
            "wikidata_id": qid,
            "wd_uri": f"https://www.wikidata.org/entity/{qid}",
            "wd_source": "wikidata",
        }
        if rec["label_en"]:
            props_to_set["wd_label_en"] = rec["label_en"]
        if rec["desc_en"]:
            props_to_set["wd_description_en"] = rec["desc_en"]
        if rec["desc_tr"]:
            props_to_set["wd_description_tr"] = rec["desc_tr"]
        if rec["inception"]:
            props_to_set["wd_inception"] = rec["inception"]
        if rec["pub_date"]:
            props_to_set["wd_publication_date"] = rec["pub_date"]
        if rec["effective_date"]:
            props_to_set["wd_effective_date"] = rec["effective_date"]
        if rec["website"]:
            props_to_set["wd_official_website"] = rec["website"]
        if rec["short_names"]:
            props_to_set["wd_short_names"] = rec["short_names"][:4]
        if rec["seats"]:
            try:
                props_to_set["wd_seats"] = int(float(rec["seats"]))
            except ValueError:
                props_to_set["wd_seats"] = rec["seats"]
        if rec["eurlex"]:
            props_to_set["wd_eurlex_id"] = rec["eurlex"]

        instance_of_labels = [
            x["label_en"]
            for x in rec["relations"]["P31"]
            if x["label_en"]
            and not x["label_en"].lower().startswith(("wikidata ", "wikimedia "))
            and x["label_en"].lower() != "row"
        ][:4]
        if instance_of_labels:
            props_to_set["wd_instance_of"] = instance_of_labels

        set_clauses = ", ".join(f"n.{k} = {cypher_str(v)}" for k, v in props_to_set.items())
        cypher_lines.append(f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}) SET {set_clauses};")

        # Collect relationships to create (all tagged with source: "wikidata")
        added_rels: list[str] = []

        # 1. Jurisdiction / Country (P1001 or P17) -> WD_APPLIES_TO_JURISDICTION
        preferred_qids = {"Q43", "Q458", "Q8932", "Q142"}  # Turkey, EU, EEA, France
        raw_juris = rec["relations"]["P1001"] or rec["relations"]["P17"]
        used_prop = "P1001" if rec["relations"]["P1001"] else "P17"
        # Prioritize primary sovereign/supranational jurisdictions over minor territories
        juris_targets = sorted(
            raw_juris,
            key=lambda x: (0 if x["qid"] in preferred_qids else 1, x["qid"]),
        )
        # Skip noisy single sub-territory P1001 entries if P17 is absent and not primary
        if nid == "doc_coe_108":
            juris_targets = [x for x in juris_targets if x["qid"] in preferred_qids] or juris_targets[:1]
        for tgt in juris_targets[:2]:
            tqid = tgt["qid"]
            ext_id = f"wd_{tqid}"
            external_entities[ext_id] = {
                "id": ext_id,
                "wikidata_id": tqid,
                "name": tgt["label_tr"],
                "name_en": tgt["label_en"],
                "wd_type": "Jurisdiction/Country",
            }
            cypher_lines.append(
                f"MERGE (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                f"SET e.wikidata_id = {cypher_str(tqid)}, e.name = {cypher_str(tgt['label_tr'])}, "
                f"e.name_en = {cypher_str(tgt['label_en'])}, e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';"
            )
            cypher_lines.append(
                f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}), (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                f"MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) "
                f"SET r.source = 'wikidata', r.wikidataProperty = {cypher_str(used_prop)}, r.retrievedAt = {cypher_str(retrieved_at)};"
            )
            added_rels.append(f"WD_APPLIES_TO_JURISDICTION({used_prop}) -> {tgt['label_en']} ({tqid})")

        # 2. Headquarters location (P159) -> WD_HEADQUARTERED_IN (for PublicAuthority nodes)
        if nlabel in {"SupervisoryAuthority", "LegislativeBody", "JudicialBody", "Ministry", "InternationalOrganization"}:
            for tgt in rec["relations"]["P159"][:2]:
                tqid = tgt["qid"]
                ext_id = f"wd_{tqid}"
                external_entities[ext_id] = {
                    "id": ext_id,
                    "wikidata_id": tqid,
                    "name": tgt["label_tr"],
                    "name_en": tgt["label_en"],
                    "wd_type": "HeadquartersCity",
                }
                cypher_lines.append(
                    f"MERGE (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                    f"SET e.wikidata_id = {cypher_str(tqid)}, e.name = {cypher_str(tgt['label_tr'])}, "
                    f"e.name_en = {cypher_str(tgt['label_en'])}, e.wd_type = 'HeadquartersCity', e.source = 'wikidata';"
                )
                cypher_lines.append(
                    f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}), (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                    f"MERGE (n)-[r:WD_HEADQUARTERED_IN]->(e) "
                    f"SET r.source = 'wikidata', r.wikidataProperty = 'P159', r.retrievedAt = {cypher_str(retrieved_at)};"
                )
                added_rels.append(f"WD_HEADQUARTERED_IN(P159) -> {tgt['label_en']} ({tqid})")

        # 3. Replaces / Follows (P1365 or P155) -> WD_REPLACES
        if nlabel in {"Constitution", "Statute", "AmendmentLaw", "InternationalInstrument"}:
            repl_targets = rec["relations"]["P1365"] or rec["relations"]["P155"]
            repl_prop = "P1365" if rec["relations"]["P1365"] else "P155"
            for tgt in repl_targets[:2]:
                tqid = tgt["qid"]
                if tqid in qid_to_domain_node:
                    target_dom_id = qid_to_domain_node[tqid]
                    cypher_lines.append(
                        f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}), (t {{id: {cypher_str(target_dom_id)}}}) "
                        f"MERGE (n)-[r:WD_REPLACES]->(t) "
                        f"SET r.source = 'wikidata', r.wikidataProperty = {cypher_str(repl_prop)}, r.retrievedAt = {cypher_str(retrieved_at)};"
                    )
                    added_rels.append(f"WD_REPLACES({repl_prop}) -> [Domain:{target_dom_id}] {tgt['label_en']} ({tqid})")
                else:
                    ext_id = f"wd_{tqid}"
                    external_entities[ext_id] = {
                        "id": ext_id,
                        "wikidata_id": tqid,
                        "name": tgt["label_tr"],
                        "name_en": tgt["label_en"],
                        "wd_type": "PredecessorLegislation",
                    }
                    cypher_lines.append(
                        f"MERGE (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                        f"SET e.wikidata_id = {cypher_str(tqid)}, e.name = {cypher_str(tgt['label_tr'])}, "
                        f"e.name_en = {cypher_str(tgt['label_en'])}, e.wd_type = 'PredecessorLegislation', e.source = 'wikidata';"
                    )
                    cypher_lines.append(
                        f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}), (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                        f"MERGE (n)-[r:WD_REPLACES]->(e) "
                        f"SET r.source = 'wikidata', r.wikidataProperty = {cypher_str(repl_prop)}, r.retrievedAt = {cypher_str(retrieved_at)};"
                    )
                    added_rels.append(f"WD_REPLACES({repl_prop}) -> {tgt['label_en']} ({tqid})")

        # 4. Part of / Subclass of (P361 or P279) -> WD_PART_OF (guarantees rich external edges for concepts/data nodes!)
        broader = rec["relations"]["P361"] or rec["relations"]["P279"]
        broader_prop = "P361" if rec["relations"]["P361"] else "P279"
        for tgt in broader[:2]:
            tqid = tgt["qid"]
            if tqid == qid:
                continue
            ext_id = f"wd_{tqid}"
            external_entities[ext_id] = {
                "id": ext_id,
                "wikidata_id": tqid,
                "name": tgt["label_tr"],
                "name_en": tgt["label_en"],
                "wd_type": "WikidataConcept",
            }
            cypher_lines.append(
                f"MERGE (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                f"SET e.wikidata_id = {cypher_str(tqid)}, e.name = {cypher_str(tgt['label_tr'])}, "
                f"e.name_en = {cypher_str(tgt['label_en'])}, e.wd_type = 'WikidataConcept', e.source = 'wikidata';"
            )
            cypher_lines.append(
                f"MATCH (n:{nlabel} {{id: {cypher_str(nid)}}}), (e:ExternalEntity {{id: {cypher_str(ext_id)}}}) "
                f"MERGE (n)-[r:WD_PART_OF]->(e) "
                f"SET r.source = 'wikidata', r.wikidataProperty = {cypher_str(broader_prop)}, r.retrievedAt = {cypher_str(retrieved_at)};"
            )
            added_rels.append(f"WD_PART_OF({broader_prop}) -> {tgt['label_en']} ({tqid})")

        summary_rows.append(
            {
                "node_id": nid,
                "node_label": nlabel,
                "qid": qid,
                "wd_label_en": rec["label_en"],
                "wd_label_tr": rec["label_tr"],
                "properties_added": {k: v for k, v in props_to_set.items() if k not in {"wd_uri", "wd_source"}},
                "relationships_added": added_rels,
                "ambiguity_note": link["ambiguity_note"],
            }
        )

    # Link all created :ExternalEntity nodes to RDFS class :ExternalEntity via INSTANCE_OF
    cypher_lines.extend(
        [
            "",
            "// Connect all Wikidata :ExternalEntity nodes to the RDFS ontology class",
            "MATCH (e:ExternalEntity), (c:Resource:Class {label: 'ExternalEntity'})",
            "MERGE (e)-[:INSTANCE_OF]->(c);",
            "",
        ]
    )

    return "\n".join(cypher_lines), summary_rows


def split_statements(sql: str) -> list[str]:
    stmts = []
    for line in sql.splitlines():
        s = line.strip()
        if not s or s.startswith("//"):
            continue
        stmts.append(s)
    # Rejoin multi-line statements cleanly on semicolons
    joined = "\n".join(stmts)
    return [part.strip() for part in joined.split(";") if part.strip()]


def main() -> int:
    retrieved_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    qids = [link["qid"] for link in ENTITY_LINKS]
    print(f"Querying live Wikidata SPARQL endpoint for {len(qids)} verified entities...")
    wd_records = fetch_wikidata_batch(qids)
    print(f"[OK] Retrieved live Wikidata records for {len(wd_records)} QIDs.")

    cypher_text, summary_rows = build_enrichment_cypher(ENTITY_LINKS, wd_records, retrieved_at)

    # Save deterministic Cypher file
    cypher_path = PROJECT_ROOT / "cypher" / "03_wikidata_enrichment.cypher"
    cypher_path.write_text(cypher_text, encoding="utf-8")
    print(f"[OK] Wrote {cypher_path}")

    # Apply to Neo4j kvkkfinal
    uri, user, password, database = get_neo4j_config()
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session(database=database) as session:
            # Clean any prior Wikidata enrichment for idempotency
            session.run("MATCH ()-[r {source: 'wikidata'}]->() DELETE r").consume()
            session.run("MATCH (e:ExternalEntity) DETACH DELETE e").consume()

            for stmt in split_statements(cypher_text):
                session.run(stmt).consume()

            # Fetch exact Turkish node names from Neo4j for the linking table
            names = {
                r["id"]: r["name"]
                for r in session.run("MATCH (n) WHERE n.id IS NOT NULL RETURN n.id AS id, n.name AS name")
            }
            for row in summary_rows:
                row["node_name"] = names.get(row["node_id"], row["node_id"])

            # Verify provenance breakdown & 0 Domain/Range violations
            prov_counts = [
                dict(r)
                for r in session.run(
                    "MATCH (a)-[r]->(b) WHERE NOT a:Resource AND NOT b:Resource AND type(r) <> 'INSTANCE_OF' "
                    "RETURN CASE WHEN r.source = 'wikidata' THEN 'wikidata' "
                    "WHEN coalesce(r.inferred, false) = true THEN 'inferred' ELSE 'explicit' END AS provenance, "
                    "count(r) AS edges ORDER BY edges DESC"
                )
            ]
            ext_count = session.run("MATCH (e:ExternalEntity) RETURN count(e) AS cnt").single()["cnt"]
            unlinked = session.run(
                "MATCH (n) WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->(:Resource:Class) RETURN count(n) AS cnt"
            ).single()["cnt"]
            violations = list(
                session.run(
                    "MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF' "
                    "MATCH (p:Resource:Property {label: type(r)}) "
                    "OPTIONAL MATCH (p)-[:domain]->(dom:Resource:Class) "
                    "OPTIONAL MATCH (p)-[:range]->(rng:Resource:Class) "
                    "OPTIONAL MATCH (s)-[:INSTANCE_OF]->(sClass:Resource:Class) "
                    "OPTIONAL MATCH (o)-[:INSTANCE_OF]->(oClass:Resource:Class) "
                    "WITH s, r, o, dom, rng, sClass, oClass, "
                    "     (dom IS NULL OR (sClass IS NOT NULL AND EXISTS { MATCH (sClass)-[:subClassOf*0..]->(dom) })) AS domainOk, "
                    "     (rng IS NULL OR (oClass IS NOT NULL AND EXISTS { MATCH (oClass)-[:subClassOf*0..]->(rng) })) AS rangeOk "
                    "WHERE NOT domainOk OR NOT rangeOk "
                    "RETURN s.name AS Source, type(r) AS Rel, o.name AS Target, sClass.label AS ActualDom, dom.label AS ExpDom, oClass.label AS ActualRng, rng.label AS ExpRng"
                )
            )
            print(f"[OK] Integrated Wikidata into Neo4j '{database}': {ext_count} :ExternalEntity nodes.")
            print(f"[CHECK] Provenance edge breakdown: {prov_counts}")
            print(f"[CHECK] Unlinked nodes: {unlinked} | Domain/Range violations: {len(violations)}")
            for v in violations:
                print("  [VIOLATION]", dict(v))
    finally:
        driver.close()

    # Save structured JSON
    json_payload = {
        "endpoint": SPARQL_ENDPOINT,
        "retrieved_at": retrieved_at,
        "linked_domain_nodes": len(summary_rows),
        "external_entity_nodes": ext_count,
        "provenance_counts": prov_counts,
        "entities": summary_rows,
    }
    json_path = PROJECT_ROOT / "wikidata" / "wikidata_enrichment.json"
    json_path.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save clean Markdown entity-linking table + ambiguity resolution doc
    md_lines = [
        "# Wikidata Entity-Linking Table & Ambiguity Resolution (Task 6)",
        "",
        f"- **SPARQL Endpoint:** `{SPARQL_ENDPOINT}`",
        f"- **Retrieved At (UTC):** `{retrieved_at}`",
        f"- **Linked Domain Nodes:** `{len(summary_rows)}` | **New `:ExternalEntity` Nodes:** `{ext_count}`",
        f"- **Provenance Breakdown:** `{prov_counts}`",
        "",
        "## Entity-Linking Summary Table (`Node Name → Wikidata QID`)",
        "",
        "| # | KG Node ID | KG Node Name | Label | Wikidata QID | Key Properties Added | Relationships Added (`source: \"wikidata\"`) |",
        "| :---: | :--- | :--- | :--- | :---: | :--- | :--- |",
    ]
    for i, row in enumerate(summary_rows, 1):
        prop_keys = [
            f"`{k}`={v}"
            for k, v in row["properties_added"].items()
            if k not in {"wikidata_id", "wd_description_tr", "wd_description_en"}
        ]
        props_str = "; ".join(prop_keys[:4]) or "—"
        rels_str = "; ".join(row["relationships_added"]) or "—"
        md_lines.append(
            f"| {i} | `{row['node_id']}` | {row['node_name']} | `:{row['node_label']}` | "
            f"[{row['qid']}](https://www.wikidata.org/wiki/{row['qid']}) | {props_str} | {rels_str} |"
        )

    md_lines.extend(["", "## Ambiguity Resolution Notes", ""])
    for row in summary_rows:
        md_lines.append(f"- **`{row['node_id']}` ({row['node_name']} → {row['qid']}):** {row['ambiguity_note']}")

    md_path = PROJECT_ROOT / "wikidata" / "entity_linking_table.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[OK] Saved {json_path} and {md_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

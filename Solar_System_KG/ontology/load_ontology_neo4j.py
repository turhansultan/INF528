"""
INF 528 - Final Project: End-to-End Knowledge Graph Loader
  1. Executes cypher/01_lpg_create.cypher (36 domain nodes, 59 explicit edges)
  2. Imports ontology/solar_system.ttl (85 triples, 11 classes, 3 hierarchy levels) via rdflib-neo4j
  3. Links all domain nodes via :INSTANCE_OF
  4. Runs 3 chained Cypher inference rules (cypher/03_inference_rules.cypher)
  5. Applies live Wikidata enrichment (cypher/04_wikidata_enrichment.cypher) & links Astronomer/SpaceAgency
  6. Validates RDFS domain/range across all 3 hierarchy levels (0 violations expected)
  7. Generates complete reproducible cypher/solar_system_full_export.cypher + outputs/kg_pipeline_summary.json
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from rdflib import Graph
from rdflib_neo4j import HANDLE_VOCAB_URI_STRATEGY, Neo4jStore, Neo4jStoreConfig

ROOT_DIR = Path(__file__).resolve().parent.parent
CYPHER_DIR = ROOT_DIR / "cypher"
ONT_TTL = ROOT_DIR / "ontology" / "solar_system.ttl"
OUT_SUMMARY = ROOT_DIR / "outputs" / "kg_pipeline_summary.json"
OUT_EXPORT = CYPHER_DIR / "solar_system_full_export.cypher"


def split_cypher(text: str) -> list[str]:
    stmts = []
    buf = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        buf.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(buf).strip()[:-1].strip()
            if stmt:
                stmts.append(stmt)
            buf = []
    tail = "\n".join(buf).strip()
    if tail:
        stmts.append(tail.rstrip(";").strip())
    return stmts


def build_full_cypher_export() -> Path:
    """Assemble a single reproducible Cypher export covering LPG + Ontology + Inference + Wikidata + Indexes."""
    part_a = (CYPHER_DIR / "01_lpg_create.cypher").read_text(encoding="utf-8").strip()
    part_c = (CYPHER_DIR / "03_inference_rules.cypher").read_text(encoding="utf-8").strip()
    part_d = (CYPHER_DIR / "04_wikidata_enrichment.cypher").read_text(encoding="utf-8").strip()
    part_e = (CYPHER_DIR / "05_indexes.cypher").read_text(encoding="utf-8").strip()

    ontology_cypher = """// ----------------------------------------------------------------------------
// PART B: RDFS ONTOLOGY LAYER (mirrors rdflib-neo4j SHORTEN import, 3 levels)
// ----------------------------------------------------------------------------
CREATE (c_cb:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#CelestialBody', rdfs__label: 'CelestialBody'})
CREATE (c_reg:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Region', rdfs__label: 'Region'})
CREATE (c_mis:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#SpaceMission', rdfs__label: 'SpaceMission'})
CREATE (c_ag:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Agent', rdfs__label: 'Agent'})
CREATE (c_star:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Star', rdfs__label: 'Star'})
CREATE (c_pb:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#PlanetaryBody', rdfs__label: 'PlanetaryBody'})
CREATE (c_moon:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Moon', rdfs__label: 'Moon'})
CREATE (c_plan:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Planet', rdfs__label: 'Planet'})
CREATE (c_dp:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#DwarfPlanet', rdfs__label: 'DwarfPlanet'})
CREATE (c_ast:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Astronomer', rdfs__label: 'Astronomer'})
CREATE (c_spa:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#SpaceAgency', rdfs__label: 'SpaceAgency'})

CREATE (c_star)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_pb)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_moon)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_plan)-[:rdfs__subClassOf]->(c_pb)
CREATE (c_dp)-[:rdfs__subClassOf]->(c_pb)
CREATE (c_ast)-[:rdfs__subClassOf]->(c_ag)
CREATE (c_spa)-[:rdfs__subClassOf]->(c_ag)

CREATE (p_orb:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS', rdfs__label: 'ORBITS'})
CREATE (p_loc:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#LOCATED_IN', rdfs__label: 'LOCATED_IN'})
CREATE (p_exp:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#EXPLORED', rdfs__label: 'EXPLORED'})
CREATE (p_nxt:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#NEXT_REGION', rdfs__label: 'NEXT_REGION'})
CREATE (p_osi:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS_SUN_INDIRECTLY', rdfs__label: 'ORBITS_SUN_INDIRECTLY'})
CREATE (p_ili:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#INDIRECTLY_LOCATED_IN', rdfs__label: 'INDIRECTLY_LOCATED_IN'})
CREATE (p_exr:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#EXPLORED_REGION', rdfs__label: 'EXPLORED_REGION'})
CREATE (p_dis:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#DISCOVERED_BY', rdfs__label: 'DISCOVERED_BY'})
CREATE (p_opb:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#OPERATED_BY', rdfs__label: 'OPERATED_BY'})

CREATE (p_orb)-[:rdfs__domain]->(c_cb), (p_orb)-[:rdfs__range]->(c_cb)
CREATE (p_loc)-[:rdfs__domain]->(c_cb), (p_loc)-[:rdfs__range]->(c_reg)
CREATE (p_exp)-[:rdfs__domain]->(c_mis), (p_exp)-[:rdfs__range]->(c_cb)
CREATE (p_nxt)-[:rdfs__domain]->(c_reg), (p_nxt)-[:rdfs__range]->(c_reg)
CREATE (p_osi)-[:rdfs__domain]->(c_moon), (p_osi)-[:rdfs__range]->(c_star)
CREATE (p_ili)-[:rdfs__domain]->(c_moon), (p_ili)-[:rdfs__range]->(c_reg)
CREATE (p_exr)-[:rdfs__domain]->(c_mis), (p_exr)-[:rdfs__range]->(c_reg)
CREATE (p_dis)-[:rdfs__domain]->(c_cb), (p_dis)-[:rdfs__range]->(c_ast)
CREATE (p_opb)-[:rdfs__domain]->(c_mis), (p_opb)-[:rdfs__range]->(c_spa);

// Link all initial LPG nodes via INSTANCE_OF
MATCH (n) WHERE NOT n:Resource
UNWIND labels(n) AS lbl
MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl})
MERGE (n)-[:INSTANCE_OF]->(cls);
"""

    header = """// ============================================================================
// INF 528 - Final Project - Complete Reproducible Neo4j Cypher Export
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// Parts:
//   A. Scaled Pure LPG (36 domain nodes, 59 explicit relationships)
//   B. 3-Level RDFS Ontology Layer + INSTANCE_OF links (mirrors rdflib-neo4j)
//   C. 3 Chained Cypher Inference Rules (inferred: true)
//   D. Live Wikidata Knowledge Base Enrichment (source: 'wikidata')
//   E. Neo4j Range Indexes for Query Performance Optimization
// ============================================================================
"""
    full = "\n\n".join([header, part_a, ontology_cypher, part_c, part_d, part_e]) + "\n"
    OUT_EXPORT.write_text(full, encoding="utf-8")
    print(f"Wrote complete reproducible Cypher export: {OUT_EXPORT}")
    return OUT_EXPORT


def run_pipeline() -> dict:
    load_dotenv(ROOT_DIR / ".env")
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "")
    database = os.getenv("NEO4J_DATABASE", "solarsystem")

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        with driver.session(database=database) as session:
            # Drop only our user range indexes (never touch constraint-owned indexes like n10s_unique_uri)
            for rec in session.run("SHOW INDEXES YIELD name, type, owningConstraint WHERE type = 'RANGE' AND owningConstraint IS NULL RETURN name"):
                session.run(f"DROP INDEX `{rec['name']}` IF EXISTS").consume()
            session.run("MATCH (n) DETACH DELETE n").consume()

            # Stage 1: Scaled Pure LPG
            for stmt in split_cypher((CYPHER_DIR / "01_lpg_create.cypher").read_text(encoding="utf-8")):
                session.run(stmt).consume()

            stage1_counts = session.run(
                """
                RETURN
                  COUNT { MATCH (n) } AS nodes,
                  COUNT { MATCH ()-[r]->() } AS relationships,
                  COUNT { MATCH (m:Moon)-[:ORBITS_SUN_INDIRECTLY]->(:Star {name: 'Sun'}) } AS pre_inference_query
                """
            ).single().data()
            print("Stage 1 (Pure LPG):", stage1_counts)

        # Stage 2a: Import 3-level RDFS ontology into Neo4j via rdflib-neo4j
        store_cfg = Neo4jStoreConfig(
            auth_data={"uri": uri, "user": user, "pwd": password, "database": database},
            custom_prefixes={"ss": "http://inf528.gsu.edu.tr/solar-system#"},
            handle_vocab_uri_strategy=HANDLE_VOCAB_URI_STRATEGY.SHORTEN,
            batching=False,
        )
        rdf_graph = Graph(store=Neo4jStore(config=store_cfg))
        rdf_graph.parse(str(ONT_TTL), format="turtle")
        rdf_graph.close(True)
        print("Stage 2a: Loaded RDFS ontology via rdflib-neo4j.")

        with driver.session(database=database) as session:
            # Stage 2b: INSTANCE_OF links
            val_stmts = split_cypher((CYPHER_DIR / "02_ontology_links_and_validation.cypher").read_text(encoding="utf-8"))
            session.run(val_stmts[0]).consume()

            # Stage 2c: 3 Chained Cypher Inference Rules
            for stmt in split_cypher((CYPHER_DIR / "03_inference_rules.cypher").read_text(encoding="utf-8")):
                session.run(stmt).consume()

            inferred_counts = session.run(
                """
                MATCH ()-[r]->() WHERE r.inferred = true
                RETURN type(r) AS rel_type, count(r) AS cnt
                ORDER BY rel_type
                """
            ).data()
            print("Stage 2c (Chained Inference):", inferred_counts)

            # Stage 3: Apply live Wikidata enrichment (properties + Astronomer/SpaceAgency + DISCOVERED_BY/OPERATED_BY)
            for stmt in split_cypher((CYPHER_DIR / "04_wikidata_enrichment.cypher").read_text(encoding="utf-8")):
                session.run(stmt).consume()

            # Re-verify INSTANCE_OF coverage & run 3-level RDFS Domain/Range validation across ALL edges
            unlinked = session.run(val_stmts[1]).single()["unlinked_domain_nodes"]
            audit = session.run(val_stmts[2]).data()
            total_checked = sum(r["checked_edges"] for r in audit)
            total_violations = sum(r["violations"] for r in audit)

            final_stats = session.run(
                """
                RETURN
                  COUNT { MATCH (n) } AS total_nodes,
                  COUNT { MATCH (n) WHERE NOT n:Resource } AS domain_nodes,
                  COUNT { MATCH (n) WHERE NOT n:Resource AND coalesce(n.source, '') <> 'wikidata' } AS hand_built_nodes,
                  COUNT { MATCH (n) WHERE n.source = 'wikidata' } AS wikidata_new_nodes,
                  COUNT { MATCH (n) WHERE n.wikidata_enriched = true } AS wikidata_enriched_nodes,
                  COUNT { MATCH (n:Resource:rdfs__Class) } AS rdfs_classes,
                  COUNT { MATCH (n:Resource:rdf__Property) } AS rdfs_properties,
                  COUNT { MATCH ()-[r]->() } AS total_relationships,
                  COUNT { MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource AND coalesce(r.inferred, false) = false AND coalesce(r.source, '') <> 'wikidata' } AS explicit_rels,
                  COUNT { MATCH ()-[r]->() WHERE r.inferred = true } AS inferred_rels,
                  COUNT { MATCH ()-[r]->() WHERE r.source = 'wikidata' } AS wikidata_rels,
                  COUNT { MATCH ()-[r:INSTANCE_OF]->() } AS instance_of_rels
                """
            ).single().data()

            summary = {
                "stage1_lpg": stage1_counts,
                "inferred_breakdown": inferred_counts,
                "unlinked_domain_nodes": unlinked,
                "validation_total_checked": total_checked,
                "validation_total_violations": total_violations,
                "validation_audit": audit,
                "final_kg": final_stats,
            }
    finally:
        driver.close()

    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    build_full_cypher_export()
    print("Final KG Summary:", json.dumps(final_stats, indent=2))
    print(f"RDFS Domain/Range Audit: {total_checked} edges checked, {total_violations} violations, {unlinked} unlinked nodes.")
    return summary


if __name__ == "__main__":
    run_pipeline()

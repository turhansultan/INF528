#!/usr/bin/env python3
"""
Builds the complete, standalone deliverable `cypher/graph_export.cypher` containing:
  - Section A: Scaled LPG CREATE statements (105 domain nodes, 216 explicit rels)
  - Section B: RDFS Ontology Class & Property definitions (CREATE/MERGE for :Resource:Class,
               :Resource:Property, subClassOf, subPropertyOf, domain, range — generated
               directly from ontology/kvkk_ontology.ttl so the export is 100% self-contained!)
  - Section C: INSTANCE_OF links + 8 Chained Cypher Inference Rules (145 inferred rels)
  - Section D: Wikidata External KB Enrichment (15 QIDs, 14 :ExternalEntity, 19 wikidata edges)
  - Section E: 22 Neo4j Range Indexes for Query Performance Optimization

Also generates `docs/entity_relation_list.md` summarizing the complete scaled schema.
"""

from __future__ import annotations

import json
from pathlib import Path
from rdflib import Graph, RDF, RDFS

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def q(val: str) -> str:
    return json.dumps(val, ensure_ascii=False)


def ontology_ttl_to_cypher(ttl_path: Path) -> str:
    g = Graph()
    g.parse(str(ttl_path), format="turtle")

    lines = [
        "// --- RDFS Ontology Classes (:Resource:Class) ---",
    ]
    classes = sorted(g.subjects(RDF.type, RDFS.Class), key=str)
    for cls_uri in classes:
        label = str(g.value(cls_uri, RDFS.label) or str(cls_uri).split("#")[-1])
        comment = str(g.value(cls_uri, RDFS.comment) or "")
        lines.append(
            f"MERGE (c:Resource:Class {{uri: {q(str(cls_uri))}}}) "
            f"SET c.label = {q(label)}, c.comment = {q(comment)};"
        )

    lines.append("\n// --- RDFS Class Hierarchy (subClassOf) ---")
    for sub, _, sup in sorted(g.triples((None, RDFS.subClassOf, None)), key=lambda t: (str(t[0]), str(t[2]))):
        lines.append(
            f"MATCH (a:Resource:Class {{uri: {q(str(sub))}}}), (b:Resource:Class {{uri: {q(str(sup))}}}) "
            f"MERGE (a)-[:subClassOf]->(b);"
        )

    lines.append("\n// --- RDFS Ontology Properties (:Resource:Property) ---")
    props = sorted(g.subjects(RDF.type, RDF.Property), key=str)
    for prop_uri in props:
        label = str(g.value(prop_uri, RDFS.label) or str(prop_uri).split("#")[-1])
        comment = str(g.value(prop_uri, RDFS.comment) or "")
        lines.append(
            f"MERGE (p:Resource:Property {{uri: {q(str(prop_uri))}}}) "
            f"SET p.label = {q(label)}, p.comment = {q(comment)};"
        )

    lines.append("\n// --- RDFS Property Hierarchy (subPropertyOf), Domain & Range ---")
    for sub, _, sup in sorted(g.triples((None, RDFS.subPropertyOf, None)), key=lambda t: (str(t[0]), str(t[2]))):
        lines.append(
            f"MATCH (a:Resource:Property {{uri: {q(str(sub))}}}), (b:Resource:Property {{uri: {q(str(sup))}}}) "
            f"MERGE (a)-[:subPropertyOf]->(b);"
        )
    for prop, _, dom in sorted(g.triples((None, RDFS.domain, None)), key=lambda t: (str(t[0]), str(t[2]))):
        lines.append(
            f"MATCH (p:Resource:Property {{uri: {q(str(prop))}}}), (c:Resource:Class {{uri: {q(str(dom))}}}) "
            f"MERGE (p)-[:domain]->(c);"
        )
    for prop, _, rng in sorted(g.triples((None, RDFS.range, None)), key=lambda t: (str(t[0]), str(t[2]))):
        lines.append(
            f"MATCH (p:Resource:Property {{uri: {q(str(prop))}}}), (c:Resource:Class {{uri: {q(str(rng))}}}) "
            f"MERGE (p)-[:range]->(c);"
        )
    return "\n".join(lines)


def main() -> None:
    lpg_sql = (PROJECT_ROOT / "cypher" / "01_lpg_create.cypher").read_text(encoding="utf-8")
    ont_sql = ontology_ttl_to_cypher(PROJECT_ROOT / "ontology" / "kvkk_ontology.ttl")
    inf_sql = (PROJECT_ROOT / "cypher" / "02_ontology_and_inference.cypher").read_text(encoding="utf-8")
    wd_sql = (PROJECT_ROOT / "cypher" / "03_wikidata_enrichment.cypher").read_text(encoding="utf-8")
    idx_sql = (PROJECT_ROOT / "cypher" / "04_indexes.cypher").read_text(encoding="utf-8")

    export_text = (
        "// ============================================================================\n"
        "// INF 528 - Final Project - Complete Self-Contained Neo4j Cypher Export\n"
        "// Domain: Full-Scale Turkish Personal Data Protection Law (6698 KVKK) KG\n"
        "//\n"
        "// Contents:\n"
        "//   Section A : Scaled LPG (105 domain nodes, 216 explicit relationships)\n"
        "//   Section B : RDFS Ontology Definitions (40 Classes, 42 Properties, subClassOf, subPropertyOf, domain, range)\n"
        "//   Section C : INSTANCE_OF links + 8 Chained Cypher Inference Rules (145 inferred:true rels)\n"
        "//   Section D : Wikidata External KB Enrichment (15 QIDs, 14 :ExternalEntity, 19 source:'wikidata' rels)\n"
        "//   Section E : 22 Neo4j Range Indexes for Query Performance Optimization\n"
        "// ============================================================================\n\n"
        "// ==================== SECTION A: SCALED LPG CONSTRUCTION ====================\n"
        + lpg_sql
        + "\n\n// ==================== SECTION B: RDFS ONTOLOGY DEFINITIONS ====================\n"
        + ont_sql
        + "\n\n// ==================== SECTION C: INSTANCE_OF & CHAINED INFERENCE ====================\n"
        + inf_sql
        + "\n\n// ==================== SECTION D: WIKIDATA EXTERNAL KB ENRICHMENT ====================\n"
        + wd_sql
        + "\n\n// ==================== SECTION E: PERFORMANCE RANGE INDEXES ====================\n"
        + idx_sql
        + "\n"
    )
    out_path = PROJECT_ROOT / "cypher" / "graph_export.cypher"
    out_path.write_text(export_text, encoding="utf-8")
    print(f"[OK] Generated complete standalone Cypher export: {out_path} ({len(export_text.splitlines())} lines)")


if __name__ == "__main__":
    main()

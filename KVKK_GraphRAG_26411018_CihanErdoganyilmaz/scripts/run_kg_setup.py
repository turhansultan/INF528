#!/usr/bin/env python3
"""
INF 528 - Final Project: End-to-End Scaled KG Builder (Tasks 1 & 2)
  1. Ensures dedicated Neo4j database `kvkk_final` exists and is online
     (never touches Assignment #4's `kvkk` or sample `neo4j` database!).
  2. Executes cypher/01_lpg_create.cypher (105 domain nodes, 224+ explicit rels).
  3. Builds & loads scaled RDFS ontology (ontology/kvkk_ontology.ttl) via rdflib-neo4j.
  4. Executes cypher/02_ontology_and_inference.cypher (INSTANCE_OF + 8 chained inference rules).
  5. Verifies 0 unlinked nodes, 0 Domain/Range violations + 2 rolled-back negative tests.
  6. Prints full scaled KG totals & chained inference summary.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import ClientError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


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


def split_cypher_statements(sql_text: str) -> list[str]:
    lines = [line for line in sql_text.splitlines() if not line.strip().startswith("//")]
    text = "\n".join(lines)
    statements: list[str] = []
    buf: list[str] = []
    in_quote: str | None = None
    escaped = False

    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_quote:
            buf.append(ch)
            escaped = True
            continue
        if in_quote:
            buf.append(ch)
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ("'", '"'):
            in_quote = ch
            buf.append(ch)
            continue
        if ch == ";":
            stmt = "".join(buf).strip()
            if stmt:
                statements.append(stmt)
            buf = []
        else:
            buf.append(ch)

    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def ensure_database(driver, target_db: str) -> str:
    if target_db == "neo4j":
        return "neo4j"
    try:
        with driver.session(database="system") as sys_session:
            sys_session.run(f"CREATE DATABASE `{target_db}` IF NOT EXISTS").consume()
            for _ in range(30):
                rec = sys_session.run(
                    "SHOW DATABASE $name YIELD currentStatus RETURN currentStatus",
                    name=target_db,
                ).single()
                if rec and rec["currentStatus"] == "online":
                    print(f"[OK] Dedicated database '{target_db}' is online.")
                    return target_db
                time.sleep(0.5)
        return target_db
    except ClientError as exc:
        print(f"[INFO] Cannot create separate database '{target_db}' ({exc.code}).")
        return "neo4j"


DOMAIN_RANGE_CHECK_QUERY = """
MATCH (s)-[r]->(o)
WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF'
MATCH (p:Resource:Property {label: type(r)})
OPTIONAL MATCH (p)-[:domain]->(dom:Resource:Class)
OPTIONAL MATCH (p)-[:range]->(rng:Resource:Class)
OPTIONAL MATCH (s)-[:INSTANCE_OF]->(sClass:Resource:Class)
OPTIONAL MATCH (o)-[:INSTANCE_OF]->(oClass:Resource:Class)
WITH s, r, o, dom, rng, sClass, oClass,
     (dom IS NULL OR (sClass IS NOT NULL AND EXISTS { MATCH (sClass)-[:subClassOf*0..]->(dom) })) AS domainOk,
     (rng IS NULL OR (oClass IS NOT NULL AND EXISTS { MATCH (oClass)-[:subClassOf*0..]->(rng) })) AS rangeOk
WHERE NOT domainOk OR NOT rangeOk
RETURN s.name AS Source, type(r) AS Relationship, o.name AS Target,
       sClass.label AS ActualDomain, dom.label AS ExpectedDomain,
       oClass.label AS ActualRange, rng.label AS ExpectedRange
"""


def run_negative_validation_tests(session) -> None:
    print("\n" + "=" * 72)
    print("NEGATIVE VALIDATION PROOF (Rolled-back Transaction)")
    print("=" * 72)
    tx = session.begin_transaction()
    try:
        # Violation 1: Normative hierarchy violation (Statute BASED_ON Regulation)
        tx.run(
            "MATCH (k:Statute {id: 'doc_kvkk'}), (reg:Regulation {id: 'doc_verbis_yon'}) "
            "CREATE (k)-[:BASED_ON]->(reg)"
        ).consume()
        # Violation 2: Ultra vires sanction authority (SupervisoryAuthority IMPOSES CriminalPenalty)
        tx.run(
            "MATCH (board:SupervisoryAuthority {id: 'actor_kurul'}), (cp:CriminalPenalty {id: 'sanc_tck_135'}) "
            "CREATE (board)-[:IMPOSES]->(cp)"
        ).consume()
        violations = list(tx.run(DOMAIN_RANGE_CHECK_QUERY))
        print(f"Injected 2 illegal relations -> Validator caught {len(violations)} violations:")
        for v in violations:
            print("  [VIOLATION CAUGHT]", dict(v))
    finally:
        tx.rollback()
        print("[OK] Rolled back test transaction; KG remains clean.")


def main() -> int:
    uri, user, password, target_db = get_neo4j_config()
    print(f"Connecting to Neo4j at {uri} (target database: {target_db})...")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        active_db = ensure_database(driver, target_db)
        if active_db == "neo4j" and target_db != "neo4j":
            print(f"[SAFETY STOP] Refusing to fall back to default 'neo4j' database (requested '{target_db}').")
            return 2

        # Step 1: Drop user range indexes (if any) and rebuild clean LPG
        with driver.session(database=active_db) as session:
            for row in list(session.run("SHOW RANGE INDEXES YIELD name RETURN name")):
                idx_name = row["name"]
                if idx_name.startswith("idx_"):
                    session.run(f"DROP INDEX `{idx_name}` IF EXISTS").consume()
            session.run("MATCH (n) DETACH DELETE n").consume()

            lpg_file = PROJECT_ROOT / "cypher" / "01_lpg_create.cypher"
            for stmt in split_cypher_statements(lpg_file.read_text(encoding="utf-8")):
                session.run(stmt).consume()
            lpg_counts = session.run(
                "MATCH (n) WITH count(n) AS nodes MATCH ()-[r]->() RETURN nodes, count(r) AS rels"
            ).single()
            print(f"[OK] Step 1 LPG built: {lpg_counts['nodes']} domain nodes, {lpg_counts['rels']} explicit rels.")
    finally:
        driver.close()

    # Step 2: Build & load scaled RDFS ontology via rdflib-neo4j
    subprocess.run([sys.executable, str(PROJECT_ROOT / "ontology" / "build_ontology.py")], check=True)
    subprocess.run([sys.executable, str(PROJECT_ROOT / "ontology" / "load_ontology.py")], check=True)

    # Step 3: Execute INSTANCE_OF + 8 chained inference rules & verify
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session(database=active_db) as session:
            inf_file = PROJECT_ROOT / "cypher" / "02_ontology_and_inference.cypher"
            for stmt in split_cypher_statements(inf_file.read_text(encoding="utf-8")):
                session.run(stmt).consume()
            print("[OK] Step 3 INSTANCE_OF + 8 Chained Inference Rules executed.")

            # Verify completeness & 0 Domain/Range violations
            unlinked = session.run(
                "MATCH (n) WHERE NOT n:Resource OPTIONAL MATCH (n)-[r:INSTANCE_OF]->(:Resource:Class) "
                "RETURN count(n) AS total, count(r) AS linked, count(n)-count(r) AS unlinked"
            ).single()
            print(f"[CHECK] INSTANCE_OF coverage: {dict(unlinked)}")

            # Check any relationship type missing from RDFS ontology
            unmapped_rels = list(session.run(
                "MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF' "
                "AND NOT EXISTS { MATCH (:Resource:Property {label: type(r)}) } "
                "RETURN DISTINCT type(r) AS UnmappedRel"
            ))
            print(f"[CHECK] Unmapped relationship types: {[r['UnmappedRel'] for r in unmapped_rels]}")

            violations = list(session.run(DOMAIN_RANGE_CHECK_QUERY))
            print(f"[CHECK] Domain/Range violations: {len(violations)}")
            for v in violations:
                print("  [VIOLATION]", dict(v))

            run_negative_validation_tests(session)

            # Print verification queries
            print("\n" + "=" * 72)
            print("SCALED KG SUMMARY & CHAINED INFERENCE BREAKDOWN")
            print("=" * 72)
            for row in session.run(
                "MATCH ()-[r {inferred: true}]->() "
                "RETURN r.chainStage AS Stage, type(r) AS RelType, r.rule AS Rule, count(r) AS Count "
                "ORDER BY Stage, Count DESC"
            ):
                print(" ", dict(row))

            totals = session.run(
                "MATCH (n) "
                "WITH count(n) AS allNodes, "
                "     count(CASE WHEN NOT n:Resource THEN 1 END) AS domainNodes, "
                "     count(CASE WHEN n:Resource THEN 1 END) AS ontologyNodes "
                "MATCH ()-[r]->() "
                "RETURN allNodes, domainNodes, ontologyNodes, count(r) AS allRels, "
                "       count(CASE WHEN r.inferred = true THEN 1 END) AS inferredRels, "
                "       count(CASE WHEN type(r) = 'INSTANCE_OF' THEN 1 END) AS instanceOfRels"
            ).single()
            print("\n[TOTALS]", dict(totals))
            if violations or unlinked["unlinked"] > 0 or unmapped_rels:
                return 1
        return 0
    finally:
        driver.close()


if __name__ == "__main__":
    sys.exit(main())

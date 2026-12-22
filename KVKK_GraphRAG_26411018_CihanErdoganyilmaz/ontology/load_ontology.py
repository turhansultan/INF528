#!/usr/bin/env python3
"""
INF 528 - Final Project - Task 2 (Part B): Load Scaled RDFS Ontology (.ttl) into Neo4j
using `rdflib-neo4j` (compatible with both local Neo4j and Neo4j AuraDB).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase
from rdflib import Graph, Namespace
from rdflib_neo4j import HANDLE_VOCAB_URI_STRATEGY, Neo4jStore, Neo4jStoreConfig

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TTL_PATH = PROJECT_ROOT / "ontology" / "kvkk_ontology.ttl"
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


def main() -> int:
    if not TTL_PATH.exists():
        print(f"[ERROR] Ontology file not found: {TTL_PATH}. Run build_ontology.py first.")
        return 1

    uri, user, password, database = get_neo4j_config()
    print(f"Loading scaled RDFS ontology ({TTL_PATH.name}) into Neo4j '{database}' via rdflib-neo4j...")

    # Clean previous ontology :Resource nodes (leaving LPG nodes untouched!) for idempotency
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session(database=database) as s:
            s.run("MATCH (r:Resource) DETACH DELETE r").consume()
    finally:
        driver.close()

    auth_data = {
        "uri": uri,
        "database": database,
        "user": user,
        "pwd": password,
    }
    prefixes = {
        "kvkk": Namespace("http://example.org/turkish-law/kvkk#"),
    }

    config = Neo4jStoreConfig(
        auth_data=auth_data,
        custom_prefixes=prefixes,
        handle_vocab_uri_strategy=HANDLE_VOCAB_URI_STRATEGY.IGNORE,
        batching=True,
        batch_size=5000,
    )

    store = Neo4jStore(config=config)
    neo4j_rdf_graph = Graph(store=store)
    neo4j_rdf_graph.parse(str(TTL_PATH), format="turtle")
    neo4j_rdf_graph.close(commit_pending_transaction=True)
    print("[OK] Scaled RDFS ontology successfully loaded into Neo4j via rdflib-neo4j!")

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session(database=database) as s:
            print("\n=== Verification of Loaded Ontology in Neo4j ===")
            for row in s.run(
                "MATCH (r:Resource) RETURN labels(r) AS Labels, count(r) AS Count ORDER BY Count DESC"
            ):
                print(" ", dict(row))
            for row in s.run(
                "MATCH (a:Resource)-[r]->(b:Resource) RETURN type(r) AS RelType, count(r) AS Count ORDER BY Count DESC"
            ):
                print(" ", dict(row))
    finally:
        driver.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())

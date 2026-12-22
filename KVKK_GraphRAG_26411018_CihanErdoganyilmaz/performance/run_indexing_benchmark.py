#!/usr/bin/env python3
"""
INF 528 - Final Project - Task 5 (Part A): Range Indexing Performance Benchmark
Compares Neo4j EXPLAIN plans, PROFILE DB hits, and warm query latency BEFORE vs. AFTER
creating range indexes from cypher/04_indexes.cypher on database `kvkkfinal`.
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from neo4j import GraphDatabase

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

BENCHMARK_QUERIES: list[dict[str, str]] = [
    {
        "id": "IQ1",
        "name": "Article ID Point Lookup",
        "indexed_target": ":Article(id)",
        "cypher": "MATCH (a:Article {id: 'art_kvkk_9'}) RETURN a.name AS name, a.summary AS summary",
    },
    {
        "id": "IQ2",
        "name": "Article Name Lookup + Obligation Join",
        "indexed_target": ":Article(name)",
        "cypher": "MATCH (a:Article {name: 'KVKK Madde 12'})-[:DEFINES_OBLIGATION]->(ob) RETURN a.name AS article, ob.name AS obligation",
    },
    {
        "id": "IQ3",
        "name": "Article Range Query (articleNo 10..18)",
        "indexed_target": ":Article(articleNo)",
        "cypher": "MATCH (a:Article) WHERE a.articleNo >= 10 AND a.articleNo <= 18 RETURN a.name AS name, a.articleNo AS no ORDER BY no",
    },
    {
        "id": "IQ4",
        "name": "ProcessingActivity Audit by ID (Inferred)",
        "indexed_target": ":ProcessingActivity(id)",
        "cypher": "MATCH (act:ProcessingActivity {id: 'act_genetik_lab'})-[r:EXPOSED_TO_SANCTION]->(s) RETURN act.name AS act, s.name AS sanction, r.inferred AS inferred",
    },
    {
        "id": "IQ5",
        "name": "ProcessingActivity Filter by Sector",
        "indexed_target": ":ProcessingActivity(sector)",
        "cypher": "MATCH (act:ProcessingActivity {sector: 'İnsan Kaynakları'})-[:PROCESSES]->(d) RETURN act.name AS act, d.name AS data",
    },
    {
        "id": "IQ6",
        "name": "RDFS Ontology subClassOf* Lookup",
        "indexed_target": ":Class(label)",
        "cypher": "MATCH (d)-[:INSTANCE_OF]->(c:Class)-[:subClassOf*0..]->(p:Class {label: 'PersonalData'}) RETURN d.name AS data, c.label AS cls",
    },
    {
        "id": "IQ7",
        "name": "5-Hop Constitutional Grounding Path",
        "indexed_target": ":ProcessingActivity(id)",
        "cypher": "MATCH p = (act:ProcessingActivity {id: 'act_genetik_lab'})-[:MUST_COMPLY_WITH]->(ob)<-[:DEFINES_OBLIGATION]-(a1:Article)-[:REFERS_TO]->(a2:Article)-[:PART_OF]->(st:Statute)-[:GROUNDED_IN]->(con:Constitution) RETURN length(p) AS hops, [n IN nodes(p) | n.name] AS path LIMIT 10",
    },
    {
        "id": "IQ8",
        "name": "Wikidata External Entity Lookup by QID",
        "indexed_target": ":ExternalEntity(wikidata_id)",
        "cypher": "MATCH (n)-[r:WD_APPLIES_TO_JURISDICTION {source: 'wikidata'}]->(e:ExternalEntity {wikidata_id: 'Q43'}) RETURN n.name AS entity, e.name AS jurisdiction",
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


def _get_field(plan: Any, *keys: str, default: Any = None) -> Any:
    for k in keys:
        if isinstance(plan, dict) and k in plan:
            return plan[k]
        if hasattr(plan, k):
            return getattr(plan, k)
    return default


def sum_db_hits(plan: Any) -> int:
    if plan is None:
        return 0
    hits = int(_get_field(plan, "dbHits", "db_hits", default=0) or 0)
    children = _get_field(plan, "children", default=[]) or []
    for child in children:
        hits += sum_db_hits(child)
    return hits


def collect_scan_operators(plan: Any, ops: list[str] | None = None) -> list[str]:
    if ops is None:
        ops = []
    if plan is None:
        return ops
    op_type = str(_get_field(plan, "operatorType", "operator_type", default="") or "")
    if any(k in op_type for k in ("Scan", "Seek")):
        ops.append(op_type.split("@")[0])
    children = _get_field(plan, "children", default=[]) or []
    for child in children:
        collect_scan_operators(child, ops)
    return ops


def measure_queries(session, warmup_runs: int = 5, timed_runs: int = 30) -> list[dict[str, Any]]:
    results = []
    for q in BENCHMARK_QUERIES:
        cypher = q["cypher"]

        # 1. EXPLAIN plan
        exp_summary = session.run(f"EXPLAIN {cypher}").consume()
        exp_ops = collect_scan_operators(exp_summary.plan)

        # 2. PROFILE plan (exact DB hits & actual rows)
        prof_res = session.run(f"PROFILE {cypher}")
        rows = list(prof_res)
        prof_summary = prof_res.consume()
        db_hits = sum_db_hits(prof_summary.profile)
        prof_ops = collect_scan_operators(prof_summary.profile)

        # 3. Warm latency measurement (client round-trip ms across N iterations)
        for _ in range(warmup_runs):
            list(session.run(cypher))
        latencies_ms: list[float] = []
        for _ in range(timed_runs):
            t0 = time.perf_counter()
            list(session.run(cypher))
            latencies_ms.append((time.perf_counter() - t0) * 1000.0)

        results.append(
            {
                "id": q["id"],
                "name": q["name"],
                "indexed_target": q["indexed_target"],
                "cypher": cypher,
                "rows_returned": len(rows),
                "explain_operators": exp_ops,
                "profile_operators": prof_ops,
                "db_hits": db_hits,
                "median_ms": round(statistics.median(latencies_ms), 3),
                "mean_ms": round(statistics.mean(latencies_ms), 3),
            }
        )
    return results


def drop_user_indexes(session) -> None:
    for row in list(session.run("SHOW RANGE INDEXES YIELD name RETURN name")):
        name = row["name"]
        if name.startswith("idx_"):
            session.run(f"DROP INDEX `{name}` IF EXISTS").consume()


def create_user_indexes(session) -> list[str]:
    sql = (PROJECT_ROOT / "cypher" / "04_indexes.cypher").read_text(encoding="utf-8")
    created = []
    for line in sql.splitlines():
        s = line.strip().rstrip(";")
        if s.upper().startswith("CREATE RANGE INDEX"):
            session.run(s).consume()
            created.append(s)
    session.run("CALL db.awaitIndexes(30)").consume()
    return created


def main() -> int:
    uri, user, password, database = get_neo4j_config()
    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        with driver.session(database=database) as session:
            print(f"=== Running Indexing Benchmark on Neo4j '{database}' ===")
            drop_user_indexes(session)
            # Clear query plan cache so EXPLAIN/PROFILE rebuilds cleanly without indexes
            try:
                session.run("CALL db.clearQueryCaches()").consume()
            except Exception:
                pass
            before = measure_queries(session)
            print("[OK] Measured BEFORE indexing (no user range indexes).")

            created_indexes = create_user_indexes(session)
            try:
                session.run("CALL db.clearQueryCaches()").consume()
            except Exception:
                pass
            after = measure_queries(session)
            print(f"[OK] Created {len(created_indexes)} range indexes and measured AFTER indexing.")

            online_indexes = [
                dict(r)
                for r in session.run(
                    "SHOW RANGE INDEXES YIELD name, labelsOrTypes, properties, state "
                    "WHERE name STARTS WITH 'idx_' RETURN name, labelsOrTypes, properties, state ORDER BY name"
                )
            ]
    finally:
        driver.close()

    comparisons = []
    total_hits_before = 0
    total_hits_after = 0
    total_med_before = 0.0
    total_med_after = 0.0

    print("\n| ID | Query | Operator (Before -> After) | DB Hits (Before -> After) | Savings | Median ms (Before -> After) |")
    print("|---|---|---|---|---|---|")
    for b, a in zip(before, after):
        hb, ha = b["db_hits"], a["db_hits"]
        saving_pct = ((hb - ha) / hb * 100.0) if hb > 0 else 0.0
        lat_pct = ((b["median_ms"] - a["median_ms"]) / b["median_ms"] * 100.0) if b["median_ms"] > 0 else 0.0
        total_hits_before += hb
        total_hits_after += ha
        total_med_before += b["median_ms"]
        total_med_after += a["median_ms"]

        b_op = b["explain_operators"][0] if b["explain_operators"] else "—"
        a_op = a["explain_operators"][0] if a["explain_operators"] else "—"
        print(
            f"| {b['id']} | {b['name']} | {b_op} -> {a_op} | {hb} -> {ha} | -{saving_pct:.1f}% | "
            f"{b['median_ms']:.3f} -> {a['median_ms']:.3f} ({-lat_pct:+.1f}%) |"
        )
        comparisons.append(
            {
                "id": b["id"],
                "name": b["name"],
                "indexed_target": b["indexed_target"],
                "cypher": b["cypher"],
                "rows_returned": a["rows_returned"],
                "before_operators": b["explain_operators"],
                "after_operators": a["explain_operators"],
                "before_db_hits": hb,
                "after_db_hits": ha,
                "db_hits_reduction_pct": round(saving_pct, 2),
                "before_median_ms": b["median_ms"],
                "after_median_ms": a["median_ms"],
                "before_mean_ms": b["mean_ms"],
                "after_mean_ms": a["mean_ms"],
                "latency_reduction_pct": round(lat_pct, 2),
            }
        )

    overall_hit_reduction = (
        (total_hits_before - total_hits_after) / total_hits_before * 100.0
        if total_hits_before > 0
        else 0.0
    )
    overall_lat_reduction = (
        (total_med_before - total_med_after) / total_med_before * 100.0
        if total_med_before > 0
        else 0.0
    )

    payload = {
        "database": database,
        "indexes_created": len(online_indexes),
        "online_indexes": online_indexes,
        "summary": {
            "total_db_hits_before": total_hits_before,
            "total_db_hits_after": total_hits_after,
            "overall_db_hits_reduction_pct": round(overall_hit_reduction, 2),
            "sum_median_ms_before": round(total_med_before, 3),
            "sum_median_ms_after": round(total_med_after, 3),
            "overall_median_latency_reduction_pct": round(overall_lat_reduction, 2),
        },
        "queries": comparisons,
    }

    out_path = PROJECT_ROOT / "performance" / "indexing_results.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[SUMMARY] Total DB Hits: {total_hits_before} -> {total_hits_after} (-{overall_hit_reduction:.1f}%)")
    print(f"[SUMMARY] Sum Median Latency: {total_med_before:.3f}ms -> {total_med_after:.3f}ms (-{overall_lat_reduction:.1f}%)")
    print(f"[OK] Saved {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

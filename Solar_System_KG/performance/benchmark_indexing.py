"""
INF 528 - Final Project: Performance Optimization — Neo4j Range Indexing Benchmark
Compares EXPLAIN plans, PROFILE DB hits, and average query latency BEFORE and AFTER
creating Range Indexes on frequently queried labels/properties.

Outputs:
  - outputs/indexing_benchmark.json
  - performance/indexing_performance_report.md
"""

from __future__ import annotations

import json
import os
import statistics
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

ROOT_DIR = Path(__file__).resolve().parent.parent
INDEX_CYPHER = ROOT_DIR / "cypher" / "05_indexes.cypher"
OUT_JSON = ROOT_DIR / "outputs" / "indexing_benchmark.json"
OUT_MD = ROOT_DIR / "performance" / "indexing_performance_report.md"

BENCHMARK_QUERIES = [
    {
        "id": "Q1",
        "name": "Exact Moon Lookup + Inferred Orbit",
        "description": "Lookup Europa by name and traverse inferred ORBITS_SUN_INDIRECTLY edge.",
        "cypher": (
            "MATCH (m:Moon {name: 'Europa'})-[r:ORBITS_SUN_INDIRECTLY]->(s:Star) "
            "RETURN m.name AS moon, s.name AS star, r.via_body AS via_body, r.inferred AS inferred"
        ),
    },
    {
        "id": "Q2",
        "name": "Range Filter on Moon Discovery Year + Wikidata Discoverer",
        "description": "Range predicate (discovery_year >= 1610 AND discovery_year <= 1700) joined with Wikidata DISCOVERED_BY.",
        "cypher": (
            "MATCH (m:Moon)-[r:DISCOVERED_BY]->(a:Astronomer) "
            "WHERE m.discovery_year >= 1610 AND m.discovery_year <= 1700 "
            "RETURN m.name AS moon, m.discovery_year AS year, a.name AS discoverer, r.source AS source "
            "ORDER BY m.discovery_year"
        ),
    },
    {
        "id": "Q3",
        "name": "Planet Type Equality Filter + Moon Count",
        "description": "Filter planets by planet_type = 'Gas Giant' and count orbiting moons.",
        "cypher": (
            "MATCH (p:Planet {planet_type: 'Gas Giant'}) "
            "OPTIONAL MATCH (m:Moon)-[:ORBITS]->(p) "
            "RETURN p.name AS planet, p.known_moons_total AS total_moons, count(m) AS modeled_moons"
        ),
    },
    {
        "id": "Q4",
        "name": "SpaceMission Lookup + Chained Inferred Region",
        "description": "Lookup Apollo 11 by name and retrieve its chained inferred EXPLORED_REGION.",
        "cypher": (
            "MATCH (ms:SpaceMission {name: 'Apollo 11'})-[r:EXPLORED_REGION]->(reg:Region) "
            "RETURN ms.name AS mission, reg.name AS region, r.inferred AS inferred, r.chained_from_inferred AS chained"
        ),
    },
    {
        "id": "Q5",
        "name": "5-Hop Path-Finding Between Indexed Endpoints",
        "description": "Shortest path between Apollo 11 (SpaceMission) and Charon (Moon) spanning 5 hops.",
        "cypher": (
            "MATCH p = shortestPath((ms:SpaceMission {name: 'Apollo 11'})-[:ORBITS|EXPLORED*..8]-(m:Moon {name: 'Charon'})) "
            "RETURN [n IN nodes(p) | n.name] AS path_nodes, length(p) AS hops"
        ),
    },
    {
        "id": "Q6",
        "name": "Wikidata Astronomer Lookup -> Discovered Moons",
        "description": "Lookup Galileo Galilei by name on Wikidata-sourced :Astronomer nodes.",
        "cypher": (
            "MATCH (m:Moon)-[r:DISCOVERED_BY]->(a:Astronomer {name: 'Galileo Galilei'}) "
            "RETURN a.name AS astronomer, collect(m.name) AS moons, r.source AS source"
        ),
    },
]


def collect_plan_metrics(plan) -> tuple[int, list[str]]:
    """Recursively sum dbHits and collect operator names from a Neo4j plan/profile tree."""
    if plan is None:
        return 0, []
    db_hits = int(plan.get("dbHits", plan.get("db_hits", 0)) or 0)
    op = str(plan.get("operatorType", plan.get("operator_type", ""))).split("@")[0]
    ops = [op] if op else []
    for child in plan.get("children", []) or []:
        c_hits, c_ops = collect_plan_metrics(child)
        db_hits += c_hits
        ops.extend(c_ops)
    return db_hits, ops


def pick_primary_access_op(ops: list[str]) -> str:
    priority = [
        "NodeIndexSeek",
        "NodeIndexSeekByRange",
        "NodeUniqueIndexSeek",
        "NodeByLabelScan",
        "AllNodesScan",
    ]
    found = [p for p in priority if any(p in op for op in ops)]
    return " + ".join(found) if found else (", ".join(ops[:3]) or "N/A")


def run_benchmark_phase(session, phase_name: str, repeats: int = 30) -> list[dict]:
    results = []
    for q in BENCHMARK_QUERIES:
        # 1. EXPLAIN plan
        explain_res = session.run("EXPLAIN " + q["cypher"])
        explain_summary = explain_res.consume()
        _, explain_ops = collect_plan_metrics(explain_summary.plan)

        # 2. Warmup + PROFILE (to get exact DB hits & row count)
        session.run(q["cypher"]).consume()
        prof_res = session.run("PROFILE " + q["cypher"])
        rows = prof_res.data()
        prof_summary = prof_res.consume()
        db_hits, prof_ops = collect_plan_metrics(prof_summary.profile)

        # 3. Latency measurement (client-observed round-trip + server execution, median over N runs)
        timings_ms = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            session.run(q["cypher"]).consume()
            timings_ms.append((time.perf_counter() - t0) * 1000.0)

        results.append(
            {
                "id": q["id"],
                "name": q["name"],
                "description": q["description"],
                "cypher": q["cypher"],
                "phase": phase_name,
                "rows_returned": len(rows),
                "explain_access_operator": pick_primary_access_op(explain_ops),
                "profile_db_hits": db_hits,
                "median_ms": round(statistics.median(timings_ms), 3),
                "mean_ms": round(statistics.mean(timings_ms), 3),
            }
        )
    return results


def main() -> dict:
    load_dotenv(ROOT_DIR / ".env")
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "")
    database = os.getenv("NEO4J_DATABASE", "solarsystem")

    idx_stmts = [
        "\n".join(ln for ln in s.splitlines() if not ln.strip().startswith("//")).strip()
        for s in INDEX_CYPHER.read_text(encoding="utf-8").split(";")
    ]
    idx_stmts = [s for s in idx_stmts if s]

    driver = GraphDatabase.driver(uri, auth=(user, password))
    try:
        driver.verify_connectivity()
        with driver.session(database=database) as session:
            # Phase A: Drop only our non-constraint user range indexes (Baseline)
            for rec in session.run("SHOW INDEXES YIELD name, type, owningConstraint WHERE type = 'RANGE' AND owningConstraint IS NULL RETURN name"):
                session.run(f"DROP INDEX `{rec['name']}` IF EXISTS").consume()
            time.sleep(0.5)
            before = run_benchmark_phase(session, "before_indexing")

            # Phase B: Create all Range Indexes and wait until ONLINE
            for stmt in idx_stmts:
                session.run(stmt).consume()
            session.run("CALL db.awaitIndexes(30)").consume()
            active_indexes = session.run(
                "SHOW INDEXES YIELD name, type, entityType, labelsOrTypes, properties, state, owningConstraint "
                "WHERE type = 'RANGE' AND owningConstraint IS NULL "
                "RETURN name, labelsOrTypes, properties, state ORDER BY name"
            ).data()
            after = run_benchmark_phase(session, "after_indexing")
    finally:
        driver.close()

    comparisons = []
    tot_hits_before = 0
    tot_hits_after = 0
    for b, a in zip(before, after):
        tot_hits_before += b["profile_db_hits"]
        tot_hits_after += a["profile_db_hits"]
        hit_delta = b["profile_db_hits"] - a["profile_db_hits"]
        hit_pct = round((hit_delta / b["profile_db_hits"]) * 100.0, 1) if b["profile_db_hits"] else 0.0
        comparisons.append(
            {
                "id": b["id"],
                "name": b["name"],
                "cypher": b["cypher"],
                "rows": a["rows_returned"],
                "before_operator": b["explain_access_operator"],
                "after_operator": a["explain_access_operator"],
                "before_db_hits": b["profile_db_hits"],
                "after_db_hits": a["profile_db_hits"],
                "db_hits_reduction_pct": hit_pct,
                "before_median_ms": b["median_ms"],
                "after_median_ms": a["median_ms"],
            }
        )

    overall_pct = round(((tot_hits_before - tot_hits_after) / tot_hits_before) * 100.0, 1) if tot_hits_before else 0.0
    payload = {
        "indexes_created": active_indexes,
        "total_db_hits_before": tot_hits_before,
        "total_db_hits_after": tot_hits_after,
        "overall_db_hits_reduction_pct": overall_pct,
        "comparisons": comparisons,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown_report(payload)
    print(
        f"Indexing Benchmark Complete: {len(active_indexes)} Range Indexes | "
        f"Total DB Hits: {tot_hits_before} -> {tot_hits_after} (-{overall_pct}%)"
    )
    return payload


def write_markdown_report(payload: dict) -> None:
    lines = [
        "# Neo4j Range Indexing Performance Report (EXPLAIN & PROFILE)",
        "",
        f"**Active Range Indexes Created:** **{len(payload['indexes_created'])}**  ",
        f"**Total PROFILE DB Hits (6 Benchmark Queries):** **{payload['total_db_hits_before']} → {payload['total_db_hits_after']}** "
        f"(**-{payload['overall_db_hits_reduction_pct']}%** reduction)",
        "",
        "## 1. Before vs. After Indexing Comparison",
        "",
        "| Query | Description | Rows | Plan Before (`EXPLAIN`) | Plan After (`EXPLAIN`) | DB Hits Before | DB Hits After | Reduction | Median ms (Before → After) |",
        "|---|---|---:|---|---|---:|---:|---:|---|",
    ]
    for c in payload["comparisons"]:
        lines.append(
            f"| **{c['id']}** | {c['name']} | {c['rows']} | `{c['before_operator']}` | `{c['after_operator']}` | "
            f"{c['before_db_hits']} | {c['after_db_hits']} | **-{c['db_hits_reduction_pct']}%** | "
            f"{c['before_median_ms']} → {c['after_median_ms']} ms |"
        )

    lines.extend([
        "",
        "## 2. Benchmark Cypher Queries (Q1–Q6)",
        "",
    ])
    for c in payload["comparisons"]:
        lines.extend([
            f"### {c['id']} — {c['name']}",
            "```cypher",
            c["cypher"],
            "```",
            "",
        ])

    lines.extend([
        "## 3. Active Range Indexes",
        "",
        "| Index Name | Label | Property | State |",
        "|---|---|---|---|",
    ])
    for idx in payload["indexes_created"]:
        lines.append(
            f"| `{idx['name']}` | `{', '.join(idx['labelsOrTypes'])}` | `{', '.join(idx['properties'])}` | `{idx['state']}` |"
        )

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote indexing performance report: {OUT_MD}")


if __name__ == "__main__":
    main()

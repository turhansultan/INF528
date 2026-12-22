"""Measure five queries before and after the seven project indexes.
The scale check adds two groups of 50,000 unconnected nodes for this run only.
Run on a disposable copy of this project with no other workloads.
"""
import re
from uuid import uuid4
import json
import statistics
import time

from .db import DATABASE, ROOT, connect, statements

QUERIES = {
    "Q_name_lookup": "MATCH (p:Person {name: 'Severus Snape'}) RETURN p.name AS name, p.wikidata_id AS qid",
    "Q_two_hop": ("MATCH (c:Person {name: 'Cedric Diggory'})-[:MEMBER_OF]->(h:House)<-[:HEAD_OF_HOUSE]-(t:Person) "
                  "RETURN t.name AS head"),
    "Q_shortest_path": ("MATCH (a:Person {name: 'Teddy Lupin'}), (b:Person {name: 'Draco Malfoy'}) "
                        "MATCH p = shortestPath((a)-[:CHILD_OF*..8]-(b)) RETURN length(p) AS hops"),
    "Q_org_members": ("MATCH (p:Person)-[:BELONGS_TO]->(o:Organization {name: \"Dumbledore's Army\"}) "
                      "RETURN count(p) AS members"),
    "Q_year_range": "MATCH (s:Student) WHERE s.entry_year < 1990 RETURN s.name AS name ORDER BY name",
}


def db_hits(plan):
    return plan.get("dbHits", 0) + sum(db_hits(c) for c in plan.get("children", []))


def operators(plan, depth=0):
    out = [("  " * depth) + plan["operatorType"].split("@")[0]]
    for c in plan.get("children", []):
        out += operators(c, depth + 1)
    return out


def leaf_ops(plan):
    if not plan.get("children"):
        return [plan["operatorType"].split("@")[0]]
    return [op for c in plan["children"] for op in leaf_ops(c)]


def measure(driver, runs=300):
    res = {}
    with driver.session(database=DATABASE) as s:
        for name, q in QUERIES.items():
            explain = s.run("EXPLAIN " + q).consume().plan
            result = s.run("PROFILE " + q)
            list(result)                              # materialise rows before reading profiler stats
            prof = result.consume().profile
            for _ in range(30):                       # warm-up (plan cache, page cache)
                s.run(q).consume()
            times = []
            for _ in range(runs):
                t = time.perf_counter()
                s.run(q).consume()
                times.append((time.perf_counter() - t) * 1000)
            res[name] = {"query": q, "db_hits": db_hits(prof), "rows": prof.get("rows"),
                         "estimated_rows": round(explain["args"].get("EstimatedRows", 0), 1),
                         "start_operators": sorted(set(leaf_ops(explain))),
                         "plan": operators(explain),
                         "median_ms": round(statistics.median(times), 3),
                         "p95_ms": round(sorted(times)[int(0.95 * len(times))], 3)}
    return res



def project_indexes():
    indexes = {}
    for ddl in statements("indexes"):
        match = re.fullmatch(r"CREATE RANGE INDEX (\w+) IF NOT EXISTS FOR \(n:(\w+)\) ON \(n\.(\w+)\)", ddl)
        if not match:
            raise ValueError("Unrecognised project index")
        name, label, key = match.groups()
        indexes[name] = (label, key, ddl)
    return indexes


def snapshot(s):
    return s.run("SHOW INDEXES YIELD name, type, entityType, labelsOrTypes, properties, owningConstraint, state "
                 "RETURN * ORDER BY name").data()


def preflight(s):
    project = project_indexes()
    initial = set()
    for r in snapshot(s):
        name = r["name"]
        if name not in project:
            if r["type"] == "RANGE" and any(r["labelsOrTypes"] == [label] and r["properties"] == [key]
                                            for label, key, _ in project.values()):
                raise ValueError("An unrelated index would invalidate this comparison.")
            continue
        label, key, _ = project[name]
        if (r["type"] != "RANGE" or r["entityType"] != "NODE" or r["owningConstraint"] or
                r["labelsOrTypes"] != [label] or r["properties"] != [key] or r["state"] != "ONLINE"):
            raise ValueError(f"Conflicting index {name}. Use an isolated database.")
        initial.add(name)
    guard = s.run("MATCH (n) RETURN count(n), count(CASE WHEN n:Class AND n.name='Entity' THEN 1 END), "
                  "count(CASE WHEN n:Person AND n.id='harry' THEN 1 END), count(CASE WHEN n:Synthetic THEN 1 END)").single()
    if list(guard.values()) != [193, 1, 1, 0] or s.run("MATCH ()-[r]->() RETURN count(r)").single()[0] != 563:
        raise ValueError("Expected a clean project snapshot (193 nodes and 563 relationships).")
    return initial


def configure(s, enabled):
    for name, (_, _, ddl) in project_indexes().items():
        s.run(ddl if name in enabled else f"DROP INDEX {name} IF EXISTS").consume()
    s.run("CALL db.awaitIndexes(300)").consume()


def experiment():
    run = uuid4().hex
    out = {"warmup": 30, "runs": {"graph": 300, "scaled": 100}, "synthetic_nodes": 100000}
    with connect() as driver, driver.session(database=DATABASE) as s:
        initial = preflight(s)
        original = snapshot(s)
        try:
            for stage, runs in out["runs"].items():
                configure(s, set())
                if stage == "scaled":
                    s.run("UNWIND range(1, 50000) AS i CREATE (:Person:Synthetic "
                          "{experiment:$run, id:'syn'+i, name:'Synthetic Person '+i})", run=run).consume()
                    s.run("UNWIND range(1, 50000) AS i CREATE (:Person:Student:Synthetic "
                          "{experiment:$run, id:'syns'+i, name:'Synthetic Student '+i, entry_year:1900+i%120})",
                          run=run).consume()
                out[stage + "_before"] = measure(driver, runs)
                configure(s, set(project_indexes()))
                out[stage + "_after"] = measure(driver, runs)
        finally:
            try:
                s.run("MATCH (n:Synthetic {experiment:$run}) "
                      "CALL { WITH n DELETE n } IN TRANSACTIONS OF 10000 ROWS", run=run).consume()
            finally:
                configure(s, initial)
        if preflight(s) != initial or snapshot(s) != original:
            raise RuntimeError("Index restoration failed")
        out["node_count_restored"] = s.run("MATCH (n) RETURN count(n)").single()[0]
        out["indexes"] = [r for r in snapshot(s) if r["name"] in initial]
    (ROOT / "results" / "indexing.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (ROOT / "results" / "indexing.md").write_text("# Neo4j indexing experiment\n\n" + summary(out) + "\n", encoding="utf-8")
    return out


def summary(out):
    lines = ["| Query | Stage | Start operator | DB hits | Median ms |", "|---|---|---|---|---|"]
    for scale in ("graph", "scaled"):
        for q in QUERIES:
            for stage in ("before", "after"):
                m = out[f"{scale}_{stage}"][q]
                lines.append(f"| {q} | {scale} {stage} | {', '.join(m['start_operators'])} | {m['db_hits']} | {m['median_ms']} |")
    return "\n".join(lines)


if __name__ == "__main__":
    result = experiment()
    print(summary(result))

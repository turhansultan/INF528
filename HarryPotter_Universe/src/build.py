"""Build the knowledge graph in an empty database and record what each stage adds.

Stages: LPG -> ontology -> INSTANCE_OF typing -> validation -> R1, R2, R3 -> validation.
Run: python -m src.build   (writes results/build_audit.json)
"""
import json

from rdflib import Graph

from .db import DATABASE, ROOT, connect, statements
from .ontology import CLASSES, PROPERTIES, turtle_graph, ontology_cypher
from .make_cypher import lpg_cypher

PROBES = {
    # Before/after questions that need inferred links (shown in the report).
    "draco_tonks_cousins": """
        MATCH (a:Person {name: 'Draco Malfoy'})-[r:COUSIN_OF]-(b:Person {name: 'Nymphadora Tonks'})
        RETURN r.rule AS rule, r.via AS via, r.inferred AS inferred""",
    "bill_ginny_siblings": """
        MATCH (a:Person {name: 'Bill Weasley'})-[r:SIBLING_OF]-(b:Person {name: 'Ginny Weasley'})
        RETURN r.rule AS rule, r.via AS via, r.inferred AS inferred""",
    "teddy_ancestors": """
        MATCH (:Person {name: 'Teddy Lupin'})-[r:DESCENDANT_OF]->(a:Person)
        RETURN a.name AS ancestor, r.generations AS generations, r.inferred AS inferred
        ORDER BY generations, ancestor""",
}


def run_file(tx, name):
    counters = []
    for stmt in statements(name):
        counters.append(tx.run(stmt).consume().counters)
    return counters


def validate(tx):
    return tx.run(statements("validate")[0]).data()


def probe_all(tx):
    return {k: tx.run(v).data() for k, v in PROBES.items()}


def build(driver, database=DATABASE):
    if set(Graph().parse(ROOT / "data" / "ontology.ttl", format="turtle")) != set(turtle_graph()):
        raise ValueError("data/ontology.ttl differs from src/ontology.py; run python -m src.ontology")
    for name, generate in (("ontology", ontology_cypher), ("lpg", lpg_cypher)):
        if (ROOT / "cypher" / f"{name}.cypher").read_text(encoding="utf-8") != generate():
            raise ValueError(f"Stale {name}.cypher. See the regeneration instructions in README.md.")
    stats = {}
    with driver.session(database=database) as s, s.begin_transaction() as tx:
        if tx.run("MATCH (n) RETURN 1 LIMIT 1").peek() is not None:
            raise ValueError("Build refused: use a dedicated empty database.")
        c = run_file(tx, "lpg")[0]
        stats["lpg_nodes"], stats["explicit_relationships"] = c.nodes_created, c.relationships_created
        stats["before_inference"] = probe_all(tx)
        c = run_file(tx, "ontology")[0]
        stats["class_nodes"] = len(CLASSES)
        stats["property_nodes"] = len(PROPERTIES)
        stats["ontology_relationships"] = c.relationships_created
        stats["instance_of"] = run_file(tx, "instances")[0].relationships_created
        bad = tx.run("""
            MATCH (n) WHERE NOT n:Class AND NOT n:Property
            WITH n, COUNT { (n)-[:INSTANCE_OF]->(:Class) } AS k WHERE k <> 1
            RETURN n.name AS name, k""").data()
        if bad:
            raise ValueError(f"Each data node needs exactly one class: {bad}")
        stats["violations_before"] = validate(tx)
        per_rule = [c.relationships_created for c in run_file(tx, "infer")]
        stats["inferred"] = dict(zip(["R1_SIBLING_OF", "R2_COUSIN_OF", "R3_DESCENDANT_OF"], per_rule))
        stats["inferred_total"] = sum(per_rule)
        stats["second_run_created"] = sum(c.relationships_created for c in run_file(tx, "infer"))
        stats["violations_after"] = validate(tx)
        stats["after_inference"] = probe_all(tx)
        stats["r2_using_r1_siblings"] = tx.run(
            "MATCH ()-[r:COUSIN_OF]->() WHERE r.uses_inferred_sibling RETURN count(r)").single()[0]
        if stats["violations_before"] or stats["violations_after"] or stats["second_run_created"]:
            raise ValueError(f"Validation failed: {stats}")
        if stats["inferred_total"] < 15:
            raise ValueError("Fewer than 15 inferred relationships.")
        tx.commit()

    # Negative control: a reversed membership must fail both checks; rolled back.
    with driver.session(database=database) as s, s.begin_transaction() as tx:
        tx.run("MATCH (s:Person {id:'cho'})-[:MEMBER_OF]->(h:House) CREATE (h)-[:MEMBER_OF]->(s)").consume()
        probe = validate(tx)
        tx.rollback()
    if len(probe) != 1 or probe[0]["domainOK"] or probe[0]["rangeOK"]:
        raise ValueError(f"Validator missed the reversed membership: {probe}")
    stats["rolled_back_probe"] = probe
    stats.update(counts(driver, database))
    return stats


def counts(driver, database=DATABASE):
    with driver.session(database=database) as s:
        return {
            "total_nodes": s.run("MATCH (n) RETURN count(n)").single()[0],
            "total_relationships": s.run("MATCH ()-[r]->() RETURN count(r)").single()[0],
            "data_nodes": s.run("MATCH (n) WHERE NOT n:Class AND NOT n:Property RETURN count(n)").single()[0],
            "relationship_types": s.run("""
                MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS n,
                  sum(CASE WHEN r.inferred THEN 1 ELSE 0 END) AS inferred,
                  sum(CASE WHEN r.source = 'wikidata' THEN 1 ELSE 0 END) AS wikidata
                ORDER BY n DESC, type""").data(),
        }


if __name__ == "__main__":
    with connect() as driver:
        result = build(driver)
    out = ROOT / "results" / "build_audit.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "relationship_types"}, indent=1, ensure_ascii=False))

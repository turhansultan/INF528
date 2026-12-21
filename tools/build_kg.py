"""
Builds the whole knowledge graph in Neo4j, in the right order:

  1. (optional) wipe the database
  2. cypher/01_lpg_create.cypher        LPG (CREATE statements)
  3. ontology/load_ontology_rdflib_neo4j  RDFS ontology via rdflib-neo4j
  4. cypher/02_instance_of.cypher       INSTANCE_OF links
  5. cypher/03_domain_range_check.cypher  check BEFORE inference
  6. cypher/04_inference_rules.cypher   rules R0–R9
  7. cypher/03_domain_range_check.cypher  check AFTER inference

Usage (env vars NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD):
    python tools/build_kg.py --wipe
or from the notebook:  import build_kg; build_kg.build_all(driver, wipe=True)
"""
import os, re, sys, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def split_statements(text: str):
    """Split a .cypher file into statements on ';' at the end of a line.
    Full-line // comments are dropped (inline comments are valid Cypher)."""
    lines = [l for l in text.splitlines() if not l.strip().startswith("//")]
    body = "\n".join(lines)
    parts = re.split(r";[ \t]*(?:\n|$)", body)
    return [p.strip() for p in parts if p.strip()]


def run_file(driver, path, database=None, verbose=True):
    results = []
    with driver.session(database=database) as s:
        for i, stmt in enumerate(split_statements(open(path, encoding="utf-8").read()), 1):
            rows = s.run(stmt).data()
            results.append(rows)
            if verbose and rows:
                print(f"  [{os.path.basename(path)} #{i}]", rows if len(rows) <= 12 else rows[:12] + ["..."])
    return results


def load_ontology(uri, user, pwd, database="neo4j"):
    sys.path.insert(0, os.path.join(ROOT, "ontology"))
    import build_ontology
    from rdflib import Graph
    from rdflib_neo4j import Neo4jStoreConfig, Neo4jStore, HANDLE_VOCAB_URI_STRATEGY
    from neo4j import GraphDatabase

    ttl = os.path.join(ROOT, "ontology", "got_ontology.ttl")
    build_ontology.build_graph().serialize(ttl, format="turtle")   # always rebuild from code

    drv = GraphDatabase.driver(uri, auth=(user, pwd))
    with drv.session(database=database) as s:
        s.run("CREATE CONSTRAINT n10s_unique_uri IF NOT EXISTS FOR (r:Resource) REQUIRE r.uri IS UNIQUE")
    config = Neo4jStoreConfig(
        auth_data={"uri": uri, "database": database, "user": user, "pwd": pwd},
        custom_prefixes={"got": "http://inf528.example.org/got#"},
        handle_vocab_uri_strategy=HANDLE_VOCAB_URI_STRATEGY.IGNORE,
        batching=True,
    )
    g = Graph(store=Neo4jStore(config=config))
    g.parse(ttl, format="turtle")
    g.close(True)
    with drv.session(database=database) as s:
        s.run("MATCH (r:Resource) WHERE r.uri CONTAINS '#' SET r.name = last(split(r.uri, '#'))")
        classes = [r["c"] for r in s.run("MATCH (c:Class) RETURN c.name AS c ORDER BY c")]
        nprop = s.run("MATCH (p:Property) RETURN count(p) AS n").single()["n"]
    drv.close()
    print(f"  ontology loaded: {len(classes)} classes {classes}, {nprop} properties")


def counts(driver, database=None):
    with driver.session(database=database) as s:
        return s.run("""
            MATCH (n) WHERE NOT n:Resource WITH count(n) AS nodes
            MATCH (a)-[r]->(b) WHERE NOT a:Resource AND NOT b:Resource
            RETURN nodes,
                   count(r) AS relationships,
                   sum(CASE WHEN r.inferred = true THEN 1 ELSE 0 END) AS inferred,
                   sum(CASE WHEN r.source = 'wikidata' THEN 1 ELSE 0 END) AS wikidata""").single().data()


def build_all(driver, uri, user, pwd, database="neo4j", wipe=False):
    c = lambda f: os.path.join(ROOT, "cypher", f)
    if wipe:
        with driver.session(database=database) as s:
            s.run("MATCH (n) DETACH DELETE n")
        print("database wiped")
    print("1) LPG");               run_file(driver, c("01_lpg_create.cypher"), database)
    print("   counts:", counts(driver, database))
    print("2) ontology");          load_ontology(uri, user, pwd, database)
    print("3) INSTANCE_OF");       run_file(driver, c("02_instance_of.cypher"), database)
    print("4) domain/range check BEFORE inference (expect no violation rows)")
    run_file(driver, c("03_domain_range_check.cypher"), database)
    print("5) inference rules");   run_file(driver, c("04_inference_rules.cypher"), database)
    print("6) domain/range check AFTER inference (expect no violation rows)")
    run_file(driver, c("03_domain_range_check.cypher"), database)
    print("   counts:", counts(driver, database))


if __name__ == "__main__":
    from neo4j import GraphDatabase
    ap = argparse.ArgumentParser()
    ap.add_argument("--wipe", action="store_true")
    a = ap.parse_args()
    uri, user, pwd = os.environ["NEO4J_URI"], os.environ.get("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]
    db = os.environ.get("NEO4J_DATABASE", "neo4j")
    drv = GraphDatabase.driver(uri, auth=(user, pwd))
    build_all(drv, uri, user, pwd, db, wipe=a.wipe)
    drv.close()

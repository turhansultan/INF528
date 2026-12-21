"""
Loads got_ontology.ttl into Neo4j with rdflib-neo4j (works on Neo4j Aura).

Usage:
    pip install rdflib rdflib-neo4j
    export NEO4J_URI="neo4j+s://xxxx.databases.neo4j.io"
    export NEO4J_USER="neo4j"
    export NEO4J_PASSWORD="..."
    python load_ontology_rdflib_neo4j.py

What ends up in Neo4j (handle_vocab_uri_strategy = IGNORE):
    (:Resource:Class    {uri:'...#King', label:'King', comment:'...'})
    (:Resource:Property {uri:'...#FOUGHT_IN', ...})
    (:Class)-[:subClassOf]->(:Class)
    (:Property)-[:domain]->(:Class)   (:Property)-[:range]->(:Class)
After loading, this script adds a `name` property (local name of the URI)
so the ontology nodes can be matched to graph labels / relationship types.
"""
import os
from rdflib import Graph
from rdflib_neo4j import Neo4jStoreConfig, Neo4jStore, HANDLE_VOCAB_URI_STRATEGY
from neo4j import GraphDatabase

URI = os.environ["NEO4J_URI"]
USER = os.environ.get("NEO4J_USER", "neo4j")
PWD = os.environ["NEO4J_PASSWORD"]
DB = os.environ.get("NEO4J_DATABASE", "neo4j")
TTL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "got_ontology.ttl")

# 1) rdflib-neo4j needs a uniqueness constraint on Resource.uri
driver = GraphDatabase.driver(URI, auth=(USER, PWD))
with driver.session(database=DB) as s:
    s.run("CREATE CONSTRAINT n10s_unique_uri IF NOT EXISTS "
          "FOR (r:Resource) REQUIRE r.uri IS UNIQUE")

# 2) Stream the Turtle file into Neo4j
config = Neo4jStoreConfig(
    auth_data={"uri": URI, "database": DB, "user": USER, "pwd": PWD},
    custom_prefixes={"got": "http://inf528.example.org/got#"},
    handle_vocab_uri_strategy=HANDLE_VOCAB_URI_STRATEGY.IGNORE,
    batching=True,
)
rdf_graph = Graph(store=Neo4jStore(config=config))
rdf_graph.parse(TTL, format="turtle")
rdf_graph.close(True)          # flushes the batch to Neo4j

# 3) Give every ontology node a `name` = local part of its URI
with driver.session(database=DB) as s:
    s.run("MATCH (r:Resource) WHERE r.uri CONTAINS '#' "
          "SET r.name = last(split(r.uri, '#'))")
    rows = s.run("MATCH (c:Class) RETURN c.name AS cls ORDER BY cls").data()
    print("Classes loaded:", [r["cls"] for r in rows])
    n = s.run("MATCH (p:Property) RETURN count(p) AS n").single()["n"]
    print("Properties loaded:", n)
driver.close()

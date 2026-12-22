"""Checks a built knowledge graph (python -m src.build, then python -m src.wikidata integrate).

    python -m unittest discover -s tests -v
Uses NEO4J_URI / NEO4J_USER / NEO4J_PASSWORD (default bolt://localhost:7687, no auth).
"""
import csv
import json
import unittest

from src.chatbot import Chatbot, QueryError, provenance
from src.db import ROOT, connect, DATABASE


def tsv(name):
    with (ROOT / "data" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class GraphTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = connect()
        cls.bot = Chatbot(cls.driver, llm=object())  # retrieval only

    @classmethod
    def tearDownClass(cls):
        cls.driver.close()

    def query(self, text, **params):
        return self.driver.execute_query(text, database_=DATABASE, **params)

    def one(self, query, **params):
        return self.query(query, **params).records[0][0]

    def test_scale_requirements(self):
        data_nodes = self.one("MATCH (n) WHERE NOT n:Class AND NOT n:Property AND NOT n:Actor RETURN count(n)")
        explicit = self.one("MATCH ()-[r]->() WHERE r.inferred = false AND r.source STARTS WITH 'P' RETURN count(r)")
        self.assertEqual(data_nodes, len(tsv("entities.tsv")))
        self.assertEqual(explicit, len(tsv("relationships.tsv")))
        self.assertGreaterEqual(data_nodes, 60)
        self.assertGreaterEqual(explicit, 100)

    def test_ontology(self):
        self.assertGreaterEqual(self.one("MATCH (c:Class) RETURN count(c)"), 5)
        self.assertGreaterEqual(self.one("MATCH p=(:Class)-[:SUBCLASS_OF*]->(:Class {name:'Entity'}) RETURN max(length(p))"), 2)
        bad = self.query("""
            MATCH (n) WHERE NOT n:Class AND NOT n:Property
            WITH n, COUNT { (n)-[:INSTANCE_OF]->(:Class) } AS k WHERE k <> 1 RETURN n.name""").records
        self.assertEqual(bad, [])
        text = (ROOT / "cypher" / "validate.cypher").read_text()
        rows = self.query("\n".join(l for l in text.splitlines() if not l.startswith("//"))).records
        self.assertEqual(rows, [], "domain/range violations")

    def test_inference(self):
        counts = {r["rule"]: r["n"] for r in self.query(
            "MATCH ()-[r]->() WHERE r.inferred RETURN r.rule AS rule, count(r) AS n").records}
        self.assertEqual(set(counts), {"R1", "R2", "R3"})
        self.assertGreaterEqual(sum(counts.values()), 15)
        # R2 is chained on R1: every cousin pair relies on an R1 sibling link between the parents.
        self.assertEqual(self.one("MATCH ()-[r:COUSIN_OF]->() WHERE NOT r.uses_inferred_sibling RETURN count(r)"), 0)
        self.assertEqual(self.one("MATCH ()-[r]->() WHERE r.inferred AND r.source IS NOT NULL RETURN count(r)"), 0)

    def test_wikidata(self):
        links = tsv("../wikidata/links.tsv")
        self.assertEqual(self.one("MATCH (n) WHERE n.wikidata_id IS NOT NULL AND NOT n:Actor RETURN count(n)"),
                         sum(1 for r in links if r["qid"]))
        self.assertGreaterEqual(self.one("""
            MATCH (n) WHERE n.wikidata_id IS NOT NULL AND NOT n:Actor
            RETURN min(size([k IN keys(n) WHERE k STARTS WITH 'wd_']))"""), 2)
        self.assertEqual(self.one("MATCH ()-[r]->() WHERE r.source = 'wikidata' AND r.inferred <> false RETURN count(r)"), 0)
        self.assertEqual(self.one("MATCH (:Person {name:'Cygnus Black'})-[:CHILD_OF]->(p) RETURN p.name"), "Pollux Black")
        self.assertEqual(self.one("MATCH (n:Person {name:'Cygnus Black'}) RETURN n.wikidata_id"), "Q15272723")

    def test_gold_queries(self):
        for t in json.loads((ROOT / "data" / "testset.json").read_text()):
            with self.subTest(test=t["id"]):
                from src.verify import check
                check(self.bot, t)

    def test_read_only_guard(self):
        for q in ("MATCH (n) DETACH DELETE n", "CREATE (n:X) RETURN n", "MATCH (n) SET n.x = 1 RETURN n",
                  "MATCH (n) RETURN n; MATCH (m) RETURN m", "CALL db.labels()"):
            with self.assertRaises(QueryError):
                self.bot.run_query(q)
        with self.assertRaises(QueryError):          # evidence column is mandatory
            self.bot.run_query("MATCH (n:House) RETURN n.name AS house")


if __name__ == "__main__":
    unittest.main()

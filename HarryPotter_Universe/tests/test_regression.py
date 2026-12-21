"""No live requests. Exercise prior failure cases and a mocked Responses endpoint."""
import json
import secrets
import unittest
from unittest.mock import Mock, patch
import os

import httpx
from openai import OpenAI

from src.chatbot import Chatbot, GPT, QueryError, format_path, prepare, provenance, rel_items
from src.db import DATABASE, ROOT, connect, statements
from src import wikidata

OLD = {x["id"]: x for x in json.loads((ROOT / "results/baseline/eval_testset_pruned_v2.json").read_text())}
ITEMS = {x["id"]: x for x in json.loads((ROOT / "data/testset.json").read_text())}


class Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = connect()
        cls.bot = Chatbot(cls.driver, llm=object())

    @classmethod
    def tearDownClass(cls):
        cls.driver.close()

    def rows(self, q):
        return self.bot.run_query(q)

    def test_c1_both_sources_both_union_branches(self):
        rows = self.rows(OLD["C1"]["cypher"])
        self.assertEqual({r["house"]: r["members"] for r in rows}, {"Gryffindor": 11, "Hufflepuff": 5})
        self.assertEqual(len(rel_items(rows)), 32)
        self.assertEqual(provenance(rows, OLD["C1"]["cypher"])[0], "Explicit + Wikidata")
        ext = [r["from"] for r in rel_items(rows) if r["source"] == "wikidata"]
        self.assertEqual(ext, ["Nymphadora Tonks"])
        self.assertEqual(self.rows('''MATCH (p:Person)-[m:MEMBER_OF]->(:House {name:"Hufflepuff"}),
                   (p)-[b:BELONGS_TO]->(:Organization {name:"Dumbledore's Army"})
                   WHERE b.source <> 'wikidata' AND m.source <> 'wikidata'
                   RETURN count(DISTINCT p) AS n, collect(m) AS evidence''')[0]["n"], 4)

    def test_r3_no_node_in_edge_column(self):
        rows = self.rows(OLD["R3"]["cypher"])
        self.assertEqual([r["_rel"] for r in rel_items(rows)], ["MEMBER_OF", "HEAD_OF_HOUSE"])
        self.assertEqual(rows[0]["head"], "Pomona Sprout")

    def test_property_only(self):
        q = "MATCH (p:Person {id:'harry'}) RETURN p.wikidata_id AS qid, [] AS evidence"
        rows = self.rows(q)
        self.assertEqual((rows[0]["qid"], provenance(rows, q)[0]), ("Q3244512", "Wikidata"))
        rows = self.rows(OLD["C2"]["cypher"])
        self.assertEqual(rows[0]["evidence"], [])
        self.assertEqual(provenance(rows, OLD["C2"]["cypher"])[0], "Explicit")

    def test_path_directions(self):
        p1 = format_path(self.rows(OLD["P1"]["cypher"])[0])
        self.assertIn("Andromeda Tonks -[CHILD_OF]-> Cygnus Black <-[CHILD_OF]- Narcissa Malfoy", p1)
        p3 = format_path(self.rows(ITEMS["P3"]["gold_cypher"])[0])
        self.assertIn("Harry Potter <-[GODFATHER_OF]- Sirius Black -[FRIEND_OF]- James Potter", p3)
        with self.assertRaises(QueryError):
            prepare(OLD["P3"]["cypher"], OLD["P3"]["question"])
        with self.assertRaises(QueryError):
            prepare(OLD["P1"]["cypher"].replace("*1..8", "*"))

    def test_c3_bad_grouping(self):
        with self.assertRaises(QueryError):
            prepare(OLD["C3"]["cypher"], OLD["C3"]["question"])
        self.assertEqual([r["death_eaters"] for r in self.rows(ITEMS["C3"]["gold_cypher"])], [7, 1])

    def test_reading_changes(self):
        with self.driver.session(database=DATABASE) as s:
            self.assertEqual(s.run("MATCH (p:Student {id:'ginny'}) RETURN p.quidditch_position").single()[0], "Seeker")
            self.assertEqual(s.run("MATCH (p:Student {entry_year_source:'P9'}) RETURN count(p)").single()[0], 27)
            self.assertEqual(s.run("MATCH ({id:'lee'})-[r:MEMBER_OF]->() RETURN r.source").single()[0], "P10")
            self.assertEqual(s.run("MATCH ()-[r:LEADS]->({id:'da'}) RETURN count(r.period)").single()[0], 4)
        schema, _ = self.bot.schema.prune("Who is the parent of the Grey Lady?")
        self.assertIn("(:Person|Ghost)-[:CHILD_OF]->(:Person)", schema)

    def test_external_parent_and_qid_list(self):
        data = json.loads((ROOT / "wikidata/retrieved.json").read_text())
        with self.driver.session(database=DATABASE) as s:
            row = s.run("MATCH (c:Person {id:'cygnus'})-[:CHILD_OF]->(p:Person) "
                        "RETURN c.wikidata_id, p.wikidata_id").single()
            self.assertEqual({r["target"] for r in data["relations"] if
                              r["prop"] == "P22" and r["item"] == row[0]}, {row[1]})
            actors = set(tuple(row) for row in s.run("MATCH (a:Actor) RETURN a.id,a.name,a.wikidata_id"))
            tsv = (ROOT / "wikidata/actors.tsv").read_text().splitlines()[1:]
            self.assertEqual(actors, {tuple(line.split("\t")) for line in tsv})
            self.assertEqual(len(actors), 78)

    def test_rules_ignore_external_parent(self):
        with self.driver.session(database=DATABASE) as s, s.begin_transaction() as tx:
            tx.run("MATCH (p:Person {id:'andromeda'}) "
                   "CREATE (:Person {id:'external_test'})-[:CHILD_OF {source:'wikidata', inferred:false}]->(p)").consume()
            for stmt in statements("infer"):
                self.assertEqual(tx.run(stmt).consume().counters.relationships_created, 0)
            tx.rollback()

    def test_fail_without_credentials(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            with self.assertRaises(SystemExit):
                GPT()

    def test_turkish_schema_and_paths(self):
        from src.turkish import EXAMPLES
        for (q, _), item in zip(EXAMPLES, ITEMS.values(), strict=True):
            _, info = self.bot.schema.prune(q)
            self.assertFalse(info.get("fallback"), q)
            self.assertTrue(self.bot.run_query(item["gold_cypher"], q), q)

    def test_french_schema_and_paths(self):
        from src.french import EXAMPLES
        for (q, _), item in zip(EXAMPLES, ITEMS.values(), strict=True):
            _, info = self.bot.schema.prune(q)
            self.assertFalse(info.get("fallback"), q)
            rows = self.bot.run_query(item["gold_cypher"], q)
            self.assertTrue(rows, q)
            self.assertTrue({e["_rel"] for e in rel_items(rows)} <= set(info["rels"]), q)

    def test_cousin_path_preserves_explanation(self):
        from src.evaluate import auto_check, localized_items
        query = """MATCH (a:Person {name:"Draco Malfoy"}), (b:Person {name:"Nymphadora Tonks"})
MATCH p=shortestPath((a)-[:SIBLING_OF|COUSIN_OF*1..8]-(b))
RETURN [n IN nodes(p) | n.name] AS path, [r IN relationships(p) | type(r)] AS types, relationships(p) AS evidence"""
        for lang, word, hop in [("en", "cousins", "1 hop:"), ("fr", "cousins", "1 lien :"),
                                ("tr", "kuzen", "1 adım:")]:
            item = localized_items(lang)[3]
            model = Mock()
            model.name = "mock"
            model.chat.side_effect = [(query, {}, 0), ("unverified text", {}, 0)]
            record = Chatbot(self.driver, model).ask(item["question"], language=lang)
            self.assertIn(word, record["answer"])
            self.assertIn(hop, record["answer"])
            self.assertIn("Narcissa", record["answer"])
            self.assertIn("Andromeda", record["answer"])
            self.assertIn("COUSIN_OF, R2", record["answer"])
            self.assertNotIn("unverified", record["answer"])
            self.assertEqual(record["raw_answer"], "unverified text")
            self.assertTrue(auto_check(item, dict(record, lang=lang))[0])
            self.assertFalse(auto_check(item, dict(record, lang=lang, answer="COUSIN_OF"))[0])

    def test_languages_keep_same_reference_results(self):
        from src.evaluate import localized_items
        from src.verify import check
        for lang in ("tr", "en", "fr"):
            for item in localized_items(lang):
                self.assertEqual(check(self.bot, item)["source"], item["gold_provenance"])

    def test_cousin_explanation_requires_rule_evidence(self):
        from src.chatbot import explain_path
        edge = {"_rel":"COUSIN_OF","from":"A","to":"B","inferred":False,"rule":None}
        row = {"path":["A","B"],"evidence":[edge]}
        self.assertEqual(explain_path(row), "1 hop: A -[COUSIN_OF]- B")
        edge.update(inferred=True, rule="R2")
        self.assertIn("children of siblings", explain_path(row))
        self.assertNotIn("None", explain_path(row))

    def test_french_answer_and_original_evidence(self):
        from src.french import EXAMPLES
        model = Mock()
        model.name = "mock"
        model.chat.side_effect = [(ITEMS["E2"]["gold_cypher"], {}, 0),
                                  ("Severus Snape enseigne les potions.", {}, 0)]
        result = Chatbot(self.driver, model).ask(EXAMPLES[1][0], language="fr")
        self.assertIn("Severus Rogue = Severus Snape", model.chat.call_args_list[0].args[0][0]["content"])
        self.assertIn("French sentences", model.chat.call_args_list[1].args[0][0]["content"])
        self.assertIn("Severus Rogue", result["answer"])
        self.assertEqual(rel_items(result["rows"])[0]["from"], "Severus Snape")

    def test_mock_responses_sdk_and_real_graph(self):
        replies = iter([OLD["C3"]["cypher"], ITEMS["C3"]["gold_cypher"], "Placeholder wording."])
        calls = []

        def respond(request):
            self.assertEqual(request.url.path, "/v1/responses")
            payload = json.loads(request.content)
            self.assertIs(payload["store"], False)
            self.assertEqual(payload["service_tier"], "flex")
            calls.append(payload)
            return httpx.Response(200, json={
                "id": "resp_test", "object": "response", "created_at": 1, "status": "completed",
                "service_tier": "flex",
                "model": payload["model"], "output": [{"type": "message", "role": "assistant",
                "status": "completed", "id": "msg_test", "content": [
                    {"type": "output_text", "text": next(replies), "annotations": []}]}],
                "usage": {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17,
                          "input_tokens_details": {"cached_tokens": 1},
                          "output_tokens_details": {"reasoning_tokens": 0}}})

        with OpenAI(api_key=secrets.token_hex(12), base_url="https://example.invalid/v1",
                    http_client=httpx.Client(transport=httpx.MockTransport(respond))) as client:
            bot = Chatbot(self.driver, GPT(client))
            result = bot.ask(ITEMS["C3"]["question"])
        self.assertEqual([r["step"] for r in result["calls"]], ["cypher", "repair", "answer"])
        self.assertEqual(result["prompt_tokens_total"], 36)
        self.assertEqual(result["cached_tokens_total"], 3)
        if result["model"] == "gpt-6-luna":
            self.assertAlmostEqual(result["estimated_usd"], (33*.05+3*.005+15*.25)/1e6, places=10)
        self.assertEqual(result["label"], "Explicit + Wikidata")
        self.assertIn("Slytherin (7)", result["answer"])
        self.assertIn("Gryffindor (1)", result["answer"])
        self.assertIn("Lord Voldemort", result["answer"])
        self.assertIn("Narcissa Malfoy", result["answer"])
        self.assertIn("Wikidata", result["answer"])
        self.assertNotIn("gold_answer", str(calls))

    def test_live_cache_mode(self):
        cache = next(wikidata.RAW.glob("details_*.json"))
        query = json.loads(cache.read_text())["query"]
        with patch.dict(os.environ, {"WIKIDATA_LIVE": "1", "WIKIDATA_OFFLINE": "0"}), \
                patch("urllib.request.urlopen", side_effect=RuntimeError("refresh requested")):
            with self.assertRaisesRegex(RuntimeError, "refresh requested"):
                wikidata.sparql(query, "details")
        with patch.dict(os.environ, {"WIKIDATA_LIVE": "0", "WIKIDATA_OFFLINE": "1"}), \
                patch("urllib.request.urlopen", side_effect=AssertionError("offline mode")):
            self.assertTrue(wikidata.sparql(query, "details"))

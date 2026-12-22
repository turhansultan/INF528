"""Offline checks for the small read-only Cypher grammar."""

import unittest

from solar_chat import comparison_entities, compile_query, readable_facts


class PatternTests(unittest.TestCase):
    def test_scope_and_binding(self):
        query, params = compile_query(
            """MATCH p=(:SolarMoon {name:"Hi'iaka"})-[:ORBITS]->(:SolarDwarfPlanet) RETURN p"""
        )
        self.assertEqual(query.count(":SolarFinal:"), 2)
        self.assertNotIn("Hi'iaka", query)
        self.assertEqual(params, {"v0": "Hi'iaka"})

    def test_five_hops(self):
        query, _ = compile_query("MATCH p=(:SolarPlanet)-[:NEXT_PLANET*1..5]->(:SolarPlanet) RETURN p")
        self.assertIn("NEXT_PLANET*1..5", query)

    def test_comparison(self):
        _, params = compile_query("MATCH p=(n:SolarPlanet) WHERE n.name IN ['Venus', 'Mars'] RETURN p")
        self.assertEqual(params["names"], comparison_entities("Compare Venus and Mars by size."))

    def test_reject_invalid_queries(self):
        for value in [
            "",
            "MATCH p=(n:Planet) RETURN p",
            "MATCH p=(n) RETURN p",
            "MATCH p=(n:SolarMoon) SET n.flag=true RETURN p",
            "MATCH p=(:SolarMoon)-[:ORBITS*]->(:SolarStar) RETURN p",
            "MATCH p=(:SolarPlanet)-[:NEXT_PLANET*1..6]->(:SolarPlanet) RETURN p",
            "MATCH p=(:SolarPlanet) RETURN p; MATCH (x) RETURN x",
            "MATCH p=(:SolarStar)-[:UNKNOWN]->(:Class) RETURN p",
        ]:
            with self.subTest(query=value), self.assertRaises(ValueError):
                compile_query(value)

    def test_host_from_evidence(self):
        rows = [
            {"links": [{"from": "Charon", "to": "Sun", "type": "ORBITS_SUN_INDIRECTLY", "via": "Pluto"}]}
        ]
        self.assertEqual(readable_facts(rows), ["Charon orbits the Sun indirectly via Pluto."])


if __name__ == "__main__":
    unittest.main()

"""
INF 528 - Final Project: Extended GraphRAG (Text2Cypher) Chatbot Module
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Architecture:
  User Question -> LLM (Gemini 3.5 Flash-Lite, Text2Cypher) -> Read-Only Guard & Auto-Repair
  -> Neo4j Indexed KG (LPG + 3-Level RDFS + Chained Inference + Wikidata)
  -> Deterministic 3-Way Provenance Audit (explicit / inferred / wikidata)
  -> LLM (Grounded Natural-Language Answer)
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from neo4j import GraphDatabase

ROOT_DIR = Path(__file__).resolve().parent.parent

SOLAR_SYSTEM_SCHEMA = """
NODE LABELS AND PROPERTIES (Domain Layer — Hand-Built LPG + Wikidata Properties):
- :Star {name, spectral_type, diameter_km, mass_earth, age_billion_years, description,
         wikidata_id, surface_gravity_ms2, density_kgm3}
  Example: 'Sun'
- :Planet {name, planet_type, order_from_sun, distance_au, diameter_km, orbital_period_days,
           has_rings, known_moons_total,
           wikidata_id, orbital_eccentricity, surface_gravity_ms2, density_kgm3, discovery_date_wikidata}
  Examples: 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'
  Note: planet_type values are 'Terrestrial', 'Gas Giant', 'Ice Giant'.
  Note: `known_moons_total` stores real-world 2026 confirmed totals (e.g., Jupiter: 115, Saturn: 293),
        while modeled major moons also exist as :Moon nodes via (:Moon)-[:ORBITS]->(:Planet).
- :DwarfPlanet {name, distance_au, diameter_km, orbital_period_days, discovery_year,
                wikidata_id, orbital_eccentricity, surface_gravity_ms2, density_kgm3, discovery_date_wikidata}
  Examples: 'Ceres', 'Pluto'
- :Moon {name, diameter_km, orbital_period_days, discovery_year, notable_feature,
         wikidata_id, orbital_eccentricity, surface_gravity_ms2, density_kgm3, discovery_date_wikidata}
  Examples: 'Moon', 'Phobos', 'Deimos', 'Io', 'Europa', 'Ganymede', 'Callisto', 'Titan',
            'Enceladus', 'Rhea', 'Triton', 'Charon'
- :Region {name, range_au, description}
  Examples: 'Inner Solar System', 'Asteroid Belt', 'Outer Solar System', 'Kuiper Belt'
- :SpaceMission {name, agency, launch_year, mission_type,
                 wikidata_id, launch_date_wikidata, cospar_id, launch_mass_kg, launch_site_wikidata}
  Examples: 'Apollo 11', 'Mariner 10', 'Voyager 1', 'Voyager 2', 'Galileo', 'Cassini-Huygens',
            'MESSENGER', 'New Horizons', 'Juno'

WIKIDATA-SOURCED ENTITY LABELS (source = 'wikidata'):
- :Astronomer {name, wikidata_id, birth_year, nationality, source}
  Examples: 'Galileo Galilei', 'Christiaan Huygens', 'William Herschel', 'Asaph Hall',
            'Giovanni Domenico Cassini', 'William Lassell', 'James W. Christy', 'Clyde Tombaugh', 'Giuseppe Piazzi'
- :SpaceAgency {name, full_name, wikidata_id, country, source}
  Examples: 'NASA', 'JPL', 'Applied Physics Laboratory'

ONTOLOGY LAYER (3-Level RDFS loaded via rdflib-neo4j):
- Level 0: CelestialBody, Region, SpaceMission, Agent
- Level 1: Star, PlanetaryBody, Moon (subClassOf CelestialBody); Astronomer, SpaceAgency (subClassOf Agent)
- Level 2: Planet, DwarfPlanet (subClassOf PlanetaryBody)
- Every domain node is linked via (:DomainNode)-[:INSTANCE_OF]->(:Resource:rdfs__Class).

RELATIONSHIP TYPES, DIRECTIONS & PROVENANCE:
1. Explicit hand-built relationships (LPG):
   - (:Planet|:DwarfPlanet)-[:ORBITS]->(:Star)
   - (:Moon)-[:ORBITS]->(:Planet|:DwarfPlanet)
   - (:Planet|:DwarfPlanet)-[:LOCATED_IN]->(:Region)
   - (:SpaceMission)-[:EXPLORED {year}]->(:Planet|:DwarfPlanet|:Moon)
   - (:Region)-[:NEXT_REGION]->(:Region)
2. Inferred relationships (Cypher inference rules; carry `inferred: true`, `rule`):
   - (:Moon)-[:ORBITS_SUN_INDIRECTLY {inferred: true, rule, via_body, via_planet}]->(:Star)
   - (:Moon)-[:INDIRECTLY_LOCATED_IN {inferred: true, rule, via_body, via_planet}]->(:Region)
   - (:SpaceMission)-[:EXPLORED_REGION {inferred: true, rule, via_bodies, chained_from_inferred}]->(:Region)
     (Chained rule combining EXPLORED with LOCATED_IN or inferred INDIRECTLY_LOCATED_IN)
3. External Wikidata relationships (carry `source: 'wikidata'`, `wikidata_property`):
   - (:Planet|:DwarfPlanet|:Moon)-[:DISCOVERED_BY {source: 'wikidata', wikidata_property: 'P61'}]->(:Astronomer)
   - (:SpaceMission)-[:OPERATED_BY {source: 'wikidata', wikidata_property: 'P137'}]->(:SpaceAgency)
"""

TEXT2CYPHER_SYSTEM_PROMPT = f"""You are an expert Neo4j Cypher query generator for a Solar System Knowledge Graph.
Translate the user's natural-language question into a single, valid, read-only Cypher query.

GRAPH SCHEMA:
{SOLAR_SYSTEM_SCHEMA}

STRICT RULES:
1. Return ONLY raw Cypher — no markdown code fences, no explanations, no comments.
2. Only use read-only clauses (MATCH, OPTIONAL MATCH, WHERE, WITH, RETURN, ORDER BY, LIMIT, shortestPath).
   NEVER use CREATE, MERGE, SET, DELETE, REMOVE, or DROP.
3. Match entity names accurately using the exact names listed in the schema.
4. For transitive orbit questions ("indirectly orbit the Sun"), query `:ORBITS_SUN_INDIRECTLY` and return `r.inferred AS is_inferred, r.via_body AS via_body`.
5. For indirect moon region questions ("indirectly located in"), query `:INDIRECTLY_LOCATED_IN` and return `r.inferred AS is_inferred, r.via_body AS via_body`.
6. For mission regional coverage questions ("which region did <mission> explore" / chained inference rule), query `:EXPLORED_REGION` and return `r.inferred AS is_inferred, r.chained_from_inferred AS chained_from_inferred, r.via_bodies AS via_bodies`.
7. For Wikidata discovery/operator questions, query `:DISCOVERED_BY` or `:OPERATED_BY` and return `r.source AS rel_source` alongside relevant Wikidata properties (`wikidata_id`, `orbital_eccentricity`, `surface_gravity_ms2`, `launch_date_wikidata`, `cospar_id`).
8. When using `ORDER BY` after aggregation (`count`, `collect`), ALWAYS introduce a `WITH` clause before `RETURN` so variables remain in scope.
9. For path-finding questions ("shortest path", "how are X and Y connected"), use `shortestPath((a)-[:REL1|REL2|...*..8]-(b))` (matching only the relationship types requested, or `ORBITS|LOCATED_IN|EXPLORED|NEXT_REGION|DISCOVERED_BY|OPERATED_BY|ORBITS_SUN_INDIRECTLY|INDIRECTLY_LOCATED_IN|EXPLORED_REGION` if unspecified — NEVER include `INSTANCE_OF`), and return:
   `[n IN nodes(p) | n.name] AS path_nodes`,
   `[rel IN relationships(p) | type(rel)] AS path_rels`,
   `[rel IN relationships(p) | coalesce(rel.inferred, false)] AS rel_inferred_flags`,
   `[rel IN relationships(p) | coalesce(rel.source, 'explicit')] AS rel_sources`,
   `length(p) AS hop_count`.
10. For moon-count comparisons between planets (e.g., Jupiter vs Saturn), return BOTH `p.known_moons_total AS total_known_moons` AND `count(m) AS modeled_moons_in_kg, collect(m.name) AS modeled_moon_names` using `OPTIONAL MATCH (m:Moon)-[:ORBITS]->(p)`.
"""

GROUNDED_ANSWER_SYSTEM_PROMPT = """You are a grounded Knowledge Graph QA assistant for the Solar System Knowledge Graph.
You MUST answer the user's question STRICTLY based on the Neo4j query results provided below.
Do NOT invent facts that are absent from the query results.

MANDATORY 3-WAY PROVENANCE RULE:
Your graph contains THREE distinct provenance layers:
  (1) Hand-built explicit facts stored directly in the LPG (`explicit`),
  (2) Derived relationships created by our Cypher inference rules (`inferred: true`),
  (3) External Knowledge Base properties/relationships retrieved from Wikidata (`source: "wikidata"`).

In EVERY answer, you MUST include a clear final sentence starting with "Provenance:" that explicitly states which layer(s) produced the answer, matching the detected provenance provided to you:
- If `explicit`: "Provenance: This answer comes from explicit hand-built facts stored directly in the Knowledge Graph."
- If `inferred`: "Provenance: This answer was produced by the graph's Cypher inference rule (`inferred: true`)."
- If `wikidata`: "Provenance: This answer comes from external Knowledge Base data retrieved from Wikidata (`source: \"wikidata\"`)."
- If `mixed`: clearly state which layers were combined (e.g., hand-built explicit facts + Wikidata `source: \"wikidata\"`, or explicit + inferred `inferred: true`).
- If Neo4j returned no rows: clearly state that the Knowledge Graph does not contain an answer to the question rather than hallucinating.

Keep the answer clear, accurate, and concise (2-5 sentences).
"""

FORBIDDEN_CYPHER_RE = re.compile(
    r"\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\s+CSV|CALL\s+dbms|CALL\s+apoc\.periodic)\b",
    re.IGNORECASE,
)

INFERRED_RELS = ("ORBITS_SUN_INDIRECTLY", "INDIRECTLY_LOCATED_IN", "EXPLORED_REGION")
WIKIDATA_RELS = ("DISCOVERED_BY", "OPERATED_BY")
EXPLICIT_RELS = ("ORBITS", "LOCATED_IN", "EXPLORED", "NEXT_REGION")
WIKIDATA_PROPS = (
    "wikidata_id",
    "wikidata_description",
    "orbital_eccentricity",
    "surface_gravity_ms2",
    "density_kgm3",
    "discovery_date_wikidata",
    "launch_date_wikidata",
    "cospar_id",
    "launch_mass_kg",
    "launch_site_wikidata",
)
EXPLICIT_PROPS = (
    "diameter_km",
    "orbital_period_days",
    "discovery_year",
    "notable_feature",
    "known_moons_total",
    "planet_type",
    "order_from_sun",
    "distance_au",
    "has_rings",
    "range_au",
    "launch_year",
    "mission_type",
    "agency",
    "spectral_type",
    "mass_earth",
)


@dataclass
class ChatbotTurn:
    question: str
    question_type: str
    generated_cypher: str
    raw_results: list[dict[str, Any]]
    provenance: str
    answer: str
    latency_sec: float = 0.0
    error: str | None = None
    initial_cypher_before_fix: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def clean_cypher_output(raw: str) -> str:
    txt = raw.strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```[a-zA-Z]*\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    txt = txt.strip()
    if txt.endswith(";"):
        txt = txt[:-1].strip()
    return txt


def validate_read_only_cypher(cypher: str) -> None:
    if FORBIDDEN_CYPHER_RE.search(cypher):
        raise ValueError(f"Blocked non-read-only Cypher statement: {cypher}")


def detect_provenance(cypher: str, rows: list[dict[str, Any]]) -> str:
    """Deterministically audit 3-way provenance: explicit, inferred, wikidata, or mixed."""
    if not rows:
        return "no_results"

    has_inferred = False
    has_wikidata = False
    has_explicit = False

    # 1. Inspect returned row fields (path arrays + scalar flags)
    for row in rows:
        if row.get("is_inferred") is True or row.get("inferred") is True:
            has_inferred = True
        if row.get("rel_source") == "wikidata" or row.get("source") == "wikidata":
            has_wikidata = True

        # Path-finding arrays
        path_rels = row.get("path_rels")
        if isinstance(path_rels, list):
            for rt in path_rels:
                if rt in INFERRED_RELS:
                    has_inferred = True
                elif rt in WIKIDATA_RELS:
                    has_wikidata = True
                elif rt in EXPLICIT_RELS:
                    has_explicit = True

        flags = row.get("rel_inferred_flags")
        if isinstance(flags, list):
            if any(f is True for f in flags):
                has_inferred = True

        srcs = row.get("rel_sources")
        if isinstance(srcs, list):
            if any(s == "wikidata" for s in srcs):
                has_wikidata = True

    # 2. Inspect Cypher query patterns & projected properties
    if any(re.search(rf"\b{rel}\b", cypher) for rel in INFERRED_RELS):
        has_inferred = True
    if any(re.search(rf"\b{rel}\b", cypher) for rel in WIKIDATA_RELS) or re.search(
        r":(Astronomer|SpaceAgency)\b", cypher
    ):
        has_wikidata = True
    if any(p in cypher for p in WIKIDATA_PROPS):
        has_wikidata = True

    # Explicit check only if non-path explicit edge or explicit property is actually used
    if not any(isinstance(r.get("path_rels"), list) for r in rows):
        if any(re.search(rf":{rel}\b", cypher) for rel in EXPLICIT_RELS):
            has_explicit = True
        if any(f".{p}" in cypher for p in EXPLICIT_PROPS):
            has_explicit = True

    layers = []
    if has_explicit:
        layers.append("explicit")
    if has_inferred:
        layers.append("inferred")
    if has_wikidata:
        layers.append("wikidata")

    if not layers:
        return "explicit"
    if len(layers) == 1:
        return layers[0]
    return "mixed (" + " + ".join(layers) + ")"


class SolarSystemGraphRAGChatbot:
    def __init__(
        self,
        neo4j_uri: str | None = None,
        neo4j_user: str | None = None,
        neo4j_password: str | None = None,
        neo4j_database: str | None = None,
        gemini_api_key: str | None = None,
        gemini_model: str | None = None,
    ) -> None:
        load_dotenv(ROOT_DIR / ".env")
        self.neo4j_uri = neo4j_uri or os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = neo4j_user or os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = neo4j_password or os.getenv("NEO4J_PASSWORD", "")
        self.neo4j_database = neo4j_database or os.getenv("NEO4J_DATABASE", "solarsystem")
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = gemini_model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

        if not self.neo4j_password or self.neo4j_password == "CHANGE_ME":
            raise ValueError("NEO4J_PASSWORD is missing. Configure .env or Colab Secrets.")
        if not self.gemini_api_key or self.gemini_api_key == "CHANGE_ME":
            raise ValueError("GEMINI_API_KEY is missing. Configure .env or Colab Secrets.")

        self.driver = GraphDatabase.driver(self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password))
        self.driver.verify_connectivity()
        self.client = genai.Client(api_key=self.gemini_api_key)

    def close(self) -> None:
        self.driver.close()

    def _call_llm_with_retry(self, contents: str, system_instruction: str, temperature: float) -> str:
        last_exc: Exception | None = None
        for attempt in range(1, 6):
            try:
                resp = self.client.models.generate_content(
                    model=self.gemini_model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=temperature,
                    ),
                )
                return (resp.text or "").strip()
            except Exception as exc:
                last_exc = exc
                msg = str(exc)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "503" in msg:
                    wait_s = 18 * attempt
                    print(f"[Rate-limit retry {attempt}/5] Waiting {wait_s}s...")
                    time.sleep(wait_s)
                    continue
                raise
        raise RuntimeError(f"Gemini API call failed after retries: {last_exc}")

    def generate_cypher(self, question: str, error_feedback: str | None = None) -> str:
        prompt = f"User question: {question}"
        if error_feedback:
            prompt += (
                f"\n\nYour previous Cypher query failed in Neo4j with this error:\n{error_feedback}\n"
                "Fix the Cypher query and return ONLY the corrected raw Cypher statement."
            )
        raw = self._call_llm_with_retry(
            contents=prompt,
            system_instruction=TEXT2CYPHER_SYSTEM_PROMPT,
            temperature=0.0,
        )
        cypher = clean_cypher_output(raw)
        validate_read_only_cypher(cypher)
        return cypher

    def run_cypher(self, cypher: str) -> list[dict[str, Any]]:
        with self.driver.session(database=self.neo4j_database) as session:
            return session.run(cypher).data()

    def generate_grounded_answer(
        self, question: str, cypher: str, rows: list[dict[str, Any]], provenance: str
    ) -> str:
        prompt = (
            f"User question: {question}\n\n"
            f"Executed Cypher query:\n{cypher}\n\n"
            f"Detected 3-way provenance: {provenance}\n\n"
            f"Raw Neo4j results (JSON):\n{json.dumps(rows, indent=2, default=str)}\n\n"
            "Produce a concise, factually grounded natural-language answer with the mandatory Provenance sentence."
        )
        return self._call_llm_with_retry(
            contents=prompt,
            system_instruction=GROUNDED_ANSWER_SYSTEM_PROMPT,
            temperature=0.1,
        )

    def ask(self, question: str, question_type: str = "General", retry_on_error: bool = True) -> ChatbotTurn:
        t0 = time.perf_counter()
        cypher = self.generate_cypher(question)
        initial_cypher = None
        error_msg = None

        try:
            rows = self.run_cypher(cypher)
        except Exception as exc:
            error_msg = str(exc)
            if not retry_on_error:
                return ChatbotTurn(
                    question=question,
                    question_type=question_type,
                    generated_cypher=cypher,
                    raw_results=[],
                    provenance="error",
                    answer=f"Query execution failed: {error_msg}",
                    latency_sec=round(time.perf_counter() - t0, 2),
                    error=error_msg,
                )
            initial_cypher = cypher
            cypher = self.generate_cypher(question, error_feedback=error_msg)
            rows = self.run_cypher(cypher)
            error_msg = f"Initial query auto-repaired. Original Neo4j error: {error_msg}"

        provenance = detect_provenance(cypher, rows)
        answer = self.generate_grounded_answer(question, cypher, rows, provenance)

        return ChatbotTurn(
            question=question,
            question_type=question_type,
            generated_cypher=cypher,
            raw_results=rows,
            provenance=provenance,
            answer=answer,
            latency_sec=round(time.perf_counter() - t0, 2),
            error=error_msg,
            initial_cypher_before_fix=initial_cypher,
        )


def _print_turn(turn: ChatbotTurn) -> None:
    print(f"\n[Generated Cypher]\n{turn.generated_cypher}\n")
    print(f"[Raw Neo4j Results] ({len(turn.raw_results)} rows): {json.dumps(turn.raw_results, ensure_ascii=False)}")
    print(f"[Provenance] {turn.provenance}  |  [Latency] {turn.latency_sec}s")
    if turn.error:
        print(f"[Auto-Repair Note] {turn.error}")
    print(f"\n[Answer]\n{turn.answer}\n")
    print("-" * 72)


if __name__ == "__main__":
    import sys

    bot = SolarSystemGraphRAGChatbot()
    try:
        if len(sys.argv) > 1:
            q = " ".join(sys.argv[1:]).strip()
            print(f"Question: {q}")
            _print_turn(bot.ask(q))
        else:
            print("=" * 72)
            print(" Solar System GraphRAG Chatbot (Final Project — 3-Way Provenance)")
            print(" Layers: Explicit LPG | Inferred Rules | External Wikidata")
            print(" Type your question and press Enter. Type 'exit' or 'q' to quit.")
            print("=" * 72)
            while True:
                try:
                    q = input("\nYou: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nExiting chatbot.")
                    break
                if not q:
                    continue
                if q.lower() in {"exit", "quit", "q"}:
                    print("Goodbye!")
                    break
                try:
                    _print_turn(bot.ask(q))
                except Exception as exc:
                    print(f"\n[Error] {exc}\n")
    finally:
        bot.close()

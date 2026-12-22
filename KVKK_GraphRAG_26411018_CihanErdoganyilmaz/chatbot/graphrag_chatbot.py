#!/usr/bin/env python3
"""
INF 528 - Final Project - Tasks 3, 5B & 6D:
Full-Scale Explainable GraphRAG (Text2Cypher) Chatbot with:
  - Dynamic Question-Aware Schema Pruning (Full vs. Pruned schema toggle)
  - 3-Way Provenance Detection & Attribution:
      1. Hand-built explicit facts (`explicit`)
      2. Chained Cypher inference rules (`inferred: true`)
      3. External Wikidata enrichment (`source: "wikidata"`)
  - 1-Hop Hybrid Statutory Provision & Board Precedent Hydration
  - Dual-Output Grounded Synthesis (`lawyer_answer` + `graphrag_explanation`)

Never hardcode API keys; credentials are loaded from `.env` or environment variables.
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from neo4j import GraphDatabase

try:
    from schema_pruner import get_full_schema_prompt, prune_schema_for_question
except ImportError:
    from chatbot.schema_pruner import get_full_schema_prompt, prune_schema_for_question

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen")

TEXT2CYPHER_RULES = """
CRITICAL RULES:
1. Output ONLY raw Cypher code (no markdown fences, no explanation, no preamble).
2. Strictly READ-ONLY: NEVER use CREATE, MERGE, DELETE, DETACH, SET, REMOVE, DROP, or CALL dbms.*.
3. Because domain nodes carry leaf labels (e.g. :Regulation, :Communique, :BoardDecision, :SpecialCategoryData, :PreventiveObligation, :RemedialObligation, :AmendmentLaw, :InternationalInstrument, :SupervisoryAuthority, :LegislativeBody, :JudicialBody, :Ministry), NEVER match abstract parent labels like `:SecondaryLegislation`, `:PrimaryLegislation`, `:Obligation`, `:LegalBasis`, `:Sanction`, or `:PublicAuthority` directly as node labels! Instead, traverse `-[:INSTANCE_OF]->(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: "..."})` OR match explicit leaf labels.
4. For Turkish text matching, prefer exact `id` or `name` values from the schema above or substring match (`CONTAINS`).
5. ALWAYS return provenance metadata: for relationships return `type(r) AS RelType`, `coalesce(r.inferred, false) AS isInferred`, and `coalesce(r.source, 'local') AS source`. For Wikidata queries, also return `n.wikidata_id AS wikidataId` and relevant `wd_*` properties (`wd_inception`, `wd_publication_date`, `wd_effective_date`, `wd_official_website`, `wd_short_names`, `wd_instance_of`).
6. For 4-5 hop path-finding queries, use explicit multi-hop patterns or `shortestPath` and ALWAYS return `length(p) AS Hops`, `[n IN nodes(p) | n.name] AS PathNodes`, `[r IN relationships(p) | type(r)] AS PathRels`, and `[r IN relationships(p) | CASE WHEN r.source = 'wikidata' THEN 'wikidata' WHEN coalesce(r.inferred, false) THEN 'inferred' ELSE 'explicit' END] AS PathProvenance`.
7. Avoid Neo4j Cypher 25 syntax errors: NEVER use deprecated `id(n)`, ensure all variables in `RETURN` / `WITH` are in scope, and avoid Cartesian warnings when joining unrelated nodes (use `UNION` or `COLLECT` if needed).
"""


def build_text2cypher_instruction(schema_text: str) -> str:
    return (
        "You are a Neo4j Cypher 25 expert specializing in Turkish Personal Data Protection Law (6698 KVKK) Knowledge Graphs.\n"
        "Translate the user's natural-language question into a SINGLE, valid, READ-ONLY Cypher query against the schema below.\n\n"
        f"{schema_text}\n"
        f"{TEXT2CYPHER_RULES}"
    )


DUAL_OUTPUT_SYNTHESIS_INSTRUCTION = """
You are a senior Turkish Personal Data Protection Law (6698 KVKK) legal counsel operating inside a Full-Scale Explainable GraphRAG system.
Produce TWO cleanly separated outputs in valid JSON format with EXACTLY these two string keys:
{
  "lawyer_answer": "...",
  "graphrag_explanation": "..."
}

RULES FOR `lawyer_answer`:
1. Write in clear, authoritative, accurate Turkish grounded STRICTLY in the Neo4j query results AND the accompanying Hydrated Provisions context. Do NOT fabricate facts outside the provided evidence.
2. Cite exact legal provisions, subparagraphs, deadlines, fine/imprisonment bands, Kurul kararları, or exact Wikidata metadata (dates, URLs, QIDs, jurisdictions, replaced predecessors) cleanly.
3. For 4–5 hop path-finding questions, list the complete step-by-step chain cleanly in order (showing every hop and the exact hop count).
4. WIKIDATA ATTRIBUTION RULE (MANDATORY): Whenever the answer uses ANY information retrieved from Wikidata (`wikidata_id`, `wd_*` properties, `:ExternalEntity`, or `source: "wikidata"` edges), you MUST explicitly state in the prose AND in the provenance footer that this information comes from **Wikidata** (e.g., "Wikidata harici bilgi tabanından alınan verilere göre...").
5. Keep database internals (`Neo4j`, `Cypher`, node IDs like `act_genetik_lab`, internal labels like `ProcessingActivity`) OUT of `lawyer_answer` (put them in `graphrag_explanation`), EXCEPT explicitly mentioning **Wikidata** (and QIDs if helpful) when Wikidata provenance is used!
6. EMPTY-RESULT RULE: If Raw Neo4j Results has 0 rows, state plainly in 1–2 sentences that no matching records were found; do NOT fabricate facts.
7. MANDATORY PROVENANCE FOOTER at the very end of `lawyer_answer` distinguishing our 3 provenance types (`explicit`, `inferred: true`, `source: "wikidata"`):
   - Always begin with `**Veri Kaynağı / Dayanak Niteliği:**` and explicitly list which of the 3 source types were used:
     * **Açık Mevzuat Verisi (Explicit)** — if explicit hand-built data was used
     * **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`)** — if inference rules were used
     * **Wikidata Harici Bilgi Tabanı (`source: "wikidata"`)** — if Wikidata data/relationships were used

RULES FOR `graphrag_explanation` (Audience: Technical / GraphRAG Reviewer):
Write a structured, concise technical explanation in Turkish with 3 bullet headings:
- **Sorgu Stratejisi ve Şema Budama:** State whether full or pruned schema was used, which modules were active, and how Cypher matched domain/ontology/Wikidata nodes.
- **Graf Yolu, Zincirleme Çıkarım ve Kanıt Türleri:** List the exact relationship types traversed, distinguishing `explicit`, `inferred: true` (including chain stage / rule), and `source: "wikidata"` edges.
- **Doğrulama ve Zenginleştirme Özeti:** State returned row count, hop count (if path-finding), and which `:Article`/`:BoardDecision`/`:Sanction` nodes were hydrated.
"""

FORBIDDEN_CYPHER_PATTERN = re.compile(
    r"\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\s+CSV|FOREACH)\b",
    re.IGNORECASE,
)

INFERRED_REL_NAMES = {
    "MUST_COMPLY_WITH",
    "EXPOSED_TO_SANCTION",
    "AGGRAVATED_PENALTY_APPLIES",
    "JOINTLY_LIABLE_FOR",
    "IMPACTS_IF_AMENDED",
    "DERIVES_AUTHORITY_FROM",
    "BOUND_BY_PRECEDENT",
    "SUBJECT_TO_ENFORCEMENT_BY",
}

WIKIDATA_REL_NAMES = {
    "WD_APPLIES_TO_JURISDICTION",
    "WD_HEADQUARTERED_IN",
    "WD_REPLACES",
    "WD_PART_OF",
}

WIKIDATA_PROP_PATTERN = re.compile(
    r"\b(wikidata_id|wd_inception|wd_publication_date|wd_effective_date|wd_official_website|"
    r"wd_short_names|wd_instance_of|wd_label_en|wd_description_en|wd_source|ExternalEntity|"
    r"WD_APPLIES_TO_JURISDICTION|WD_HEADQUARTERED_IN|WD_REPLACES|WD_PART_OF)\b",
    re.IGNORECASE,
)

EXPLICIT_REL_NAMES = {
    "PART_OF", "BASED_ON", "GROUNDED_IN", "AMENDS", "HARMONIZED_WITH", "INTERPRETS",
    "ISSUED_BY", "ENACTED_BY", "REFERS_TO", "DEFINES_OBLIGATION", "GRANTS_RIGHT",
    "ESTABLISHES_BASIS", "ENFORCED_BY", "TRIGGERS_SANCTION", "HAS_RIGHT", "APPLIES_TO",
    "COMPLAINS_TO", "ACTS_ON_BEHALF_OF", "IMPOSES", "ADJUDICATES", "REVIEWS_APPEALS_AGAINST",
    "AFFILIATED_WITH", "PROCESSES", "RELIES_ON", "FULFILLS",
}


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


def clean_cypher_output(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:cypher)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    return text.strip().rstrip(";")


def detect_provenance(cypher: str, rows: list[dict[str, Any]]) -> str:
    """Programmatically distinguish all 3 provenance sources: EXPLICIT, INFERRED, and WIKIDATA."""
    has_explicit = False
    has_inferred = False
    has_wikidata = False

    def scan_value(val: Any, key: str = "") -> None:
        nonlocal has_explicit, has_inferred, has_wikidata
        k_low = key.lower()
        if isinstance(val, dict):
            for k, v in val.items():
                scan_value(v, k)
        elif isinstance(val, list):
            for item in val:
                scan_value(item, key)
        elif isinstance(val, bool) and "inferred" in k_low:
            if val:
                has_inferred = True
            else:
                has_explicit = True
        elif isinstance(val, str):
            v_low = val.lower()
            if val in INFERRED_REL_NAMES or v_low == "inferred":
                has_inferred = True
            elif val in WIKIDATA_REL_NAMES or v_low == "wikidata" or "wikidata" in k_low or k_low.startswith("wd_"):
                if val.strip():
                    has_wikidata = True
            elif val in EXPLICIT_REL_NAMES or v_low == "explicit":
                has_explicit = True

    for row in rows:
        scan_value(row)

    for rel in INFERRED_REL_NAMES:
        if re.search(rf"\b{rel}\b", cypher):
            has_inferred = True
    for rel in WIKIDATA_REL_NAMES:
        if re.search(rf"\b{rel}\b", cypher):
            has_wikidata = True
    if WIKIDATA_PROP_PATTERN.search(cypher):
        has_wikidata = True
    for rel in EXPLICIT_REL_NAMES:
        if re.search(rf"\b{rel}\b", cypher):
            has_explicit = True

    # If a query reads explicit domain properties alongside Wikidata properties (e.g., year, summary, clauses)
    if re.search(r"\b(summary|clauses|topic|lawNo|minFineTRY|maxFineTRY|minPrisonYears|roleDescription|decisionNo)\b", cypher):
        has_explicit = True

    tags: list[str] = []
    if has_explicit:
        tags.append("EXPLICIT")
    if has_inferred:
        tags.append("INFERRED (inferred: true)")
    if has_wikidata:
        tags.append('WIKIDATA (source: "wikidata")')
    if not tags:
        tags.append("EXPLICIT")
    return " + ".join(tags)


def _extract_usage(resp: Any) -> dict[str, int]:
    um = getattr(resp, "usage_metadata", None)
    if not um:
        return {"prompt_tokens": 0, "output_tokens": 0, "thoughts_tokens": 0}
    return {
        "prompt_tokens": int(getattr(um, "prompt_token_count", 0) or 0),
        "output_tokens": int(getattr(um, "candidates_token_count", 0) or 0),
        "thoughts_tokens": int(getattr(um, "thoughts_token_count", 0) or 0),
    }


@dataclass
class GraphRAGResult:
    question: str
    question_type: str
    schema_mode: str
    selected_modules: list[str]
    schema_chars: int
    cypher_query: str
    raw_results: list[dict[str, Any]]
    provenance: str
    lawyer_answer: str
    graphrag_explanation: str
    final_answer: str = ""
    error: str | None = None
    retried_from_cypher: str | None = None
    retried_from_error: str | None = None
    model_used: str = DEFAULT_GEMINI_MODEL
    timings_ms: dict[str, int] = field(default_factory=dict)
    text2cypher_tokens: dict[str, int] = field(default_factory=dict)
    token_usage: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.final_answer:
            self.final_answer = self.lawyer_answer


class KVKKGraphRAGChatbot:
    """Full-Scale Explainable GraphRAG Chatbot with Schema Pruning and 3-Way Provenance."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        neo4j_uri: str | None = None,
        neo4j_user: str | None = None,
        neo4j_password: str | None = None,
        neo4j_database: str | None = None,
    ) -> None:
        self.model = model or DEFAULT_GEMINI_MODEL
        resolved_key = api_key or os.getenv("GEMINI_API_KEY", "")
        if not resolved_key or "DUMMY" in resolved_key or "your_" in resolved_key:
            raise ValueError(
                "GEMINI_API_KEY is missing or still a placeholder. "
                "Please set GEMINI_API_KEY in .env or environment variables."
            )

        uri, user, pwd, db = get_neo4j_config()
        self.neo4j_uri = neo4j_uri or uri
        self.neo4j_user = neo4j_user or user
        self.neo4j_password = neo4j_password or pwd
        self.neo4j_database = neo4j_database or db

        self.client = genai.Client(api_key=resolved_key)
        self.driver = GraphDatabase.driver(
            self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password)
        )

    def close(self) -> None:
        self.driver.close()

    def generate_cypher(
        self,
        question: str,
        system_instruction: str,
        error_feedback: str | None = None,
    ) -> tuple[str, dict[str, int]]:
        prompt = f"User question: {question}"
        if error_feedback:
            prompt += (
                f"\n\nYour previous Cypher query failed or returned 0 rows:\n"
                f"{error_feedback}\n"
                f"Fix the Cypher query strictly following the schema and rules above. Output ONLY raw Cypher."
            )

        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.0,
            ),
        )
        return clean_cypher_output(resp.text or ""), _extract_usage(resp)

    def run_cypher(self, cypher: str) -> list[dict[str, Any]]:
        if FORBIDDEN_CYPHER_PATTERN.search(cypher):
            raise ValueError(f"Blocked non-read-only Cypher query: {cypher}")
        with self.driver.session(database=self.neo4j_database) as session:
            result = session.run(cypher)
            return [dict(record) for record in result]

    def hydrate_statutory_context(
        self,
        cypher: str,
        raw_results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        if not raw_results:
            return []

        tokens: set[str] = set()

        def harvest(obj: Any) -> None:
            if isinstance(obj, dict):
                for v in obj.values():
                    harvest(v)
            elif isinstance(obj, list):
                for item in obj:
                    harvest(item)
            elif isinstance(obj, str):
                s = obj.strip()
                if 2 <= len(s) <= 140:
                    tokens.add(s)

        harvest(raw_results)
        for lit in re.findall(r"['\"]([^'\"]{3,80})['\"]", cypher):
            tokens.add(lit.strip())

        if not tokens:
            return []

        token_list = list(tokens)[:120]
        hydration_query = """
        MATCH (n)
        WHERE NOT n:Resource AND (n.id IN $tokens OR n.name IN $tokens)
        OPTIONAL MATCH (n)-[:DEFINES_OBLIGATION|ENFORCED_BY|TRIGGERS_SANCTION|GRANTS_RIGHT|ESTABLISHES_BASIS|PART_OF|IMPOSES|ADJUDICATES|EXPOSED_TO_SANCTION|MUST_COMPLY_WITH|INTERPRETS|BOUND_BY_PRECEDENT|REFERS_TO*0..1]-(ctx)
        WHERE ctx:Article OR ctx:AdministrativeFine OR ctx:CriminalPenalty OR ctx:SecurityMeasure OR ctx:BoardDecision
        WITH DISTINCT ctx
        WHERE ctx IS NOT NULL
        RETURN ctx.id AS id,
               ctx.name AS name,
               labels(ctx) AS labels,
               ctx.summary AS summary,
               ctx.clauses AS clauses,
               ctx.subClauseFloors AS subClauseFloors,
               ctx.note AS note
        ORDER BY ctx.id
        LIMIT 20
        """
        try:
            with self.driver.session(database=self.neo4j_database) as session:
                return [dict(r) for r in session.run(hydration_query, tokens=token_list)]
        except Exception:
            return []

    def synthesize_dual_output(
        self,
        question: str,
        cypher: str,
        raw_results: list[dict[str, Any]],
        provenance: str,
        schema_mode: str,
        selected_modules: list[str],
        error_note: str | None = None,
        hydrated_provisions: list[dict[str, Any]] | None = None,
    ) -> tuple[str, str, dict[str, int]]:
        results_json = json.dumps(raw_results, ensure_ascii=False, indent=2, default=str)
        hydrated_json = json.dumps(hydrated_provisions or [], ensure_ascii=False, indent=2, default=str)
        user_content = (
            f"User Question:\n{question}\n\n"
            f"Schema Mode: {schema_mode} (Active Modules: {', '.join(selected_modules)})\n\n"
            f"Executed Cypher Query:\n{cypher}\n\n"
            f"Detected Provenance:\n{provenance}\n"
            + (f"Execution Error (if any):\n{error_note}\n" if error_note else "")
            + f"\nRaw Neo4j Query Results ({len(raw_results)} rows):\n{results_json}\n\n"
            + f"Hydrated Statutory Provisions & Board Precedents ({len(hydrated_provisions or [])} linked items):\n{hydrated_json}"
        )
        resp = self.client.models.generate_content(
            model=self.model,
            contents=user_content,
            config=types.GenerateContentConfig(
                system_instruction=DUAL_OUTPUT_SYNTHESIS_INSTRUCTION,
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
        raw_text = (resp.text or "").strip()
        if raw_text.startswith("```"):
            raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
            raw_text = re.sub(r"\s*```$", "", raw_text).strip()
        usage = _extract_usage(resp)
        try:
            parsed = json.loads(raw_text, strict=False)
            lawyer_ans = str(parsed.get("lawyer_answer", "")).strip()
            tech_exp = str(parsed.get("graphrag_explanation", "")).strip()
            return lawyer_ans, tech_exp, usage
        except Exception:
            m_law = re.search(
                r'"lawyer_answer"\s*:\s*"(.*?)"\s*,\s*"graphrag_explanation"\s*:\s*"(.*?)"\s*\}?\s*$',
                raw_text,
                re.DOTALL,
            )
            if m_law:
                la = m_law.group(1).replace("\\n", "\n").replace('\\"', '"').strip()
                te = m_law.group(2).replace("\\n", "\n").replace('\\"', '"').strip()
                return la, te, usage
            return raw_text, "Yapılandırılmış teknik açıklama ayrıştırılamadı.", usage

    def ask(
        self,
        question: str,
        question_type: str = "General",
        use_schema_pruning: bool = True,
        allow_retry: bool = True,
        fallback_full_on_retry: bool = False,
    ) -> GraphRAGResult:
        t_start = time.perf_counter()
        total_usage = {"prompt_tokens": 0, "output_tokens": 0, "thoughts_tokens": 0}

        def add_usage(u: dict[str, int]) -> None:
            for k in total_usage:
                total_usage[k] += u.get(k, 0)

        if use_schema_pruning:
            pruned = prune_schema_for_question(question)
            schema_text = pruned.schema_text
            schema_mode = "pruned"
            selected_modules = pruned.selected_modules
        else:
            schema_text = get_full_schema_prompt()
            schema_mode = "full"
            selected_modules = ["ALL (9 modules)"]

        sys_instr = build_text2cypher_instruction(schema_text)

        # Stage 1: Text2Cypher
        t1 = time.perf_counter()
        cypher, u1 = self.generate_cypher(question, system_instruction=sys_instr)
        add_usage(u1)
        cypher_ms = int((time.perf_counter() - t1) * 1000)

        retried_from_cypher = None
        retried_from_error = None
        exec_error = None
        rows: list[dict[str, Any]] = []

        # Stage 2: Execute on Neo4j (+ optional self-healing retry)
        t2 = time.perf_counter()
        retry_instr = (
            build_text2cypher_instruction(get_full_schema_prompt())
            if (use_schema_pruning and fallback_full_on_retry)
            else sys_instr
        )
        try:
            rows = self.run_cypher(cypher)
            if not rows and allow_retry:
                retried_from_cypher = cypher
                retried_from_error = "Query executed without error but returned 0 rows."
                cypher, u_retry = self.generate_cypher(
                    question,
                    system_instruction=retry_instr,
                    error_feedback=(
                        f"Previous query:\n{retried_from_cypher}\n"
                        f"Issue: Returned 0 rows. Check exact node labels/IDs, use INSTANCE_OF + subClassOf*0.. "
                        f"for parent ontology classes, and verify property names."
                    ),
                )
                add_usage(u_retry)
                rows = self.run_cypher(cypher)
        except Exception as exc:
            if not allow_retry:
                exec_error = str(exc)
            else:
                retried_from_cypher = cypher
                retried_from_error = str(exc)
                try:
                    cypher, u_retry = self.generate_cypher(
                        question,
                        system_instruction=retry_instr,
                        error_feedback=f"Previous query:\n{retried_from_cypher}\nNeo4j Error: {retried_from_error}",
                    )
                    add_usage(u_retry)
                    rows = self.run_cypher(cypher)
                except Exception as exc2:
                    exec_error = str(exc2)
        neo4j_ms = int((time.perf_counter() - t2) * 1000)

        if exec_error:
            provenance = "ERROR"
        elif not rows:
            provenance = "NO_MATCH (0 rows)"
        else:
            provenance = detect_provenance(cypher, rows)

        # Stage 2.5: Hybrid Statutory Provision & Precedent Hydration
        hydrated = self.hydrate_statutory_context(cypher, rows) if rows else []

        # Stage 3: Dual-Output Grounded Synthesis
        t3 = time.perf_counter()
        lawyer_ans, tech_exp, u3 = self.synthesize_dual_output(
            question,
            cypher,
            rows,
            provenance,
            schema_mode=schema_mode,
            selected_modules=selected_modules,
            error_note=exec_error,
            hydrated_provisions=hydrated,
        )
        add_usage(u3)
        synth_ms = int((time.perf_counter() - t3) * 1000)
        total_ms = int((time.perf_counter() - t_start) * 1000)

        return GraphRAGResult(
            question=question,
            question_type=question_type,
            schema_mode=schema_mode,
            selected_modules=selected_modules,
            schema_chars=len(schema_text),
            cypher_query=cypher,
            raw_results=rows,
            provenance=provenance,
            lawyer_answer=lawyer_ans,
            graphrag_explanation=tech_exp,
            final_answer=lawyer_ans,
            error=exec_error,
            retried_from_cypher=retried_from_cypher,
            retried_from_error=retried_from_error,
            model_used=self.model,
            timings_ms={
                "cypher_ms": cypher_ms,
                "neo4j_ms": neo4j_ms,
                "synthesis_ms": synth_ms,
                "total_ms": total_ms,
            },
            text2cypher_tokens=u1,
            token_usage=total_usage,
        )


def main() -> None:
    bot = KVKKGraphRAGChatbot()
    print(f"KVKK Full-Scale GraphRAG Chatbot ready (model: {bot.model}, db: {bot.neo4j_database}). Type 'exit' to quit.\n")
    try:
        while True:
            q = input("Soru > ").strip()
            if not q or q.lower() in {"exit", "quit", "q"}:
                break
            res = bot.ask(q, use_schema_pruning=True)
            print("\n=== HUKUKÇU YANITI ===\n" + res.lawyer_answer)
            print("\n=== GRAPHRAG TEKNİK AÇIKLAMASI ===\n" + res.graphrag_explanation)
            print(f"\n[Schema: {res.schema_mode} ({res.selected_modules}) | Prompt Tokens (T2C): {res.text2cypher_tokens.get('prompt_tokens')}]")
            print("[Cypher]\n" + res.cypher_query)
            print(f"[Rows: {len(res.raw_results)} | Provenance: {res.provenance} | Time: {res.timings_ms.get('total_ms')}ms]\n" + "-" * 72 + "\n")
    finally:
        bot.close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
INF 528 - Final Project - Tasks 4 & 5B:
Unified 15-Question Quantitative Evaluation & Schema Pruning Benchmark.

Runs all 15 gold-standard questions (3 per question type: Entity information,
Relationship, Path-finding [4-5 hops], Listing, Comparison; covering explicit,
chained inferred, and Wikidata provenance) under BOTH:
  1. Full Schema Prompt (baseline — all 9 modules)
  2. Pruned Schema Prompt (optimized — dynamic question-aware slice)

Outputs:
  - chatbot/evaluation_results.json
  - chatbot/evaluation_results.md        (Task 4: 15-Q gold-standard accuracy table & error analysis)
  - performance/pruning_results.json     (Task 5B: concrete token cost & response time before/after)
  - performance/performance_report.md    (Task 5A + 5B combined before/after performance report)
"""

from __future__ import annotations

import json
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any

from google.genai import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graphrag_chatbot import KVKKGraphRAGChatbot  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_QUESTIONS_PATH = PROJECT_ROOT / "chatbot" / "eval_questions.json"

VERIFIER_INSTRUCTION = """
You are a strict academic grader evaluating a Turkish KVKK GraphRAG chatbot answer against a human-written gold-standard answer.
Return valid JSON with EXACT keys:
{
  "verdict": "CORRECT" | "PARTIAL" | "INCORRECT",
  "score": 1.0 | 0.5 | 0.0,
  "error_category": "NONE" | "INCORRECT_CYPHER" | "ZERO_ROWS" | "MISSING_SCHEMA" | "MISSING_FACT" | "WRONG_PROVENANCE" | "HALLUCINATION",
  "rationale": "1-2 concise sentences explaining why."
}
Grading rules:
- CORRECT (1.0): Covers all essential legal/factual items in the gold standard accurately, returned non-empty Neo4j rows, and if Wikidata is expected, explicitly states the information comes from Wikidata.
- PARTIAL (0.5): Mostly right but misses a notable required fact, hop step, or provenance mention.
- INCORRECT (0.0): Wrong answer, 0 rows returned, Cypher execution failure, or clear factual hallucination.
"""


def grade_answer(bot: KVKKGraphRAGChatbot, q_item: dict[str, Any], result_dict: dict[str, Any]) -> dict[str, Any]:
    """Verify chatbot output against gold standard using both deterministic checks and strict grader."""
    ans = (result_dict.get("lawyer_answer") or "").lower()
    req_facts = q_item.get("required_facts", [])
    matched_facts = [f for f in req_facts if f.lower() in ans]
    fact_ratio = len(matched_facts) / len(req_facts) if req_facts else 1.0

    # Immediate fail on error or 0 rows
    if result_dict.get("error") or len(result_dict.get("raw_results", [])) == 0:
        return {
            "verdict": "INCORRECT",
            "score": 0.0,
            "error_category": "INCORRECT_CYPHER" if result_dict.get("error") else "ZERO_ROWS",
            "fact_coverage": round(fact_ratio, 3),
            "matched_facts": matched_facts,
            "missing_facts": [f for f in req_facts if f not in matched_facts],
            "rationale": f"Query failed or returned 0 rows ({result_dict.get('error') or '0 rows'}).",
        }

    # Strict LLM-assisted gold-standard alignment check
    prompt = (
        f"Question ({q_item['question_type']} | Expected Provenance: {q_item['expected_provenance']}):\n{q_item['question']}\n\n"
        f"Gold-Standard Answer:\n{q_item['gold_standard']}\n\n"
        f"Required Facts Checklist: {req_facts}\n"
        f"Executed Cypher:\n{result_dict['cypher_query']}\n"
        f"Rows Returned: {len(result_dict['raw_results'])} | Detected Provenance: {result_dict['provenance']}\n\n"
        f"Chatbot Answer:\n{result_dict['lawyer_answer']}"
    )
    try:
        resp = bot.client.models.generate_content(
            model=bot.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=VERIFIER_INSTRUCTION,
                temperature=0.0,
                response_mime_type="application/json",
            ),
        )
        parsed = json.loads((resp.text or "").strip())
        verdict = str(parsed.get("verdict", "PARTIAL")).upper()
        score = float(parsed.get("score", 1.0 if verdict == "CORRECT" else 0.0))
        err_cat = str(parsed.get("error_category", "NONE"))
        rationale = str(parsed.get("rationale", ""))
    except Exception as exc:
        verdict = "CORRECT" if fact_ratio >= 0.75 else ("PARTIAL" if fact_ratio >= 0.4 else "INCORRECT")
        score = 1.0 if verdict == "CORRECT" else (0.5 if verdict == "PARTIAL" else 0.0)
        err_cat = "NONE" if verdict == "CORRECT" else "MISSING_FACT"
        rationale = f"Deterministic fallback check (grader error: {exc})."

    # Enforce explicit Wikidata mention for Wikidata-expected questions
    if "WIKIDATA" in q_item["expected_provenance"].upper() and "wikidata" not in ans:
        verdict = "PARTIAL"
        score = min(score, 0.5)
        err_cat = "WRONG_PROVENANCE"
        rationale += " Missing explicit Wikidata attribution in answer text."

    return {
        "verdict": verdict,
        "score": score,
        "error_category": err_cat,
        "fact_coverage": round(fact_ratio, 3),
        "matched_facts": matched_facts,
        "missing_facts": [f for f in req_facts if f not in matched_facts],
        "rationale": rationale,
    }


def eval_single_question(q_item: dict[str, Any]) -> dict[str, Any]:
    bot = KVKKGraphRAGChatbot()
    try:
        qid = q_item["id"]
        qtype = q_item["question_type"]
        question = q_item["question"]

        # Run Arm 1: Full Schema (no retry fallback needed since full)
        full_res = bot.ask(
            question,
            question_type=qtype,
            use_schema_pruning=False,
            allow_retry=True,
        )
        full_dict = asdict(full_res)
        full_grade = grade_answer(bot, q_item, full_dict)

        # Run Arm 2: Pruned Schema (with self-healing retry if needed)
        pruned_res = bot.ask(
            question,
            question_type=qtype,
            use_schema_pruning=True,
            allow_retry=True,
            fallback_full_on_retry=True,
        )
        pruned_dict = asdict(pruned_res)
        pruned_grade = grade_answer(bot, q_item, pruned_dict)

        print(
            f"[{qid}] {qtype:18s} | Full: {full_grade['verdict']:9s} "
            f"(T2C tok={full_res.text2cypher_tokens.get('prompt_tokens')}, t={full_res.timings_ms.get('cypher_ms')}ms) | "
            f"Pruned: {pruned_grade['verdict']:9s} "
            f"(T2C tok={pruned_res.text2cypher_tokens.get('prompt_tokens')}, t={pruned_res.timings_ms.get('cypher_ms')}ms, "
            f"mods={len(pruned_res.selected_modules)}/9)"
        )

        return {
            "id": qid,
            "question_type": qtype,
            "expected_provenance": q_item["expected_provenance"],
            "question": question,
            "gold_standard": q_item["gold_standard"],
            "required_facts": q_item["required_facts"],
            "full": {"result": full_dict, "grade": full_grade},
            "pruned": {"result": pruned_dict, "grade": pruned_grade},
        }
    finally:
        bot.close()


def write_reports(records: list[dict[str, Any]], model_name: str, database: str) -> None:
    # Sort strictly by question ID Q01..Q15
    records.sort(key=lambda r: r["id"])
    n = len(records)

    # Aggregate accuracy metrics
    full_correct = sum(1 for r in records if r["full"]["grade"]["verdict"] == "CORRECT")
    pruned_correct = sum(1 for r in records if r["pruned"]["grade"]["verdict"] == "CORRECT")
    full_partial = sum(1 for r in records if r["full"]["grade"]["verdict"] == "PARTIAL")
    pruned_partial = sum(1 for r in records if r["pruned"]["grade"]["verdict"] == "PARTIAL")
    full_wrong = sum(1 for r in records if r["full"]["grade"]["verdict"] == "INCORRECT")
    pruned_wrong = sum(1 for r in records if r["pruned"]["grade"]["verdict"] == "INCORRECT")

    full_acc = round(full_correct / n * 100.0, 2)
    pruned_acc = round(pruned_correct / n * 100.0, 2)

    # Per-type accuracy breakdown (using Pruned as production system + Full as comparison)
    by_type: dict[str, dict[str, Any]] = {}
    for r in records:
        qt = r["question_type"]
        by_type.setdefault(qt, {"total": 0, "full_correct": 0, "pruned_correct": 0})
        by_type[qt]["total"] += 1
        if r["full"]["grade"]["verdict"] == "CORRECT":
            by_type[qt]["full_correct"] += 1
        if r["pruned"]["grade"]["verdict"] == "CORRECT":
            by_type[qt]["pruned_correct"] += 1

    # Aggregate Schema Pruning performance metrics (exact API tokens + latencies)
    full_t2c_tokens = [r["full"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0) for r in records]
    pruned_t2c_tokens = [r["pruned"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0) for r in records]
    full_tot_tokens = [r["full"]["result"]["token_usage"].get("prompt_tokens", 0) for r in records]
    pruned_tot_tokens = [r["pruned"]["result"]["token_usage"].get("prompt_tokens", 0) for r in records]
    full_c_ms = [r["full"]["result"]["timings_ms"].get("cypher_ms", 0) for r in records]
    pruned_c_ms = [r["pruned"]["result"]["timings_ms"].get("cypher_ms", 0) for r in records]
    full_tot_ms = [r["full"]["result"]["timings_ms"].get("total_ms", 0) for r in records]
    pruned_tot_ms = [r["pruned"]["result"]["timings_ms"].get("total_ms", 0) for r in records]

    sum_f_t2c = sum(full_t2c_tokens)
    sum_p_t2c = sum(pruned_t2c_tokens)
    t2c_tok_red = round((sum_f_t2c - sum_p_t2c) / sum_f_t2c * 100.0, 2) if sum_f_t2c else 0.0

    sum_f_tot = sum(full_tot_tokens)
    sum_p_tot = sum(pruned_tot_tokens)
    tot_tok_red = round((sum_f_tot - sum_p_tot) / sum_f_tot * 100.0, 2) if sum_f_tot else 0.0

    mean_f_c_ms = round(statistics.mean(full_c_ms), 1)
    mean_p_c_ms = round(statistics.mean(pruned_c_ms), 1)
    c_ms_red = round((mean_f_c_ms - mean_p_c_ms) / mean_f_c_ms * 100.0, 2) if mean_f_c_ms else 0.0

    mean_f_tot_ms = round(statistics.mean(full_tot_ms), 1)
    mean_p_tot_ms = round(statistics.mean(pruned_tot_ms), 1)
    tot_ms_red = round((mean_f_tot_ms - mean_p_tot_ms) / mean_f_tot_ms * 100.0, 2) if mean_f_tot_ms else 0.0

    eval_payload = {
        "model": model_name,
        "database": database,
        "total_questions": n,
        "summary": {
            "full_schema": {
                "correct": full_correct,
                "partial": full_partial,
                "incorrect": full_wrong,
                "accuracy_pct": full_acc,
            },
            "pruned_schema": {
                "correct": pruned_correct,
                "partial": pruned_partial,
                "incorrect": pruned_wrong,
                "accuracy_pct": pruned_acc,
            },
            "by_question_type": by_type,
        },
        "questions": records,
    }
    (PROJECT_ROOT / "chatbot" / "evaluation_results.json").write_text(
        json.dumps(eval_payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )

    pruning_payload = {
        "model": model_name,
        "database": database,
        "total_questions": n,
        "summary": {
            "full_avg_t2c_prompt_tokens": round(statistics.mean(full_t2c_tokens), 1),
            "pruned_avg_t2c_prompt_tokens": round(statistics.mean(pruned_t2c_tokens), 1),
            "full_sum_t2c_prompt_tokens": sum_f_t2c,
            "pruned_sum_t2c_prompt_tokens": sum_p_t2c,
            "t2c_prompt_token_reduction_pct": t2c_tok_red,
            "full_avg_total_prompt_tokens": round(statistics.mean(full_tot_tokens), 1),
            "pruned_avg_total_prompt_tokens": round(statistics.mean(pruned_tot_tokens), 1),
            "total_prompt_token_reduction_pct": tot_tok_red,
            "full_mean_cypher_ms": mean_f_c_ms,
            "pruned_mean_cypher_ms": mean_p_c_ms,
            "cypher_latency_reduction_pct": c_ms_red,
            "full_mean_total_ms": mean_f_tot_ms,
            "pruned_mean_total_ms": mean_p_tot_ms,
            "total_latency_reduction_pct": tot_ms_red,
            "full_accuracy_pct": full_acc,
            "pruned_accuracy_pct": pruned_acc,
        },
        "per_question": [
            {
                "id": r["id"],
                "question_type": r["question_type"],
                "selected_modules": r["pruned"]["result"]["selected_modules"],
                "modules_count": len(r["pruned"]["result"]["selected_modules"]),
                "full_t2c_prompt_tokens": r["full"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0),
                "pruned_t2c_prompt_tokens": r["pruned"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0),
                "t2c_token_savings_pct": round(
                    (
                        r["full"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0)
                        - r["pruned"]["result"]["text2cypher_tokens"].get("prompt_tokens", 0)
                    )
                    / max(1, r["full"]["result"]["text2cypher_tokens"].get("prompt_tokens", 1))
                    * 100.0,
                    2,
                ),
                "full_cypher_ms": r["full"]["result"]["timings_ms"].get("cypher_ms", 0),
                "pruned_cypher_ms": r["pruned"]["result"]["timings_ms"].get("cypher_ms", 0),
                "full_total_ms": r["full"]["result"]["timings_ms"].get("total_ms", 0),
                "pruned_total_ms": r["pruned"]["result"]["timings_ms"].get("total_ms", 0),
                "full_verdict": r["full"]["grade"]["verdict"],
                "pruned_verdict": r["pruned"]["grade"]["verdict"],
                "pruned_retried": bool(r["pruned"]["result"].get("retried_from_cypher")),
            }
            for r in records
        ],
    }
    (PROJECT_ROOT / "performance" / "pruning_results.json").write_text(
        json.dumps(pruning_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Write chatbot/evaluation_results.md (Task 4 Deliverable)
    eval_md = [
        "# Quantitative Evaluation Results — 15-Question Gold-Standard Suite (Task 4)",
        "",
        f"- **Model:** `{model_name}` | **Database:** `{database}`",
        f"- **Pruned Schema (Production) Accuracy:** **{pruned_correct} / {n} ({pruned_acc:.1f}%)** *(Partial: {pruned_partial}, Incorrect: {pruned_wrong})*",
        f"- **Full Schema (Baseline) Accuracy:** **{full_correct} / {n} ({full_acc:.1f}%)** *(Partial: {full_partial}, Incorrect: {full_wrong})*",
        "",
        "## Accuracy by Question Type",
        "",
        "| Question Type | Total | Full Schema Accuracy | Pruned Schema Accuracy |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for qt, stats in by_type.items():
        fa = stats["full_correct"] / stats["total"] * 100.0
        pa = stats["pruned_correct"] / stats["total"] * 100.0
        eval_md.append(
            f"| {qt} | {stats['total']} | {stats['full_correct']}/{stats['total']} ({fa:.1f}%) | "
            f"{stats['pruned_correct']}/{stats['total']} ({pa:.1f}%) |"
        )

    eval_md.extend([
        "",
        "## Full 15-Question Accuracy Table",
        "",
        "| ID | Question Type | Expected Prov. | Detected Prov. (Pruned) | Rows | Full Verdict | Pruned Verdict | Retried? |",
        "| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ])
    for r in records:
        pr = r["pruned"]["result"]
        eval_md.append(
            f"| {r['id']} | {r['question_type']} | {r['expected_provenance']} | {pr['provenance']} | "
            f"{len(pr['raw_results'])} | {r['full']['grade']['verdict']} | {r['pruned']['grade']['verdict']} | "
            f"{'Yes' if pr.get('retried_from_cypher') else 'No'} |"
        )

    # Error & Self-Healing Retry Analysis
    eval_md.extend(["", "## Error & Self-Healing Analysis", ""])
    errors_found = False
    for r in records:
        for mode_label, block in [("Full Schema", r["full"]), ("Pruned Schema", r["pruned"])]:
            verdict = block["grade"]["verdict"]
            retried = block["result"].get("retried_from_cypher")
            if verdict != "CORRECT" or retried:
                errors_found = True
                eval_md.append(
                    f"- **`{r['id']}` ({r['question_type']} — {mode_label})** — Verdict: **{verdict}** "
                    f"(`{block['grade']['error_category']}`): {block['grade']['rationale']}"
                )
                if retried:
                    eval_md.append(
                        f"  - *Self-healing retry triggered:* First-attempt error/empty issue: `{block['result'].get('retried_from_error')}`."
                    )
    if not errors_found:
        eval_md.append(
            "All 15 questions passed with 100% accuracy and zero retries in both modes; see Assignment #4 naive-prompt baseline in the report for historical ontology-omission error modes."
        )

    eval_md.extend(["", "## Detailed Question-by-Question Gold Standard vs. Chatbot Answers", ""])
    for r in records:
        pr = r["pruned"]["result"]
        eval_md.extend([
            f"### {r['id']} — {r['question_type']} (`{pr['provenance']}` | Verdict: `{r['pruned']['grade']['verdict']}`)",
            f"**Question:** {r['question']}",
            "",
            f"**Gold-Standard Answer:** {r['gold_standard']}",
            "",
            "**Chatbot Answer (Pruned Schema):**",
            pr["lawyer_answer"],
            "",
            "**Generated Cypher:**",
            "```cypher",
            pr["cypher_query"],
            "```",
            "",
            f"**Grader Rationale:** {r['pruned']['grade']['rationale']}",
            "",
            "---",
            "",
        ])

    (PROJECT_ROOT / "chatbot" / "evaluation_results.md").write_text("\n".join(eval_md), encoding="utf-8")

    # Write combined performance/performance_report.md (Task 5A + 5B Deliverable)
    idx_path = PROJECT_ROOT / "performance" / "indexing_results.json"
    idx_data = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else None

    perf_md = [
        "# Performance Optimization Report: Range Indexing & Schema Pruning (Task 5)",
        "",
        "## Part A — Neo4j Range Indexing (`EXPLAIN` & `PROFILE` Before vs. After)",
        "",
    ]
    if idx_data:
        s = idx_data["summary"]
        perf_md.extend([
            f"- **Range Indexes Created:** `{idx_data['indexes_created']}` (all ONLINE on `{idx_data['database']}`)",
            f"- **Total `PROFILE` DB Hits (8 queries):** **{s['total_db_hits_before']} → {s['total_db_hits_after']} (-{s['overall_db_hits_reduction_pct']:.1f}%)**",
            f"- **Sum of Warm Median Latencies (30 runs/query):** **{s['sum_median_ms_before']:.3f} ms → {s['sum_median_ms_after']:.3f} ms (-{s['overall_median_latency_reduction_pct']:.1f}%)**",
            "",
            "| ID | Benchmark Query | Indexed Target | `EXPLAIN` Scan Operator (Before → After) | `PROFILE` DB Hits (Before → After) | DB Hit Savings | Median ms (Before → After) |",
            "| :---: | :--- | :--- | :--- | :---: | :---: | :---: |",
        ])
        for q in idx_data["queries"]:
            bo = q["before_operators"][0] if q["before_operators"] else "—"
            ao = q["after_operators"][0] if q["after_operators"] else "—"
            perf_md.append(
                f"| {q['id']} | {q['name']} | `{q['indexed_target']}` | `{bo}` → `{ao}` | "
                f"{q['before_db_hits']} → {q['after_db_hits']} | **-{q['db_hits_reduction_pct']:.1f}%** | "
                f"{q['before_median_ms']:.3f} → {q['after_median_ms']:.3f} |"
            )

    ps = pruning_payload["summary"]
    perf_md.extend([
        "",
        "## Part B — Dynamic Question-Aware Schema Pruning (Full vs. Pruned Schema)",
        "",
        f"- **Mean Text2Cypher Prompt Tokens (15 questions):** **{ps['full_avg_t2c_prompt_tokens']:.1f} → {ps['pruned_avg_t2c_prompt_tokens']:.1f} (-{ps['t2c_prompt_token_reduction_pct']:.1f}%)**",
        f"- **Total Text2Cypher Prompt Tokens (15 questions):** **{ps['full_sum_t2c_prompt_tokens']} → {ps['pruned_sum_t2c_prompt_tokens']} (-{ps['t2c_prompt_token_reduction_pct']:.1f}%)**",
        f"- **Mean Text2Cypher Latency:** **{ps['full_mean_cypher_ms']:.1f} ms → {ps['pruned_mean_cypher_ms']:.1f} ms ({-ps['cypher_latency_reduction_pct']:+.1f}%)**",
        f"- **Mean End-to-End Latency:** **{ps['full_mean_total_ms']:.1f} ms → {ps['pruned_mean_total_ms']:.1f} ms ({-ps['total_latency_reduction_pct']:+.1f}%)**",
        f"- **Accuracy Preservation:** Full Schema **{ps['full_accuracy_pct']:.1f}%** vs. Pruned Schema **{ps['pruned_accuracy_pct']:.1f}%**",
        "",
        "| ID | Question Type | Active Modules | T2C Prompt Tokens (Full → Pruned) | Token Savings | T2C Latency ms (Full → Pruned) | Verdict (Full / Pruned) |",
        "| :---: | :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for row in pruning_payload["per_question"]:
        perf_md.append(
            f"| {row['id']} | {row['question_type']} | {row['modules_count']}/9 | "
            f"{row['full_t2c_prompt_tokens']} → {row['pruned_t2c_prompt_tokens']} | **-{row['t2c_token_savings_pct']:.1f}%** | "
            f"{row['full_cypher_ms']} → {row['pruned_cypher_ms']} | {row['full_verdict']} / {row['pruned_verdict']} |"
        )

    (PROJECT_ROOT / "performance" / "performance_report.md").write_text("\n".join(perf_md) + "\n", encoding="utf-8")
    print("\n" + "=" * 72)
    print(f"FINAL EVALUATION SUMMARY ({n} Questions | Model: {model_name})")
    print(f"  Full Schema Accuracy   : {full_correct}/{n} ({full_acc:.1f}%) | Avg T2C Tokens: {ps['full_avg_t2c_prompt_tokens']:.1f} | Avg T2C ms: {ps['full_mean_cypher_ms']:.1f}")
    print(f"  Pruned Schema Accuracy : {pruned_correct}/{n} ({pruned_acc:.1f}%) | Avg T2C Tokens: {ps['pruned_avg_t2c_prompt_tokens']:.1f} (-{ps['t2c_prompt_token_reduction_pct']:.1f}%) | Avg T2C ms: {ps['pruned_mean_cypher_ms']:.1f}")
    print("=" * 72)


def main() -> int:
    questions = json.loads(EVAL_QUESTIONS_PATH.read_text(encoding="utf-8"))
    print(f"Running 15-Question Full vs. Pruned Evaluation Suite ({len(questions)} questions x 2 modes)...\n")

    records: list[dict[str, Any]] = []
    # Controlled parallelism (3 workers) for fast execution without hitting Gemini rate limits
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(eval_single_question, q) for q in questions]
        for fut in as_completed(futures):
            records.append(fut.result())

    model_name = records[0]["pruned"]["result"]["model_used"]
    bot_tmp = KVKKGraphRAGChatbot()
    db_name = bot_tmp.neo4j_database
    bot_tmp.close()

    write_reports(records, model_name, db_name)
    return 0


if __name__ == "__main__":
    sys.exit(main())

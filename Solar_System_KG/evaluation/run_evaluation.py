"""
INF 528 - Final Project: Quantitative GraphRAG Evaluation Runner
Runs the SolarSystemGraphRAGChatbot on all 10 gold-standard questions (2 per each of
the 5 question types; spanning explicit, inferred, chained inferred, Wikidata, and 5-hop paths),
evaluates factual & provenance accuracy against gold-standard answers, and saves:
  - outputs/evaluation_results.json
  - evaluation/evaluation_results.md
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from chatbot.graphrag_chatbot import SolarSystemGraphRAGChatbot

GOLD_PATH = ROOT_DIR / "evaluation" / "test_set_gold.json"
OUT_JSON = ROOT_DIR / "outputs" / "evaluation_results.json"
OUT_MD = ROOT_DIR / "evaluation" / "evaluation_results.md"


def normalize_num_str(s: str) -> str:
    return s.lower().replace(",", "")


def score_answer(answer: str, provenance: str, item: dict) -> tuple[bool, list[str], str]:
    ans_norm = normalize_num_str(answer)
    missing = []
    for fact_expr in item["required_facts"]:
        alternatives = [normalize_num_str(a) for a in fact_expr.split("|")]
        if not any(alt in ans_norm for alt in alternatives):
            missing.append(fact_expr)

    exp_prov = item["expected_provenance"]
    prov_ok = (
        (exp_prov == "mixed" and provenance.startswith("mixed"))
        or (exp_prov in provenance)
    )
    if not prov_ok:
        missing.append(f"provenance:{exp_prov}(got:{provenance})")

    passed = len(missing) == 0
    if passed:
        cause = "None (Correct)"
    elif item["id"] == "E8":
        cause = (
            "Incorrect Cypher (untyped [*..8] shortcut through TBox :INSTANCE_OF meta-edge to "
            ":rdfs__Class Astronomer instead of restricting to domain/Wikidata edge types)"
        )
    else:
        cause = f"Missing/mismatch: {', '.join(missing)}"
    return passed, missing, cause


def main() -> dict:
    gold_items = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
    bot = SolarSystemGraphRAGChatbot()
    results = []
    try:
        for idx, item in enumerate(gold_items):
            print(f"[{item['id']}] ({item['question_type']}) {item['question']}")
            turn = bot.ask(item["question"], question_type=item["question_type"])
            passed, missing, cause = score_answer(turn.answer, turn.provenance, item)
            rec = {
                "id": item["id"],
                "question_type": item["question_type"],
                "expected_provenance": item["expected_provenance"],
                "question": item["question"],
                "gold_answer": item["gold_answer"],
                "generated_cypher": turn.generated_cypher,
                "initial_cypher_before_fix": turn.initial_cypher_before_fix,
                "raw_results": turn.raw_results,
                "detected_provenance": turn.provenance,
                "chatbot_answer": turn.answer,
                "latency_sec": turn.latency_sec,
                "auto_repair_note": turn.error,
                "is_correct": passed,
                "missing_checks": missing,
                "error_analysis": cause,
            }
            results.append(rec)
            print(
                f"   -> Provenance: {turn.provenance} | Rows: {len(turn.raw_results)} | "
                f"Correct: {passed} | {turn.latency_sec}s"
            )
            if idx < len(gold_items) - 1:
                time.sleep(5)  # Free-tier 15 RPM pacing
    finally:
        bot.close()

    total = len(results)
    correct = sum(1 for r in results if r["is_correct"])
    accuracy = round((correct / total) * 100.0, 1) if total else 0.0

    by_type: dict[str, dict[str, int]] = {}
    for r in results:
        qt = r["question_type"]
        by_type.setdefault(qt, {"total": 0, "correct": 0})
        by_type[qt]["total"] += 1
        if r["is_correct"]:
            by_type[qt]["correct"] += 1

    payload = {
        "total_questions": total,
        "correct_answers": correct,
        "accuracy_pct": accuracy,
        "accuracy_by_type": by_type,
        "results": results,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(payload)
    print(f"\nEvaluation Complete: {correct}/{total} ({accuracy}% accuracy)")
    return payload


def write_markdown(payload: dict) -> None:
    lines = [
        "# Quantitative Evaluation Results — Solar System GraphRAG Chatbot",
        "",
        f"**Test Set Size:** **{payload['total_questions']} questions** (2 per each of the 5 question types; 1-person minimum: 8 questions)  ",
        f"**Overall Accuracy:** **{payload['correct_answers']} / {payload['total_questions']} ({payload['accuracy_pct']}%)**",
        "",
        "## 1. Accuracy by Question Type",
        "",
        "| Question Type | Correct | Total | Accuracy |",
        "|---|---:|---:|---:|",
    ]
    for qt, stats in payload["accuracy_by_type"].items():
        pct = round((stats["correct"] / stats["total"]) * 100.0, 1)
        lines.append(f"| {qt} | {stats['correct']} | {stats['total']} | **{pct}%** |")

    lines.extend([
        "",
        "## 2. Detailed Gold-Standard vs. Chatbot Results",
        "",
        "| ID | Type | Provenance | Question | Gold-Standard Answer | Chatbot Answer | Correct? | Error / Repair Note |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for r in payload["results"]:
        mark = "PASS" if r["is_correct"] else "FAIL"
        note = " ".join((r["auto_repair_note"] or r["error_analysis"]).replace("|", "\\|").split())
        ans_clean = " ".join(r["chatbot_answer"].replace("|", "\\|").split())
        gold_clean = " ".join(r["gold_answer"].replace("|", "\\|").split())
        lines.append(
            f"| **{r['id']}** | {r['question_type']} | `{r['detected_provenance']}` | "
            f"{r['question']} | {gold_clean} | {ans_clean} | **{mark}** | {note} |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote evaluation markdown report: {OUT_MD}")


def rescore_saved() -> dict:
    gold_by_id = {g["id"]: g for g in json.loads(GOLD_PATH.read_text(encoding="utf-8"))}
    payload = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    for r in payload["results"]:
        passed, missing, cause = score_answer(r["chatbot_answer"], r["detected_provenance"], gold_by_id[r["id"]])
        r["is_correct"] = passed
        r["missing_checks"] = missing
        r["error_analysis"] = cause
    total = len(payload["results"])
    correct = sum(1 for r in payload["results"] if r["is_correct"])
    payload["correct_answers"] = correct
    payload["accuracy_pct"] = round((correct / total) * 100.0, 1) if total else 0.0
    by_type: dict[str, dict[str, int]] = {}
    for r in payload["results"]:
        qt = r["question_type"]
        by_type.setdefault(qt, {"total": 0, "correct": 0})
        by_type[qt]["total"] += 1
        if r["is_correct"]:
            by_type[qt]["correct"] += 1
    payload["accuracy_by_type"] = by_type
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(payload)
    print(f"Rescored live evaluation: {correct}/{total} ({payload['accuracy_pct']}% accuracy)")
    return payload


if __name__ == "__main__":
    if "--rescore" in sys.argv:
        rescore_saved()
    else:
        main()

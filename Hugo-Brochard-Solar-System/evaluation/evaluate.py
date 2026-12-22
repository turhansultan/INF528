"""INF 528. Run the unchanged SolarFinal chatbot and review its responses offline."""

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
GOLD = ROOT / "gold_answers.json"
LOG = ROOT / "results.jsonl"
MARKS = ROOT / "grades.jsonl"


def cases():
    items = json.loads(GOLD.read_text(encoding="utf-8"))
    for item in items:
        for key in ("id", "question", "type", "gold_answer", "source"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"Missing {key} in gold_answers.json.")
        if item["source"] not in ("explicit", "inferred"):
            raise ValueError("Expected explicit or inferred as the reference source.")
    for key in ("question", "id"):
        if len({i[key].strip().casefold() for i in items}) != len(items):
            raise ValueError(f"Duplicate {key} in gold_answers.json.")
    if sorted(Counter(i["type"] for i in items).values()) != [3] * 5:
        raise ValueError("This test set expects three questions for each of five categories.")
    return items


def read_log(path):
    if not path.exists():
        return []
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def save(path, row):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def reference(item):
    return {
        "id": item["id"],
        "type": item["type"],
        "question": item["question"],
        "gold_answer": item["gold_answer"],
        "expected_source": item["source"],
    }


def run_question(bot, driver, question):
    """Record partial traces on failure without changing prompts, responses or queries."""
    generate, fetch = bot.generate, bot.fetch
    trace = {"model": bot.MODEL, "cypher_calls": [], "answer": "", "rows": [], "sources": []}
    start = perf_counter()

    def logged_generation(system, user, structured=False):
        raw, stats = generate(system, user, structured)
        if structured:
            trace["cypher_calls"].append({"output": raw, **stats})
        return raw, stats

    def logged_fetch(connection, statement, parameters=None):
        trace.update(cypher=statement, parameters=parameters)
        records = fetch(connection, statement, parameters)
        if len(records) <= bot.MAX_ROWS:
            trace["rows"], trace["sources"] = bot.evidence(records)
        return records

    with patch.object(bot, "generate", logged_generation), patch.object(bot, "fetch", logged_fetch):
        try:
            result = bot.ask(driver, question, trace=False)
            return {**result, "status": "answered" if result["rows"] else "no_evidence"}
        except (bot.AuthError, bot.ServiceUnavailable, bot.DriverError):
            raise
        except (
            bot.Neo4jError,
            RuntimeError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
        ) as exc:
            # Resume at the interrupted question if the local server is unavailable.
            if isinstance(exc, RuntimeError) and str(exc).startswith(
                ("Ollama did not", "Ollama HTTP")
            ):
                raise
            if isinstance(exc, bot.Neo4jError):
                reason = "Neo4j query error"
            elif str(exc).startswith("Query rejected"):
                reason = "Generated Cypher rejected after both attempts"
            elif str(exc).startswith(("Too many paths", "Evidence exceeds")):
                reason = "Retrieval limit exceeded"
            elif "cypher" in trace:
                reason = "Evidence or answer processing failed"
            else:
                reason = "Query generation failed"
            return {
                **trace,
                "status": "error",
                "error": reason,
                "error_type": type(exc).__name__,
                "total_ms": round(1000 * (perf_counter() - start)),
            }


def run(bot, tests, previous):
    if len(previous) == len(tests):
        print("All questions already logged. Use --grade to review results.jsonl.")
        return
    if any(r["model"] != bot.MODEL for r in previous):
        raise ValueError("The model changed. Resume with the original model.")
    if bot.MODEL not in {m["name"] for m in bot.api("tags")["models"]}:
        raise RuntimeError("Open Ollama and install the model with ollama pull " + bot.MODEL)
    with bot.connect() as driver:
        driver.verify_connectivity()
        bot.check_graph(driver)
        for idx, item in enumerate(tests[len(previous) :], len(previous) + 1):
            print(f"[{idx}/{len(tests)}] {item['id']}  {item['question']}", flush=True)
            stamp = datetime.now(timezone.utc).isoformat()
            response = run_question(bot, driver, item["question"])
            save(LOG, {**reference(item), "started_utc": stamp, **response})
            print("  ", response.get("error") or response["answer"], flush=True)
    print(f"Saved {len(tests)} trials to {LOG}. Accuracy is pending human review.")


def grade(rows):
    grades = read_log(MARKS)
    if len(grades) > len(rows) or any(
        (g["id"], g["started_utc"]) != (r["id"], r["started_utc"]) for g, r in zip(grades, rows)
    ):
        raise ValueError("grades.jsonl belongs to another run.")
    for r in rows[len(grades) :]:
        print("\n", r["id"], r["question"])
        print("Reference |", r["gold_answer"], "|", r["expected_source"])
        print("Chatbot   |", r.get("error") or r["answer"], "|", r["sources"])
        print("Cypher    |", r.get("cypher") or r["cypher_calls"], r.get("parameters", {}))
        print("Evidence  |", json.dumps(r["rows"], ensure_ascii=False))
        if r["status"] in ("error", "no_evidence"):
            mark = "0"
        else:
            mark = ""
            while mark not in ("0", "1"):
                mark = input("Correct and supported? 1 for yes, 0 for no > ").strip()
        cause = ""
        while mark == "0" and not cause:
            cause = input("Briefly explain the error > ").strip()
        entry = {
            "id": r["id"],
            "started_utc": r["started_utc"],
            "correct": int(mark),
            "cause": cause,
        }
        save(MARKS, entry)
        grades.append(entry)
    total = sum(g["correct"] for g in grades)
    print(f"Accuracy | {total}/{len(rows)} = {100 * total / len(rows):.2f}%")
    for category in dict.fromkeys(r["type"] for r in rows):
        scores = [g["correct"] for r, g in zip(rows, grades) if r["type"] == category]
        print(category, f"{sum(scores)}/{len(scores)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--preview", action="store_true", help="Read the questions and draft answers offline"
    )
    modes.add_argument("--grade", action="store_true", help="Manually grade a complete run offline")
    args = parser.parse_args()
    items = cases()
    if args.preview:
        for item in items:
            print(item["id"], item["question"], "\n   ", item["gold_answer"], "|", item["source"])
        return
    rows = read_log(LOG)
    if len(rows) > len(items) or any(
        any(r.get(k) != v for k, v in reference(c).items()) for c, r in zip(items, rows)
    ):
        raise ValueError(
            "The test set changed after the run began. Keep the original files together."
        )
    if args.grade:
        if len(rows) != len(items):
            raise ValueError("Complete the test run before grading.")
        grade(rows)
        return
    chatbot = ROOT.parent / "chatbot"
    if not (chatbot / "solar_chat.py").is_file():
        sys.exit("Place the evaluation folder next to the chatbot folder, then retry.")
    sys.path.insert(0, str(chatbot))
    import solar_chat as bot

    try:
        run(bot, items, rows)
    except bot.AuthError:
        sys.exit("Authentication failed. Check the database username and password.")
    except (bot.DriverError, bot.Neo4jError):
        sys.exit("Check your Neo4j connection and Aura status. Run the same command to resume.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nStopped. Run the same command to resume.")
    except json.JSONDecodeError as exc:
        sys.exit(f"Invalid JSON. Check the files before resuming ({exc}).")
    except (RuntimeError, ValueError, OSError) as exc:
        sys.exit(str(exc))

"""Fresh paired GPT trials. Archive runs are never consulted for scoring."""
import argparse
from datetime import datetime, timezone
import hashlib
import os
import json
from pathlib import Path
import re
from statistics import mean
from uuid import uuid4

from .chatbot import Chatbot, GPT, rel_items
from .db import ROOT, connect
from . import french, turkish

MODES = ("full", "pruned")
TESTSET = ROOT / "data/testset.json"


def save(file, data):
    tmp = file.with_suffix(".writing")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(file)


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def fingerprint():
    files = [TESTSET, ROOT / "cypher/export.cypher", ROOT / "src/chatbot.py", ROOT / "src/evaluate.py", ROOT / "src/turkish.py", ROOT / "src/french.py"]
    return hashlib.sha256(b"\0".join(f.read_bytes() for f in files)).hexdigest()


def localized_items(lang):
    items = read(TESTSET)
    if lang != "en":
        examples = {"tr": turkish.EXAMPLES, "fr": french.EXAMPLES}[lang]
        for item, (q, a) in zip(items, examples, strict=True):
            item.update(question=q, gold_answer=a)
    return items


def normalize(text, lang):
    """Map translated labels to canonical test terms. Keep the original response unchanged."""
    if lang == "fr":
        for alias, name in french.ALIASES.items():
            text = re.sub(r"\b" + re.escape(alias) + r"\b", name, text, flags=re.I)
        text = re.sub(r"\bsept\b", "7", text, flags=re.I)
        text = re.sub(r"\bun seul\b", "1", text, flags=re.I)
    if lang == "tr":
        for local, term in (("Karanlık Sanatlara Karşı Savunma", "Defence Against the Dark Arts"),
                            ("İksir", "Potions"), ("yedi", "7")):
            text = re.sub(r"\b" + re.escape(local) + r"\b", term, text, flags=re.I)
        text = re.sub(r"\bkuzen(?:ler)?(?:dir|dır)?\b", "cousin", text, flags=re.I)
    return text.lower()


def auto_check(item, record):
    """Conservative screening. The review command replaces this with human decisions."""
    if record["label"] == "Error":
        return False, "Cypher failed after one repair. " + record["errors"][-1]["reason"][:180]
    if not record["rows"]:
        return False, "The generated query returned no matching facts. Check names, directions and filters."
    if record["label"] != item["gold_provenance"]:
        return False, f"Evidence source mismatch. Expected {item['gold_provenance']}, got {record['label']}."
    answer = normalize(record["answer"].split("] ", 1)[-1], record.get("lang", "en"))
    answer = answer.replace("cousins", "cousin").replace("seven", "7")
    answer = re.sub(r"\bone\b", "1", answer)
    missing = [s for s in item["gold_items"] if not re.search(r"(?<!\w)" + re.escape(s.lower()) + r"(?!\w)", answer)]
    if missing:
        facts = json.dumps(record["rows"], ensure_ascii=False).lower()
        cause = "Answer omitted stored values" if all(s.lower() in facts for s in missing) else "Check retrieval or wording"
        return False, cause + " for " + ", ".join(missing) + "."
    if item["id"].startswith("P"):
        order = [answer.find(s.lower()) for s in item["gold_items"]]
        if order != sorted(order) or len(rel_items(record["rows"])) != len(order) + 1:
            return False, "Path length or node order differs from the reference."
    if "Wikidata" in record["label"] and "wikidata" not in answer:
        return False, "Missing explicit Wikidata credit."
    return True, ""


def new_run(driver, destination=None, model=None, progress=None, stop=None, language="en"):
    model = model or GPT()
    bot = Chatbot(driver, llm=model)
    items = localized_items(language)
    when = datetime.now(timezone.utc)
    run_id = when.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    folder = (destination or ROOT / "runs") / run_id
    folder.mkdir(parents=True, exist_ok=False)
    print(f"New run {folder}", flush=True)
    meta = {"run": run_id, "model": model.name, "service_tier": "flex", "language": language, "started_utc": when.isoformat(),
            "fingerprint": fingerprint(), "complete": False, "order": "Question order fixed. First mode alternates."}
    save(folder / "run.json", meta)
    outputs = {k: [] for k in MODES}
    for i, item in enumerate(items):
        for mode in MODES if i % 2 == 0 else reversed(MODES):
            if stop and stop.is_set():
                return folder
            record = bot.ask(item["question"], pruning=mode == "pruned", language=language)
            record["lang"] = language
            correct, note = auto_check(item, record)
            record.update(id=item["id"], type=item["type"], gold_answer=item["gold_answer"],
                          gold_provenance=item["gold_provenance"], auto_correct=correct, auto_note=note)
            outputs[mode].append(record)
            save(folder / f"{mode}.json", outputs[mode])
            if progress:
                progress(folder, mode, record)
            print(f"{item['id']} {mode:6} {record['wall_seconds']:.2f}s  {record['answer']}", flush=True)
    meta["observed_tiers"] = sorted({c["service_tier"] for records in outputs.values() for r in records for c in r["calls"]})
    meta["complete"] = True
    meta["finished_utc"] = datetime.now(timezone.utc).isoformat()
    save(folder / "run.json", meta)
    summarize(folder)
    return folder


def load_run(folder):
    meta = read(folder / "run.json")
    if not meta["complete"] or meta["fingerprint"] != fingerprint():
        raise ValueError("This run is incomplete or uses a different code, graph or question set.")
    outputs = {mode: read(folder / f"{mode}.json") for mode in MODES}
    for mode, rows in outputs.items():
        if [r["id"] for r in rows] != [x["id"] for x in read(TESTSET)] or any(
                r["model"] != meta["model"] or r["pruning"] != (mode == "pruned") for r in rows):
            raise ValueError("Run metadata is inconsistent.")
    return meta, outputs


def digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def review(folder):
    meta, outputs = load_run(folder)
    file = folder / "review.json"
    marks = read(file) if file.exists() else {}
    print("Check each answer against the question, evidence and gold answer. "
          "Require all requested facts, no false claims, correct source and correct path directions.")
    for mode, rows in outputs.items():
        for row in rows:
            key = f"{mode}-{row['id']}"
            if marks.get(key, {}).get("hash") == digest(row):
                continue
            print("\n", key, row["question"], "\nGold:", row["gold_answer"], "\nSource:", row["gold_provenance"],
                  "\nBot:", row["answer"], "\nCypher:", row.get("cypher"), "\nScreen:", row["auto_note"] or "pass")
            decision = ""
            while decision not in ("y", "n"):
                decision = input("Correct? y/n (r for rows) > ").strip().lower()
                if decision == "r":
                    print(json.dumps(row["rows"], indent=1, ensure_ascii=False))
            note = ""
            while decision == "n" and not note:
                note = input("Brief cause in English > ").strip()
            marks[key] = {"correct": decision == "y", "note": note, "hash": digest(row)}
            save(file, marks)
    summarize(folder, reviewed=True)


def safe(s):
    return str(s).replace("|", r"\|").replace("\n", " ").replace("<", "&lt;").replace(">", "&gt;")


def summarize(folder, reviewed=False):
    meta, outputs = load_run(folder)
    marks = read(folder / "review.json") if reviewed else {}
    state = "Human review" if reviewed else "Automatic screen only"
    summary = {"run": meta["run"], "model": meta["model"], "language": meta.get("language","en"),
               "observed_tiers": meta.get("observed_tiers", []), "grading": state, "modes": {}}
    lines = ["# Paired GPT evaluation", "", f"Run {meta['run']} · {meta['model']} · {summary['language']} · **{state}**", "",
             "One fresh trial per question per mode. Both modes use the same data, model and repair limit. "
             "The first mode alternates. Initial input includes the schema, instructions and question. "
             "Elapsed time includes generation, repairs, retrieval and the answer. Cached tokens are reported separately.", "",
             "The automatic screen checks expected terms, sources and path order. It can miss false claims or "
             "reject a valid paraphrase. Human review checks all requested facts, edge directions and attribution.", "",
             "| Schema | Correct / total | Accuracy | Mean first input | Mean first seconds | Mean elapsed seconds | Total input | Cached | Output |",
             "|---|---|---|---|---|---|---|---|---|"]
    detail = []
    for mode, rows in outputs.items():
        detail.extend(["", "## " + mode.title(), "", "| ID | Question | Gold | Answer | Pass | Error analysis |",
                       "|---|---|---|---|---|---|"])
        n = 0
        by_type = {}
        errors = []
        for row in rows:
            key = f"{mode}-{row['id']}"
            if reviewed:
                mark = marks[key]
                if mark["hash"] != digest(row) or (not mark["correct"] and not mark["note"].strip()):
                    raise ValueError(f"Stale or incomplete review for {key}")
                correct, note = mark["correct"], mark["note"]
            else:
                correct, note = row["auto_correct"], row["auto_note"]
            n += int(correct)
            category = row["type"].split(" (")[0]
            by_type[category] = by_type.get(category, 0) + int(correct)
            if not correct:
                errors.append(row["id"])
            detail.append("| " + " | ".join(map(safe, (row["id"], row["question"], row["gold_answer"],
                          row["answer"], "Yes" if correct else "No", note or "—"))) + " |")
        stats = dict(correct=n, total=len(rows), by_type=by_type, incorrect=errors,
                     accuracy_pct=round(100 * n / len(rows), 2),
                     first_input=round(mean(r["calls"][0]["prompt_tokens"] for r in rows), 2),
                     first_seconds=round(mean(r["calls"][0]["seconds"] for r in rows), 3),
                     elapsed=round(mean(r["wall_seconds"] for r in rows), 3),
                     tokens_in=sum(r["prompt_tokens_total"] for r in rows),
                     cached=sum(r["cached_tokens_total"] for r in rows),
                     tokens_out=sum(r["completion_tokens_total"] for r in rows),
                     requests=sum(len(r["calls"]) for r in rows),
                     repairs=sum(any(c["step"]=="repair" for c in r["calls"]) for r in rows))
        summary["modes"][mode] = stats
        lines.append(f"| {mode} | {n}/{len(rows)} | {stats['accuracy_pct']}% | {stats['first_input']} | "
                     f"{stats['first_seconds']} | {stats['elapsed']} | {stats['tokens_in']} | "
                     f"{stats['cached']} | {stats['tokens_out']} |")
    save(folder / "summary.json", summary)
    (folder / "evaluation.md").write_text("\n".join(lines + detail) + "\n", encoding="utf-8")
    print("\n".join(lines[-4:]))
    return summary


def main():
    parser = argparse.ArgumentParser(description="Run 15 questions with each schema, or review one saved GPT run.")
    parser.add_argument("--review", type=Path, help="Review this exact run without making new API calls")
    args = parser.parse_args()
    if args.review:
        review(args.review)
    else:
        if not os.getenv("OPENAI_API_KEY"):
            raise SystemExit("Set OPENAI_API_KEY before running a new evaluation.")
        with connect() as driver:
            folder = new_run(driver)
        print(f"Review with python -m src.evaluate --review runs/{folder.name}")


if __name__ == "__main__":
    main()

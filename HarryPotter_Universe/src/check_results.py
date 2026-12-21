"""Validate and recompute the submitted Flex results without any network calls."""
from collections import Counter
import csv
from statistics import mean, median
from .evaluate import ROOT, read, localized_items, load_run, auto_check

def main():
    folder = ROOT / "results" / "flex"
    scores = read(folder / "comparison.json")["scores"]["flex"]
    runs = read(folder / "batch.json")["runs"]
    assert set(runs) == {"en", "fr", "tr"}
    with (folder.parent / "answers.csv").open(encoding="utf-8-sig") as f:
        table = {x["key"]: x for x in csv.DictReader(f)}
    assert len(table) == 90
    groups = {"full": [], "pruned": []}
    for lang, sub in runs.items():
        meta, result = load_run(folder / sub)
        gold = localized_items(lang)
        assert meta["language"] == lang and meta["observed_tiers"] == ["flex"]
        assert sorted(Counter(t["type"].split(" (")[0] for t in gold).values()) == [3] * 5
        for mode, rows in result.items():
            for item, row in zip(gold, rows, strict=True):
                key = f"{lang}-{mode}-{item['id']}"
                entry = table[key]
                for field in ("gold_answer", "question", "answer", "label", "auto_correct"):
                    assert entry[field] == str(row[field]), (key, field)
                assert row["question"] == item["question"] and row["gold_answer"] == item["gold_answer"]
                assert auto_check(item, row)[0] == row["auto_correct"]
                assert all(c["service_tier"] == "flex" for c in row["calls"])
                groups[mode].append(row)
    for mode, rows in groups.items():
        calls = [c for row in rows for c in row["calls"]]
        times = [r["wall_seconds"] for r in rows]
        metrics = dict(n=len(rows), auto=sum(r["auto_correct"] for r in rows),
                       requests=len(calls), first=mean(r["calls"][0]["prompt_tokens"] for r in rows),
                       seconds=mean(times), median=median(times),
                       tokens_in=sum(c["prompt_tokens"] for c in calls),
                       tokens_out=sum(c["completion_tokens"] for c in calls),
                       cached=sum(c["cached_tokens"] for c in calls))
        for k, v in metrics.items():
            assert abs(scores[mode][k] - v) < 0.00001, (mode, k, v)
        print(mode, metrics)
    print("Verified 90 recorded Flex responses, questions, sources and scores.")

if __name__ == "__main__":
    main()

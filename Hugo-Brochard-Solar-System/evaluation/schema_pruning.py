"""INF 528 | Compare full and pruned schema prompts for local Text2Cypher.

Place in evaluation/ beside gold_answers.json. Run with the chatbot environment.
No Neo4j connection. A compiled statement is not proof of a correct answer.
"""

import json
import re
import sys
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "chatbot"))
import solar_chat as bot

# Same instructions for every case. No comparison shortcut, examples or retry
# specific to one condition. Only the schema block varies between paired calls.
INSTRUCTIONS = """Translate the English question to one read-only Cypher query.
Return JSON with one string field named cypher. Use exactly MATCH p = (node) RETURN p
or a connected directed path of up to five hops. Use one specific label per node.
For a property question retrieve the node. Use literal name, type or group_name filters.
For comparisons use MATCH p = (n:Label) WHERE n.name IN ['A','B'] RETURN p
with the appropriate label and names. For ordered routes use the relevant directed edges.
Use only the provided schema. Do not add other clauses or a LIMIT.
Schema:
"""


def prune(question):
    """Select schema lines by question wording, without looking up reference answers."""
    q = question.lower()
    lines = bot.SCHEMA.strip().splitlines()
    if len(lines) != 20 or "VIA_CLASS" not in lines[19]:
        raise ValueError("Unexpected schema version. Check solar_chat.py.")
    # Each group maps to lines in the original chatbot schema.
    groups = {
        "star": [1],
        "planet": [2, 3],
        "dwarf": [4],
        "moon": [5],
        "small": [6],
        "region": [7],
        "class": [8, 9],
        "orbit": [10, 11],
        "satellites": [10, 13],
        "route": [10, 14],
        "region_link": [10, 15],
        "indirect": [17, 18],
        "via_class": [17, 19],
    }

    def mentions(index):
        names = lines[index].split(": ", 1)[1].split(".")[0].lower().split()
        return any(re.search(r"\b" + name + r"\b", q) for name in names)

    dwarf = mentions(4) or "dwarf planet" in q
    keep = set()
    if "indirect" in q:
        keep.add("moon")
        if re.search(r"class|terrestrial|giant", q):
            keep.update(["class", "via_class"])
        else:
            keep.update(["star", "indirect"])
    elif "region" in q or "belt" in q:
        keep.update(["region", "region_link", "dwarf" if dwarf else "small"])
    elif re.search(r"next_planet|outward|route", q):
        keep.update(["planet", "route"])
        if "has_moon" in q or "moon" in q:
            keep.update(["moon", "satellites"])
        if "orbits" in q:
            keep.update(["moon", "orbit"])
    elif re.search(r"\b(moons|satellites)\b", q):
        keep.update(["moon", "satellites", "dwarf" if dwarf else "planet"])
    elif dwarf:
        keep.add("dwarf")
    elif mentions(2) or "planet" in q or "giant" in q:
        keep.add("planet")
    elif "moon" in q or "radius" in q:
        keep.add("moon")
    else:
        return bot.SCHEMA
    indices = {0}
    for k in keep:
        indices.update(groups[k])
    return "".join(lines[i] + "\n" for i in sorted(indices))


def measure(question, schema):
    raw, stats = bot.generate(INSTRUCTIONS + schema, question, True)
    if not isinstance(stats.get("input_tokens"), int) or not isinstance(
        stats.get("output_tokens"), int
    ):
        raise RuntimeError("Ollama did not report token counts.")
    try:
        bot.compile_query(json.loads(raw)["cypher"])
        accepted = True
    except (ValueError, KeyError, TypeError, AttributeError):
        accepted = False
    return dict(stats, raw=raw, compiler_accepted=accepted)


def main():
    items = json.loads((HERE / "gold_answers.json").read_text(encoding="utf-8"))
    tests = [(c["id"], c["question"]) for c in items]
    if len(tests) != 15 or len(set(q for _, q in tests)) != 15:
        raise ValueError("Expected 15 distinct questions.")
    schemas = {k: {"full": bot.SCHEMA, "pruned": prune(q)} for k, q in tests}
    if "--preview" in sys.argv:
        for k, q in tests:
            print(k, q, "\n" + schemas[k]["pruned"])
        return
    out = HERE / "schema_pruning.jsonl"
    if out.exists():
        print(
            "Existing measurements are preserved. Move schema_pruning.jsonl before a new run."
        )
        return
    if bot.MODEL not in {m["name"] for m in bot.api("tags")["models"]}:
        raise RuntimeError("Check the model in Ollama.")
    print("Warm-up excluded from measurements |", bot.MODEL, flush=True)
    measure("What is Saturn?", bot.SCHEMA)
    rows = []
    for rnd in range(2):
        for i, (k, q) in enumerate(tests):
            order = ["full", "pruned"] if (i + rnd) % 2 == 0 else ["pruned", "full"]
            for mode in order:
                print(f"{len(rows) + 1}/60  {k}  {mode}", flush=True)
                schema = schemas[k][mode]
                record = measure(q, schema)
                rows.append(
                    dict(
                        id=k,
                        question=q,
                        model=bot.MODEL,
                        round=rnd + 1,
                        mode=mode,
                        schema=schema,
                        **record,
                    )
                )
    with out.open("x", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    for mode in ("full", "pruned"):
        group = [r for r in rows if r["mode"] == mode]
        print(
            mode,
            "mean input tokens",
            round(mean(r["input_tokens"] for r in group), 2),
            "mean output tokens",
            round(mean(r["output_tokens"] for r in group), 2),
            "mean ms",
            round(mean(r["elapsed_ms"] for r in group), 2),
            "median ms",
            median(r["elapsed_ms"] for r in group),
            "compiled",
            sum(r["compiler_accepted"] for r in group),
            "/ 30",
        )
    print("Saved", out)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError) as exc:
        sys.exit(str(exc))

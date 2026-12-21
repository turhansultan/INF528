"""Independent checks of gold queries, stored edge directions and evidence. No language model."""
import json
from .chatbot import Chatbot, format_path, prepare, provenance, rel_items
from .db import ROOT, connect

EXPECTED = {
    "E1": [{"house": "Ravenclaw", "entry_year": 1992}],
    "E2": [{"subject": s} for s in ["Defence Against the Dark Arts", "Potions"]],
    "E3": [{"actor": "Daniel Radcliffe"}],
    "R1": [{"relation": "COUSIN_OF", "via": ["Narcissa Malfoy & Andromeda Tonks"]}],
    "R2": [{"sibling": s + " Weasley"} for s in ["Charlie", "Fred", "George", "Ginny", "Percy", "Ron"]],
    "R3": [{"house": "Hufflepuff", "head": "Pomona Sprout"}],
    "P1": [{"path": ["Teddy Lupin", "Nymphadora Tonks", "Andromeda Tonks", "Cygnus Black",
                     "Narcissa Malfoy", "Draco Malfoy"], "types": ["CHILD_OF"] * 5}],
    "P2": [{"path": ["Gregory Goyle", "Draco Malfoy", "Narcissa Malfoy", "Andromeda Tonks",
                     "Nymphadora Tonks", "Remus Lupin"],
            "types": ["FRIEND_OF", "CHILD_OF", "SIBLING_OF", "CHILD_OF", "MARRIED_TO"]}],
    "P3": [{"path": ["Ginny Weasley", "Harry Potter", "Sirius Black", "James Potter", "Lily Potter"],
            "types": ["MARRIED_TO", "GODFATHER_OF", "FRIEND_OF", "MARRIED_TO"]}],
    "L1": [{"teacher": s} for s in ["Dolores Umbridge", "Gilderoy Lockhart", "Quirinus Quirrell",
                                    "Remus Lupin", "Severus Snape"]],
    "L2": [{"member": s} for s in ["Cho Chang", "Luna Lovegood", "Padma Patil", "Terry Boot"]],
    "L3": [{"person": s} for s in ["Peter Pettigrew", "Severus Snape"]],
    "C1": [{"house": "Gryffindor", "members": 11}, {"house": "Hufflepuff", "members": 5}],
    "C2": [{"student": "Cedric Diggory", "entry_year": 1989}, {"student": "Cho Chang", "entry_year": 1990}],
    "C3": [{"house": "Slytherin", "death_eaters": 7, "names": sorted(["Narcissa Malfoy", "Lord Voldemort",
            "Severus Snape", "Bellatrix Lestrange", "Draco Malfoy", "Lucius Malfoy", "Regulus Black"])},
           {"house": "Gryffindor", "death_eaters": 1, "names": ["Peter Pettigrew"]}],
}
EDGE_COUNT = dict(zip(EXPECTED, (1, 2, 1, 1, 6, 2, 5, 5, 4, 5, 8, 4, 32, 0, 16)))


def check(bot, item):
    key = item["id"]
    q = prepare(item["gold_cypher"], item["question"])
    rows = bot._execute(q)
    values = [{k: sorted(v) if k == "names" else v for k, v in r.items() if k != "evidence"} for r in rows]
    label, rules = provenance(rows, q)
    edges = rel_items(rows)
    if (values != EXPECTED[key] or label != item["gold_provenance"] or len(edges) != EDGE_COUNT[key]
            or any(not (r["from"] and r["to"]) for r in edges)):
        raise AssertionError((key, values, label, len(edges)))
    return {"id": key, "values": values, "source": label, "rules": rules,
            "edges": len(edges), "path": format_path(rows[0]) if key.startswith("P") else None,
            "external_facts": [[r["from"], r["_rel"], r["to"]] for r in edges if r["source"] == "wikidata"]}


def verify(driver, save=True):
    items = json.loads((ROOT / "data/testset.json").read_text())
    if [x["id"] for x in items] != list(EXPECTED):
        raise ValueError("The test suite has changed. Review the expected results.")
    bot = Chatbot(driver, llm=object())
    records = [check(bot, x) for x in items]
    if save:
        (ROOT / "results/retrieval.json").write_text(json.dumps({
            "method": "Gold Cypher on Neo4j. No GPT call. This is not chatbot accuracy.",
            "passed": len(records), "queries": records}, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(records)}/{len(items)} reference query and provenance checks passed (no model).")
    return records


if __name__ == "__main__":
    with connect() as graph:
        verify(graph)

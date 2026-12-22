"""Write cypher/lpg.cypher (one CREATE statement) from the two source lists.

Run: python -m src.make_cypher
"""
import csv
from pathlib import Path

from .ontology import LABELS

ROOT = Path(__file__).resolve().parents[1]


def q(value):
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def lpg_cypher():
    nodes, rels = read("entities.tsv"), read("relationships.tsv")
    items = []
    for n in nodes:
        props = [f"id: {q(n['id'])}", f"name: {q(n['name'])}"]
        if n["alias"]:
            props.append(f"alias: {q(n['alias'])}")
        if n["entry_year"]:
            props.append(f"entry_year: {int(n['entry_year'])}")
            props.append(f"entry_year_source: {q(n['entry_year_source'])}")
        if n["quidditch_position"]:
            props.append(f"quidditch_position: {q(n['quidditch_position'])}")
        props.append(f"source: {q(n['source'])}")
        labels = ":".join(LABELS[n["class"]])
        items.append(f"  ({n['id']}:{labels} {{{', '.join(props)}}})")
    for r in rels:
        period = f", period: {q(r['period'])}" if r["period"] else ""
        items.append(f"  ({r['from']})-[:{r['type']} {{source: {q(r['source'])}, inferred: false{period}}}]->({r['to']})")
    head = ("// Labeled property graph built from data/entities.tsv and data/relationships.tsv.\n"
            f"// {len(nodes)} nodes and {len(rels)} explicit relationships; each cites a reading page.\n")
    return head + "CREATE\n" + ",\n".join(items) + ";\n"


if __name__ == "__main__":
    (ROOT / "cypher" / "lpg.cypher").write_text(lpg_cypher(), encoding="utf-8")
    print("wrote cypher/lpg.cypher")

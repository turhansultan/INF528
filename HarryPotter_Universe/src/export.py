"""Write cypher/export.cypher: one standalone CREATE statement for the complete knowledge
graph (LPG, ontology classes, SUBCLASS_OF, INSTANCE_OF, DOMAIN/RANGE, inferred and
Wikidata relationships). Load it into an empty database instead of the staged build.

    python -m src.export
"""
import json

from .db import DATABASE, ROOT, connect


def lit(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "[" + ", ".join(lit(x) for x in v) + "]"
    return "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"


def props(d):
    if not d:
        return ""
    keys = sorted(d, key=lambda k: (k not in ("id", "name"), k != "name", k))
    return " {" + ", ".join(f"{k}: {lit(d[k])}" for k in keys) + "}"


def var(labels, p):
    if "Class" in labels:
        return "c_" + p["name"]
    if "Property" in labels:
        return "p_" + p["name"]
    return "n_" + p["id"].replace("-", "_")


def export(driver):
    with driver.session(database=DATABASE) as s:
        nodes = s.run("MATCH (n) RETURN elementId(n) AS eid, labels(n) AS labels, properties(n) AS p").data()
        rels = s.run("MATCH (a)-[r]->(b) RETURN elementId(a) AS a, elementId(b) AS b, type(r) AS t, "
                     "properties(r) AS p").data()
    order = ["Class", "Property"]
    nodes.sort(key=lambda n: (next((i for i, l in enumerate(order) if l in n["labels"]), 2),
                              n["labels"] == ["Actor"], n["p"].get("id", n["p"].get("name"))))
    names = {n["eid"]: var(n["labels"], n["p"]) for n in nodes}
    rank = {"SUBCLASS_OF": 0, "DOMAIN": 1, "RANGE": 1, "INSTANCE_OF": 3}
    rels.sort(key=lambda r: (rank.get(r["t"], 2), r["p"].get("source") == "wikidata", bool(r["p"].get("inferred")),
                             r["t"], names[r["a"]], names[r["b"]]))
    items = [f"  ({names[n['eid']]}:{':'.join(sorted(n['labels'], key=lambda l: (l != 'Person', l)))}{props(n['p'])})"
             for n in nodes]
    items += [f"  ({names[r['a']]})-[:{r['t']}{props(r['p'])}]->({names[r['b']]})" for r in rels]
    n_inf = sum(1 for r in rels if r["p"].get("inferred"))
    n_wd = sum(1 for r in rels if r["p"].get("source") == "wikidata")
    head = ["// Complete knowledge graph snapshot: Harry Potter universe (INF 528 final project).",
            f"// {len(nodes)} nodes and {len(rels)} relationships, of which {n_inf} have inferred: true",
            f"// and {n_wd} have source: 'wikidata'. Load into an EMPTY database, e.g.",
            "//   cypher-shell -u neo4j -f cypher/export.cypher",
            "// Then run cypher/indexes.cypher."]
    text = "\n".join(head) + "\nCREATE\n" + ",\n".join(items) + ";\n"
    (ROOT / "cypher" / "export.cypher").write_text(text, encoding="utf-8")
    return {"nodes": len(nodes), "relationships": len(rels), "inferred": n_inf, "wikidata": n_wd}


if __name__ == "__main__":
    with connect() as d:
        print(json.dumps(export(d)))

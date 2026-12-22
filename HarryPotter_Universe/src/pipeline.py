"""Rebuild everything in an empty database:
LPG -> ontology -> inference -> Wikidata (from the cached responses) -> indexes -> export.

    python -m src.pipeline            # WIKIDATA_LIVE=1 re-queries the public endpoint first
"""
import json
import os

from . import wikidata
from .build import build
from .db import DATABASE, ROOT, connect, statements
from .export import export


def run(driver):
    if os.environ.get("WIKIDATA_LIVE") == "1":
        wikidata.link()
        wikidata.fetch()
    audit = {"build": build(driver)}
    audit["wikidata"] = wikidata.integrate(driver)
    with driver.session(database=DATABASE) as s:
        for stmt in statements("indexes"):
            s.run(stmt).consume()
        s.run("CALL db.awaitIndexes(300)").consume()
    audit["export"] = export(driver)
    (ROOT / "results" / "build_audit.json").write_text(json.dumps(audit["build"], indent=2, ensure_ascii=False))
    (ROOT / "results" / "wikidata_audit.json").write_text(json.dumps(audit["wikidata"], indent=1, ensure_ascii=False))
    return audit


if __name__ == "__main__":
    with connect() as d:
        a = run(d)
    print(json.dumps({"build": {k: a["build"][k] for k in ("lpg_nodes", "explicit_relationships", "inferred",
                                                          "total_nodes", "total_relationships")},
                      "wikidata_added": a["wikidata"]["relations_added_total"], "export": a["export"]}, indent=1))

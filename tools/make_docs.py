"""Generates docs/entity_relationship_list.md, docs/expected_inferences.md and cypher/full_export.cypher."""
import os, sys
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kgmodel as k
ROOT = k.ROOT
nodes, rels, classes, sub, props, inst, ie, new, out = k.build()
N = lambda v: nodes[v]["name"]

with open(os.path.join(ROOT, "docs", "entity_relationship_list.md"), "w", encoding="utf-8") as f:
    f.write("# Entity / relationship list (hand-built LPG)\n\n")
    lab = Counter(l for n in nodes.values() for l in n["labels"])
    f.write(f"{len(nodes)} nodes, {len(rels)} relationships of {len({r['type'] for r in rels})} types.\n\n")
    f.write("## Entities\n\n")
    for base in ["House", "Location", "Character", "Event"]:
        group = [n for n in nodes.values() if base in n["labels"]]
        f.write(f"### {base} ({len(group)})\n\n")
        for n in group:
            extra = sorted(n["labels"] - {base})
            f.write(f"- {n['name']}" + (f"  (:{':'.join(extra)})" if extra else "") + "\n")
        f.write("\n")
    f.write("## Relationships\n\n")
    by = defaultdict(list)
    for r in rels:
        by[r["type"]].append(r)
    for t in by:
        f.write(f"### {t} ({len(by[t])})\n\n")
        for r in by[t]:
            p = {x: r[x] for x in r if x not in ("a", "b", "type", "inferred")}
            f.write(f"- {N(r['a'])} -- {t} --> {N(r['b'])}" + (f"  `{p}`" if p else "") + "\n")
        f.write("\n")

with open(os.path.join(ROOT, "docs", "expected_inferences.md"), "w", encoding="utf-8") as f:
    f.write("# Inferred relationships (computed offline with tools/kgmodel.py)\n\n")
    f.write("| Rule | Created |\n|---|---|\n" + "".join(f"| {r} | {c} |\n" for r, c in out.items()))
    f.write(f"| **Total** | **{sum(out.values())}** |\n\n")
    f.write("## Class memberships (R6 Lord, R1 superclasses)\n\n")
    for v, c, inf, rule in ie:
        if inf:
            f.write(f"- {N(v)} INSTANCE_OF {c}  ({rule})\n")
    for t in ["ENEMY_OF", "SIBLING_OF", "ALLIED_WITH", "BETRAYED", "ANCESTOR_OF", "UNCLE_OR_AUNT_OF", "FOUGHT_AGAINST"]:
        f.write(f"\n## {t}\n\n")
        for r in new:
            if r["type"] == t:
                p = {x: r[x] for x in ("battles", "evidence", "via", "generations") if x in r}
                f.write(f"- {N(r['a'])} -- {t} --> {N(r['b'])}  ({r['rule']}) {p if p else ''}\n")

parts = [("Part 1: LPG (CREATE statements)", "01_lpg_create.cypher"),
         ("Part 2: INSTANCE_OF links", "02_instance_of.cypher"),
         ("Part 3: inference rules R0-R9", "04_inference_rules.cypher"),
         ("Part 4: indexes", "05_indexes.cypher")]
with open(os.path.join(ROOT, "cypher", "full_export.cypher"), "w", encoding="utf-8") as f:
    f.write("// Full build script for the War of the Five Kings knowledge graph (INF 528 final project)\n"
            "// Run on an EMPTY database. Order: Part 1, then load the ontology\n"
            "//   (python ontology/build_ontology.py && python ontology/load_ontology_rdflib_neo4j.py),\n"
            "// then Parts 2, 3 and 4. tools/build_kg.py does all of this automatically.\n"
            "// The Wikidata layer is added afterwards by wikidata/wikidata_enrichment.py;\n"
            "// cypher/full_export_apoc.cypher (written by the notebook) contains the complete final graph.\n\n")
    for title, fn in parts:
        f.write(f"// ===================== {title} =====================\n")
        f.write(open(os.path.join(ROOT, "cypher", fn), encoding="utf-8").read().rstrip() + "\n\n")
print("docs written")

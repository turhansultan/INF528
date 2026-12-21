"""
Offline model of the knowledge graph, used to check the Cypher files without a
Neo4j server: parses 01_lpg_create.cypher, applies the same inference rules as
04_inference_rules.cypher in plain Python, and checks domain/range against the
ontology built by ontology/build_ontology.py.

Usage:  python tools/kgmodel.py
"""
import re, os, sys, itertools
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _parse_props(s):
    props, i, n = {}, 0, len(s)
    while i < n:
        m = re.compile(r"\s*,?\s*(\w+)\s*:\s*").match(s, i)
        if not m:
            break
        key, i = m.group(1), m.end()
        if s[i] in "'\"":
            q, j, buf = s[i], i + 1, []
            while s[j] != q:
                if s[j] == "\\":
                    j += 1
                buf.append(s[j]); j += 1
            val, i = "".join(buf), j + 1
        else:
            m2 = re.compile(r"-?\d+(\.\d+)?|true|false").match(s, i)
            tok, i = m2.group(0), m2.end()
            val = {"true": True, "false": False}.get(tok, None)
            if val is None:
                val = float(tok) if "." in tok else int(tok)
        props[key] = val
    return props


def load_lpg(path=os.path.join(ROOT, "cypher", "01_lpg_create.cypher")):
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"//[^\n]*", "", text)
    nodes = {}
    for m in re.finditer(r"\((\w+):([A-Za-z:]+)\s*\{(.*?)\}\)", text, re.S):
        var, labels, props = m.group(1), m.group(2).split(":"), _parse_props(m.group(3))
        nodes[var] = {"var": var, "labels": set(labels), **props}
    rels = []
    for m in re.finditer(r"\((\w+)\)-\[:(\w+)\s*(\{(.*?)\})?\]->\((\w+)\)", text, re.S):
        a, t, props, b = m.group(1), m.group(2), _parse_props(m.group(4) or ""), m.group(5)
        assert a in nodes and b in nodes, (a, t, b)
        rels.append({"a": a, "type": t, "b": b, "inferred": False, **props})
    return nodes, rels


# ---------------------------------------------------------------- ontology --
def load_ontology():
    sys.path.insert(0, os.path.join(ROOT, "ontology"))
    import build_ontology as bo
    sub = {c: p for c, p in bo.SUBCLASS_OF}
    props = {p[0]: (p[1], p[2]) for p in bo.PROPERTIES}
    return list(bo.CLASSES), sub, props


def superclasses(c, sub):
    out = [c]
    while c in sub:
        c = sub[c]; out.append(c)
    return out


# ---------------------------------------------------------------- rules -----
def most_specific_class(node):
    L = node["labels"]
    for c in ["King", "Siege", "Wedding", "Battle", "Castle", "Actor"]:
        if c in L:
            return c
    for c in ["Character", "House", "Location", "Event"]:
        if c in L:
            return c
    raise ValueError(node)


def apply_rules(nodes, rels, sub):
    inst = defaultdict(set)              # node -> set(class), with flag
    inst_edges = []
    for v, n in nodes.items():
        c = most_specific_class(n)
        inst[v].add(c); inst_edges.append((v, c, False, "explicit"))
    new = []

    def has(a, t, b, undirected=False):
        for r in rels + new:
            if r["type"] == t and ((r["a"], r["b"]) == (a, b) or (undirected and (r["a"], r["b"]) == (b, a))):
                return True
        return False

    def add(a, t, b, rule, **p):
        new.append({"a": a, "type": t, "b": b, "inferred": True, "rule": rule, **p})

    allr = lambda: rels + new
    out = Counter()
    # R6 (classification): HEAD_OF a house => INSTANCE_OF Lord
    for r in rels:
        if r["type"] == "HEAD_OF" and "Lord" not in inst[r["a"]]:
            inst[r["a"]].add("Lord"); inst_edges.append((r["a"], "Lord", True, "R6")); out["R6"] += 1
    # R1 subclass entailment (transitive over subClassOf*)
    for v in list(inst):
        for c in list(inst[v]):
            for sup in superclasses(c, sub)[1:]:
                if sup not in inst[v]:
                    inst[v].add(sup); inst_edges.append((v, sup, True, "R1")); out["R1"] += 1
    # R2 ENEMY_OF
    fought = [r for r in rels if r["type"] == "FOUGHT_IN"]
    pairs = defaultdict(set)
    for x, y in itertools.combinations(fought, 2):
        if x["b"] == y["b"] and x["side"] != y["side"] and x["a"] != y["a"]:
            k = tuple(sorted((x["a"], y["a"])))
            pairs[k].add(nodes[x["b"]]["name"])
    for (a, c), battles in sorted(pairs.items()):
        add(a, "ENEMY_OF", c, "R2", battles=sorted(battles)); out["R2"] += 1
    # R3 symmetric ALLIED_WITH
    for r in [r for r in rels if r["type"] == "ALLIED_WITH"]:
        if not has(r["b"], "ALLIED_WITH", r["a"]):
            add(r["b"], "ALLIED_WITH", r["a"], "R3"); out["R3"] += 1
    # R4 SIBLING_OF (common parent)
    kids = defaultdict(set)
    for r in rels:
        if r["type"] == "PARENT_OF":
            kids[r["a"]].add(r["b"])
    sib = set()
    for p, ks in kids.items():
        for a, b in itertools.combinations(sorted(ks), 2):
            sib.add((a, b))
    for a, b in sorted(sib):
        if not has(a, "SIBLING_OF", b, True):
            add(a, "SIBLING_OF", b, "R4"); out["R4"] += 1
    # R5 BETRAYED
    for s in [r for r in rels if r["type"] == "SERVES"]:
        a, k = s["a"], s["b"]
        ev = []
        for o in rels:
            if o["type"] == "ORCHESTRATED" and o["a"] == a and has(k, "VICTIM_OF", o["b"]):
                ev.append("orchestrated " + nodes[o["b"]]["name"])
        if has(a, "KILLED", k):
            ev.append("killed " + nodes[k]["name"])
        for o in rels:
            if o["type"] == "SEIZED" and o["a"] == a and has(k, "RULES_FROM", o["b"]):
                ev.append("seized " + nodes[o["b"]]["name"])
        if ev:
            add(a, "BETRAYED", k, "R5", evidence=ev); out["R5"] += 1
    # R7 ANCESTOR_OF: transitive closure of PARENT_OF, length >= 2
    def desc(p, depth=1, seen=None):
        for c in kids.get(p, ()):
            yield c, depth
            yield from desc(c, depth + 1)
    anc = {}
    for p in list(kids):
        for c, d in desc(p):
            if d >= 2:
                anc[(p, c)] = min(d, anc.get((p, c), 99))
    for (p, c), d in sorted(anc.items()):
        add(p, "ANCESTOR_OF", c, "R7", generations=d); out["R7"] += 1
    # R8 UNCLE_OR_AUNT_OF (chained on SIBLING_OF, explicit + R4)
    sibs = [(r["a"], r["b"]) for r in allr() if r["type"] == "SIBLING_OF"]
    created = set()
    for a, b in sibs:
        for u, p in ((a, b), (b, a)):
            for c in kids.get(p, ()):
                if u not in [x for x in kids if c in kids[x]] and u != c and (u, c) not in created:
                    created.add((u, c))
                    add(u, "UNCLE_OR_AUNT_OF", c, "R8", via=nodes[p]["name"]); out["R8"] += 1
    # R9 FOUGHT_AGAINST between houses (chained on ENEMY_OF)
    member = defaultdict(set)
    for r in rels:
        if r["type"] == "MEMBER_OF":
            member[r["a"]].add(r["b"])
    hp = defaultdict(set)
    for r in [r for r in new if r["type"] == "ENEMY_OF"]:
        for h1 in member[r["a"]]:
            for h2 in member[r["b"]]:
                if h1 != h2:
                    hp[tuple(sorted((h1, h2)))].add(f'{nodes[r["a"]]["name"]} vs {nodes[r["b"]]["name"]}')
    for (h1, h2), ev in sorted(hp.items()):
        add(h1, "FOUGHT_AGAINST", h2, "R9", evidence=sorted(ev)); out["R9"] += 1
    return inst, inst_edges, new, out


def domain_range_violations(nodes, rels, inst, props):
    bad = []
    for r in rels:
        if r["type"] not in props:
            bad.append(("UNDECLARED", r)); continue
        d, g = props[r["type"]]
        if d not in inst[r["a"]] or g not in inst[r["b"]]:
            bad.append(("VIOLATION", r))
    return bad


def build():
    nodes, rels = load_lpg()
    classes, sub, props = load_ontology()
    inst, inst_edges, new, out = apply_rules(nodes, rels, sub)
    return nodes, rels, classes, sub, props, inst, inst_edges, new, out


if __name__ == "__main__":
    nodes, rels, classes, sub, props, inst, inst_edges, new, out = build()
    lab = Counter(l for n in nodes.values() for l in n["labels"])
    print("NODES", len(nodes), dict(lab))
    print("EXPLICIT RELS", len(rels), "types", len({r['type'] for r in rels}))
    print(dict(Counter(r["type"] for r in rels)))
    print("CLASSES", len(classes), "INSTANCE_OF explicit", sum(1 for e in inst_edges if not e[2]))
    print("INFERRED per rule", dict(out), "total", sum(out.values()))
    print("domain/range:", domain_range_violations(nodes, rels + new, inst, props) or "0 violations")

"""
Builds the RDFS ontology for the War of the Five Kings knowledge graph with rdflib
and writes it to got_ontology.ttl.  (Final project version: scaled up from A4.)

Class and property local names are IDENTICAL to the Neo4j labels and relationship
types (Character, King, MEMBER_OF, FOUGHT_IN, ...), so ontology nodes can be
matched to the graph by name.

Class hierarchy (3 levels):
    Character ─┬─ King            Location ── Castle
               ├─ Lord            Event ─┬─ Battle ── Siege
               └─ (Actor is a separate class, filled from Wikidata)   └─ Wedding
    House

Usage:  pip install rdflib  &&  python build_ontology.py
"""
from rdflib import Graph, Namespace, Literal, RDF, RDFS

GOT = Namespace("http://inf528.example.org/got#")

CLASSES = {
    "Character": "A person who takes part in the War of the Five Kings.",
    "King":      "One of the five claimants who called themselves king during the war.",
    "Lord":      "A character who is (or was) head of a noble house. Assigned by inference rule R6 from HEAD_OF.",
    "House":     "A noble house of Westeros.",
    "Location":  "A castle, city, river, forest or other place in Westeros.",
    "Castle":    "A fortified seat or stronghold.",
    "Event":     "Something that happened during (or triggered) the war.",
    "Battle":    "An armed engagement between opposing sides.",
    "Siege":     "A battle in which one side besieges a fortified place.",
    "Wedding":   "A wedding that became a turning point of the war.",
    "Actor":     "A real-world actor who played a character in the TV series (imported from Wikidata).",
}

SUBCLASS_OF = [
    ("King", "Character"),
    ("Lord", "Character"),
    ("Castle", "Location"),
    ("Battle", "Event"),
    ("Siege", "Battle"),          # 3rd level: Siege -> Battle -> Event
    ("Wedding", "Event"),
]

# (property, domain, range, comment)
PROPERTIES = [
    ("MEMBER_OF",     "Character", "House",     "Character belongs to a noble house."),
    ("HEAD_OF",       "Character", "House",     "Character is (or was) head of the house."),
    ("SUCCEEDED",     "Character", "Character", "Successor -> predecessor in a title (property 'title')."),
    ("PARENT_OF",     "Character", "Character", "Parent -> child."),
    ("MARRIED_TO",    "Character", "Character", "Marriage (symmetric in meaning)."),
    ("SEATED_AT",     "House",     "Location",  "Ancestral seat of a house."),
    ("RULES_FROM",    "King",      "Location",  "Seat of power of a claimed king."),
    ("STAYED_AT",     "Character", "Location",  "Character lived or was held at a place during the war."),
    ("SWORN_TO",      "House",     "House",     "Vassal house -> liege house."),
    ("ALLIED_WITH",   "House",     "House",     "Alliance between houses (symmetric in meaning)."),
    ("SERVES",        "Character", "King",      "Character serves a king."),
    ("FOUGHT_IN",     "Character", "Battle",    "Character fought in a battle (edge property 'side')."),
    ("TOOK_PLACE_AT", "Event",     "Location",  "Where an event happened."),
    ("PART_OF",       "Event",     "Event",     "Sub-event of a larger event."),
    ("TRIGGERED",     "Event",     "Event",     "Event caused another event."),
    ("KILLED",        "Character", "Character", "Character killed (or had killed) another."),
    ("ORCHESTRATED",  "Character", "Event",     "Character planned / ordered an event."),
    ("VICTIM_OF",     "Character", "Event",     "Character died / suffered in an event."),
    ("CAPTURED",      "Character", "Character", "Character took another prisoner."),
    ("SEIZED",        "Character", "Location",  "Character took control of a place."),
    ("SIBLING_OF",    "Character", "Character", "Siblings (symmetric). Stated explicitly or INFERRED by R4."),
    # created by the inference rules
    ("ENEMY_OF",      "Character", "Character", "INFERRED (R2): opposing sides of the same battle."),
    ("BETRAYED",      "Character", "King",
     "INFERRED (R5): a SERVES k and (a ORCHESTRATED an event k was VICTIM_OF, "
     "or a KILLED k, or a SEIZED the location k RULES_FROM)."),
    ("ANCESTOR_OF",   "Character", "Character", "INFERRED (R7): transitive closure of PARENT_OF (2+ generations)."),
    ("UNCLE_OR_AUNT_OF", "Character", "Character", "INFERRED (R8, chained on SIBLING_OF): sibling of a parent."),
    ("FOUGHT_AGAINST", "House",    "House",     "INFERRED (R9, chained on ENEMY_OF): members of the two houses were enemies in battle."),
    # imported from Wikidata
    ("PLAYED_BY",     "Character", "Actor",     "WIKIDATA (P175 performer): actor who played the character."),
]


def build_graph() -> Graph:
    g = Graph()
    g.bind("got", GOT)
    g.bind("rdfs", RDFS)
    for name, comment in CLASSES.items():
        g.add((GOT[name], RDF.type, RDFS.Class))
        g.add((GOT[name], RDFS.label, Literal(name)))
        g.add((GOT[name], RDFS.comment, Literal(comment, lang="en")))
    for c, parent in SUBCLASS_OF:
        g.add((GOT[c], RDFS.subClassOf, GOT[parent]))
    for name, dom, rng, comment in PROPERTIES:
        p = GOT[name]
        g.add((p, RDF.type, RDF.Property))
        g.add((p, RDFS.label, Literal(name)))
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
        g.add((p, RDFS.domain, GOT[dom]))
        g.add((p, RDFS.range, GOT[rng]))
    return g


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "got_ontology.ttl")
    g = build_graph()
    g.serialize(out, format="turtle")
    print(f"Wrote {out}: {len(g)} triples, {len(CLASSES)} classes, "
          f"{len(SUBCLASS_OF)} subClassOf, {len(PROPERTIES)} properties.")

"""
INF 528 - Final Project: Deepened RDFS Ontology Builder (rdflib)
Generates `ontology/solar_system.ttl` with:
  - 11 RDFS classes organized into a 3-level class hierarchy:
      Level 0: CelestialBody, Region, SpaceMission, Agent
      Level 1: Star, PlanetaryBody, Moon (subClassOf CelestialBody);
               Astronomer, SpaceAgency (subClassOf Agent)
      Level 2: Planet, DwarfPlanet (subClassOf PlanetaryBody)
  - 9 rdf:Property declarations with rdfs:domain and rdfs:range:
      Explicit LPG (4): ORBITS, LOCATED_IN, EXPLORED, NEXT_REGION
      Inferred Rules (3): ORBITS_SUN_INDIRECTLY, INDIRECTLY_LOCATED_IN, EXPLORED_REGION
      Wikidata Enrichment (2): DISCOVERED_BY, OPERATED_BY
"""

from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, RDFS

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_TTL = ROOT_DIR / "ontology" / "solar_system.ttl"
SS = Namespace("http://inf528.gsu.edu.tr/solar-system#")


def build_ontology() -> Graph:
    g = Graph()
    g.bind("ss", SS)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)

    # ------------------------------------------------------------------
    # Classes (11 classes, 3 hierarchy levels)
    # ------------------------------------------------------------------
    classes = [
        # Level 0 (Top-level)
        ("CelestialBody", None, "Any natural astronomical object in the Solar System"),
        ("Region", None, "A spatial zone of the Solar System defined by heliocentric distance"),
        ("SpaceMission", None, "A crewed or robotic spacecraft mission exploring the Solar System"),
        ("Agent", None, "A person or organization involved in astronomical discovery or space exploration"),
        # Level 1
        ("Star", "CelestialBody", "A luminous sphere of plasma held together by gravity"),
        ("PlanetaryBody", "CelestialBody", "A substellar astronomical body orbiting a star directly (planet or dwarf planet)"),
        ("Moon", "CelestialBody", "A natural satellite orbiting a planet or dwarf planet"),
        ("Astronomer", "Agent", "A scientist or astronomer credited with discovering a celestial body (sourced from Wikidata)"),
        ("SpaceAgency", "Agent", "A national or international space agency operating missions (sourced from Wikidata)"),
        # Level 2 (3rd hierarchy level: Planet/DwarfPlanet -> PlanetaryBody -> CelestialBody)
        ("Planet", "PlanetaryBody", "A major planet orbiting the Sun that has cleared its orbital neighborhood"),
        ("DwarfPlanet", "PlanetaryBody", "A planetary-mass body orbiting the Sun that has not cleared its orbital neighborhood"),
    ]

    for cname, parent, comment in classes:
        uri = SS[cname]
        g.add((uri, RDF.type, RDFS.Class))
        g.add((uri, RDFS.label, Literal(cname)))
        g.add((uri, RDFS.comment, Literal(comment)))
        if parent:
            g.add((uri, RDFS.subClassOf, SS[parent]))

    # ------------------------------------------------------------------
    # Properties (9 properties: 4 Explicit + 3 Inferred + 2 Wikidata)
    # ------------------------------------------------------------------
    properties = [
        # Explicit LPG relationships
        ("ORBITS", "CelestialBody", "CelestialBody",
         "Direct gravitational orbital relationship between two celestial bodies"),
        ("LOCATED_IN", "CelestialBody", "Region",
         "Direct spatial containment of a celestial body within a Solar System region"),
        ("EXPLORED", "SpaceMission", "CelestialBody",
         "Direct exploration of a celestial body by a space mission"),
        ("NEXT_REGION", "Region", "Region",
         "Outward radial ordering from one Solar System region to the adjacent outer region"),
        # Inferred relationships (Cypher rules, inferred: true)
        ("ORBITS_SUN_INDIRECTLY", "Moon", "Star",
         "Inferred transitive heliocentric orbit derived from Moon ORBITS PlanetaryBody and PlanetaryBody ORBITS Star"),
        ("INDIRECTLY_LOCATED_IN", "Moon", "Region",
         "Inferred spatial region membership derived from Moon ORBITS PlanetaryBody and PlanetaryBody LOCATED_IN Region"),
        ("EXPLORED_REGION", "SpaceMission", "Region",
         "Chained inference: spatial region explored by a SpaceMission via direct LOCATED_IN or inferred INDIRECTLY_LOCATED_IN"),
        # Wikidata-enriched relationships (source: 'wikidata')
        ("DISCOVERED_BY", "CelestialBody", "Astronomer",
         "Historical discoverer of a celestial body retrieved from Wikidata (wdt:P61)"),
        ("OPERATED_BY", "SpaceMission", "SpaceAgency",
         "Operating space agency of a mission retrieved from Wikidata (wdt:P137)"),
    ]

    for pname, dom, rng, comment in properties:
        uri = SS[pname]
        g.add((uri, RDF.type, RDF.Property))
        g.add((uri, RDFS.label, Literal(pname)))
        g.add((uri, RDFS.comment, Literal(comment)))
        g.add((uri, RDFS.domain, SS[dom]))
        g.add((uri, RDFS.range, SS[rng]))

    OUT_TTL.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(OUT_TTL), format="turtle")
    print(f"Generated RDFS ontology ({len(g)} triples, {len(classes)} classes, {len(properties)} properties): {OUT_TTL}")
    return g


if __name__ == "__main__":
    build_ontology()

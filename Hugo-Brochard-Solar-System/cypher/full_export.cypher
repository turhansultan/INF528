// INF 528 | Complete rebuild on an empty Neo4j database. Run with cypher-shell -f.
// INF 528 | Solar System GraphRAG | 01 | Explicit labelled property graph
// Source text and reference numbers are in data/solar_system_corpus.md.
// Run the entire file as ONE statement, once. No APOC or credentials are needed.
// This script accepts an empty database or the expected Assignment 4 graph.
// Every new node has the SolarFinal label plus a project-specific type label.
// All links use only variables created in this block, never legacy nodes.
// Never count the whole database to measure the final project.
// A repeat run skips all writes whenever any SolarFinal node exists.

OPTIONAL MATCH (existing)
WITH count(existing) AS total_before,
     count(CASE WHEN existing:SolarFinal THEN 1 END) AS final_before,
     count(CASE WHEN existing:Star AND existing.name = 'Sun' THEN 1 END) AS old_suns,
     count(CASE WHEN existing:Planet THEN 1 END) AS old_planets,
     count(CASE WHEN existing:Moon THEN 1 END) AS old_moons
WITH CASE
       WHEN final_before > 0 THEN 'ALREADY_PRESENT'
       WHEN total_before = 0 THEN 'CREATED'
       WHEN total_before = 29 AND old_suns = 1 AND old_planets = 8 AND old_moons = 12
            AND COUNT { ()-[]->() } = 83
            AND COUNT { (:Moon)-[:ORBITS_SUN_INDIRECTLY]->(:Star) } = 12
         THEN 'CREATED'
       ELSE 'CHECK_DATABASE'
     END AS status

FOREACH (runOnce IN CASE WHEN status = 'CREATED' THEN [1] ELSE [] END |

  // The Sun and the two regions [1, 6, 7, 10, 11]
  CREATE
    (nSun:SolarFinal:SolarStar {name: "Sun"}),
    (nMainAsteroidBelt:SolarFinal:SolarRegion {name: "Main Asteroid Belt"}),
    (nTransNeptunianRegion:SolarFinal:SolarRegion {name: "Trans-Neptunian Region"})

  // Planets in outward order [2, 3]. Diameters use twice the mean radius, rounded once.
  CREATE
    (nMercury:SolarFinal:SolarPlanet {name: "Mercury", type: "Terrestrial", order: 1, mean_radius_km: 2439.4, diameter_km: 4879}),
    (nVenus:SolarFinal:SolarPlanet {name: "Venus", type: "Terrestrial", order: 2, mean_radius_km: 6051.8, diameter_km: 12104}),
    (nEarth:SolarFinal:SolarPlanet {name: "Earth", type: "Terrestrial", order: 3, mean_radius_km: 6371.0084, diameter_km: 12742}),
    (nMars:SolarFinal:SolarPlanet {name: "Mars", type: "Terrestrial", order: 4, mean_radius_km: 3389.5, diameter_km: 6779}),
    (nJupiter:SolarFinal:SolarPlanet {name: "Jupiter", type: "Gas Giant", order: 5, mean_radius_km: 69911.0, diameter_km: 139822}),
    (nSaturn:SolarFinal:SolarPlanet {name: "Saturn", type: "Gas Giant", order: 6, mean_radius_km: 58232.0, diameter_km: 116464}),
    (nUranus:SolarFinal:SolarPlanet {name: "Uranus", type: "Ice Giant", order: 7, mean_radius_km: 25362.0, diameter_km: 50724}),
    (nNeptune:SolarFinal:SolarPlanet {name: "Neptune", type: "Ice Giant", order: 8, mean_radius_km: 24622.0, diameter_km: 49244})

  // Dwarf planets [3, 6]. They do not belong to the NEXT_PLANET chain.
  CREATE
    (nCeres:SolarFinal:SolarDwarfPlanet {name: "Ceres", orbital_period_years: 4.61, has_known_moons: false}),
    (nPluto:SolarFinal:SolarDwarfPlanet {name: "Pluto", orbital_period_years: 247.92065, mean_radius_km: 1188.3}),
    (nHaumea:SolarFinal:SolarDwarfPlanet {name: "Haumea", orbital_period_years: 284.81}),
    (nMakemake:SolarFinal:SolarDwarfPlanet {name: "Makemake", orbital_period_years: 307.54}),
    (nEris:SolarFinal:SolarDwarfPlanet {name: "Eris", orbital_period_years: 557.56})

  // Selected asteroids and comets [13-17]
  CREATE
    (nVesta:SolarFinal:SolarAsteroid {name: "Vesta"}),
    (nPsyche:SolarFinal:SolarAsteroid {name: "Psyche"}),
    (n1PHalley:SolarFinal:SolarComet {name: "1P/Halley", alias: "Halley's Comet", orbital_period_years: 76.0}),
    (n67PChuryumovGerasimenko:SolarFinal:SolarComet {name: "67P/Churyumov-Gerasimenko"})

  // Moons of Earth and Mars [4, 5, 8]. All radii are in kilometres.
  CREATE
    (nMoon:SolarFinal:SolarMoon {name: "Moon", mean_radius_km: 1737.4}),
    (nPhobos:SolarFinal:SolarMoon {name: "Phobos", mean_radius_km: 11.08}),
    (nDeimos:SolarFinal:SolarMoon {name: "Deimos", mean_radius_km: 6.2})

  // Moons of Jupiter [4, 5, 8]. All radii are in kilometres.
  CREATE
    (nIo:SolarFinal:SolarMoon {name: "Io", mean_radius_km: 1821.49, group_name: "Galilean"}),
    (nEuropa:SolarFinal:SolarMoon {name: "Europa", mean_radius_km: 1560.8, group_name: "Galilean"}),
    (nGanymede:SolarFinal:SolarMoon {name: "Ganymede", mean_radius_km: 2631.2, group_name: "Galilean"}),
    (nCallisto:SolarFinal:SolarMoon {name: "Callisto", mean_radius_km: 2410.3, group_name: "Galilean"}),
    (nAmalthea:SolarFinal:SolarMoon {name: "Amalthea", mean_radius_km: 83.5}),
    (nThebe:SolarFinal:SolarMoon {name: "Thebe", mean_radius_km: 49.3}),
    (nAdrastea:SolarFinal:SolarMoon {name: "Adrastea", mean_radius_km: 8.2}),
    (nMetis:SolarFinal:SolarMoon {name: "Metis", mean_radius_km: 21.5}),
    (nHimalia:SolarFinal:SolarMoon {name: "Himalia", mean_radius_km: 85.0})

  // Moons of Saturn [4, 5, 8]. All radii are in kilometres.
  CREATE
    (nMimas:SolarFinal:SolarMoon {name: "Mimas", mean_radius_km: 198.2}),
    (nEnceladus:SolarFinal:SolarMoon {name: "Enceladus", mean_radius_km: 252.1}),
    (nTethys:SolarFinal:SolarMoon {name: "Tethys", mean_radius_km: 531.1}),
    (nDione:SolarFinal:SolarMoon {name: "Dione", mean_radius_km: 561.4}),
    (nRhea:SolarFinal:SolarMoon {name: "Rhea", mean_radius_km: 763.5}),
    (nTitan:SolarFinal:SolarMoon {name: "Titan", mean_radius_km: 2574.76}),
    (nHyperion:SolarFinal:SolarMoon {name: "Hyperion", mean_radius_km: 135.0}),
    (nIapetus:SolarFinal:SolarMoon {name: "Iapetus", mean_radius_km: 734.3}),
    (nPhoebe:SolarFinal:SolarMoon {name: "Phoebe", mean_radius_km: 106.5}),
    (nJanus:SolarFinal:SolarMoon {name: "Janus", mean_radius_km: 89.2}),
    (nEpimetheus:SolarFinal:SolarMoon {name: "Epimetheus", mean_radius_km: 58.2}),
    (nHelene:SolarFinal:SolarMoon {name: "Helene", mean_radius_km: 18.0}),
    (nAtlas:SolarFinal:SolarMoon {name: "Atlas", mean_radius_km: 15.1}),
    (nPrometheus:SolarFinal:SolarMoon {name: "Prometheus", mean_radius_km: 43.1}),
    (nPandora:SolarFinal:SolarMoon {name: "Pandora", mean_radius_km: 40.6}),
    (nPan:SolarFinal:SolarMoon {name: "Pan", mean_radius_km: 14.0})

  // Moons of Uranus and Neptune [4, 5, 8]. All radii are in kilometres.
  CREATE
    (nAriel:SolarFinal:SolarMoon {name: "Ariel", mean_radius_km: 578.9}),
    (nUmbriel:SolarFinal:SolarMoon {name: "Umbriel", mean_radius_km: 584.7}),
    (nTitania:SolarFinal:SolarMoon {name: "Titania", mean_radius_km: 788.9}),
    (nOberon:SolarFinal:SolarMoon {name: "Oberon", mean_radius_km: 761.4}),
    (nMiranda:SolarFinal:SolarMoon {name: "Miranda", mean_radius_km: 235.8}),
    (nTriton:SolarFinal:SolarMoon {name: "Triton", mean_radius_km: 1352.6, retrograde: true}),
    (nNereid:SolarFinal:SolarMoon {name: "Nereid", mean_radius_km: 170.0}),
    (nNaiad:SolarFinal:SolarMoon {name: "Naiad", mean_radius_km: 29.0}),
    (nThalassa:SolarFinal:SolarMoon {name: "Thalassa", mean_radius_km: 40.0}),
    (nDespina:SolarFinal:SolarMoon {name: "Despina", mean_radius_km: 74.0}),
    (nGalatea:SolarFinal:SolarMoon {name: "Galatea", mean_radius_km: 79.0}),
    (nLarissa:SolarFinal:SolarMoon {name: "Larissa", mean_radius_km: 96.0}),
    (nProteus:SolarFinal:SolarMoon {name: "Proteus", mean_radius_km: 208.0})

  // Moons of Pluto [4, 5, 8]. All radii are in kilometres.
  CREATE
    (nCharon:SolarFinal:SolarMoon {name: "Charon", mean_radius_km: 606.0}),
    (nNix:SolarFinal:SolarMoon {name: "Nix", mean_radius_km: 18.0}),
    (nHydra:SolarFinal:SolarMoon {name: "Hydra", mean_radius_km: 18.5}),
    (nKerberos:SolarFinal:SolarMoon {name: "Kerberos", mean_radius_km: 6.0}),
    (nStyx:SolarFinal:SolarMoon {name: "Styx", mean_radius_km: 5.2})

  // Additional moons [4, 9, 10, 12]. Missing radii are left unset.
  CREATE
    (nNamaka:SolarFinal:SolarMoon {name: "Namaka", relative_orbit: "inner"}),
    (nHiiaka:SolarFinal:SolarMoon {name: "Hi'iaka", relative_orbit: "outer"}),
    (nMK2:SolarFinal:SolarMoon {name: "MK 2", designation: "S/2015 (136472) 1"}),
    (nDysnomia:SolarFinal:SolarMoon {name: "Dysnomia"})

  // Planets, dwarf planets, asteroids and comets directly orbit the Sun.
  CREATE
    (nMercury)-[:ORBITS {source: "explicit"}]->(nSun),
    (nVenus)-[:ORBITS {source: "explicit"}]->(nSun),
    (nEarth)-[:ORBITS {source: "explicit"}]->(nSun),
    (nMars)-[:ORBITS {source: "explicit"}]->(nSun),
    (nJupiter)-[:ORBITS {source: "explicit"}]->(nSun),
    (nSaturn)-[:ORBITS {source: "explicit"}]->(nSun),
    (nUranus)-[:ORBITS {source: "explicit"}]->(nSun),
    (nNeptune)-[:ORBITS {source: "explicit"}]->(nSun),
    (nCeres)-[:ORBITS {source: "explicit"}]->(nSun),
    (nPluto)-[:ORBITS {source: "explicit"}]->(nSun),
    (nHaumea)-[:ORBITS {source: "explicit"}]->(nSun),
    (nMakemake)-[:ORBITS {source: "explicit"}]->(nSun),
    (nEris)-[:ORBITS {source: "explicit"}]->(nSun),
    (nVesta)-[:ORBITS {source: "explicit"}]->(nSun),
    (nPsyche)-[:ORBITS {source: "explicit"}]->(nSun),
    (n1PHalley)-[:ORBITS {source: "explicit"}]->(nSun),
    (n67PChuryumovGerasimenko)-[:ORBITS {source: "explicit"}]->(nSun)

  // Move outward one planet at a time. This relation does not describe an orbit.
  CREATE
    (nMercury)-[:NEXT_PLANET {source: "explicit"}]->(nVenus),
    (nVenus)-[:NEXT_PLANET {source: "explicit"}]->(nEarth),
    (nEarth)-[:NEXT_PLANET {source: "explicit"}]->(nMars),
    (nMars)-[:NEXT_PLANET {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:NEXT_PLANET {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:NEXT_PLANET {source: "explicit"}]->(nUranus),
    (nUranus)-[:NEXT_PLANET {source: "explicit"}]->(nNeptune)

  // Regional membership is separate from orbital motion.
  CREATE
    (nCeres)-[:IN_REGION {source: "explicit"}]->(nMainAsteroidBelt),
    (nPluto)-[:IN_REGION {source: "explicit"}]->(nTransNeptunianRegion),
    (nHaumea)-[:IN_REGION {source: "explicit"}]->(nTransNeptunianRegion),
    (nMakemake)-[:IN_REGION {source: "explicit"}]->(nTransNeptunianRegion),
    (nEris)-[:IN_REGION {source: "explicit"}]->(nTransNeptunianRegion),
    (nVesta)-[:IN_REGION {source: "explicit"}]->(nMainAsteroidBelt),
    (nPsyche)-[:IN_REGION {source: "explicit"}]->(nMainAsteroidBelt)

  // Earth system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nMoon)-[:ORBITS {source: "explicit"}]->(nEarth),
    (nEarth)-[:HAS_MOON {source: "explicit"}]->(nMoon)

  // Mars system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nPhobos)-[:ORBITS {source: "explicit"}]->(nMars),
    (nMars)-[:HAS_MOON {source: "explicit"}]->(nPhobos),
    (nDeimos)-[:ORBITS {source: "explicit"}]->(nMars),
    (nMars)-[:HAS_MOON {source: "explicit"}]->(nDeimos)

  // Jupiter system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nIo)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nIo),
    (nEuropa)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nEuropa),
    (nGanymede)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nGanymede),
    (nCallisto)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nCallisto),
    (nAmalthea)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nAmalthea),
    (nThebe)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nThebe),
    (nAdrastea)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nAdrastea),
    (nMetis)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nMetis),
    (nHimalia)-[:ORBITS {source: "explicit"}]->(nJupiter),
    (nJupiter)-[:HAS_MOON {source: "explicit"}]->(nHimalia)

  // Saturn system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nMimas)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nMimas),
    (nEnceladus)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nEnceladus),
    (nTethys)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nTethys),
    (nDione)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nDione),
    (nRhea)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nRhea),
    (nTitan)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nTitan),
    (nHyperion)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nHyperion),
    (nIapetus)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nIapetus),
    (nPhoebe)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nPhoebe),
    (nJanus)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nJanus),
    (nEpimetheus)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nEpimetheus),
    (nHelene)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nHelene),
    (nAtlas)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nAtlas),
    (nPrometheus)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nPrometheus),
    (nPandora)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nPandora),
    (nPan)-[:ORBITS {source: "explicit"}]->(nSaturn),
    (nSaturn)-[:HAS_MOON {source: "explicit"}]->(nPan)

  // Uranus system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nAriel)-[:ORBITS {source: "explicit"}]->(nUranus),
    (nUranus)-[:HAS_MOON {source: "explicit"}]->(nAriel),
    (nUmbriel)-[:ORBITS {source: "explicit"}]->(nUranus),
    (nUranus)-[:HAS_MOON {source: "explicit"}]->(nUmbriel),
    (nTitania)-[:ORBITS {source: "explicit"}]->(nUranus),
    (nUranus)-[:HAS_MOON {source: "explicit"}]->(nTitania),
    (nOberon)-[:ORBITS {source: "explicit"}]->(nUranus),
    (nUranus)-[:HAS_MOON {source: "explicit"}]->(nOberon),
    (nMiranda)-[:ORBITS {source: "explicit"}]->(nUranus),
    (nUranus)-[:HAS_MOON {source: "explicit"}]->(nMiranda)

  // Neptune system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nTriton)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nTriton),
    (nNereid)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nNereid),
    (nNaiad)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nNaiad),
    (nThalassa)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nThalassa),
    (nDespina)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nDespina),
    (nGalatea)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nGalatea),
    (nLarissa)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nLarissa),
    (nProteus)-[:ORBITS {source: "explicit"}]->(nNeptune),
    (nNeptune)-[:HAS_MOON {source: "explicit"}]->(nProteus)

  // Pluto system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nCharon)-[:ORBITS {source: "explicit"}]->(nPluto),
    (nPluto)-[:HAS_MOON {source: "explicit"}]->(nCharon),
    (nNix)-[:ORBITS {source: "explicit"}]->(nPluto),
    (nPluto)-[:HAS_MOON {source: "explicit"}]->(nNix),
    (nHydra)-[:ORBITS {source: "explicit"}]->(nPluto),
    (nPluto)-[:HAS_MOON {source: "explicit"}]->(nHydra),
    (nKerberos)-[:ORBITS {source: "explicit"}]->(nPluto),
    (nPluto)-[:HAS_MOON {source: "explicit"}]->(nKerberos),
    (nStyx)-[:ORBITS {source: "explicit"}]->(nPluto),
    (nPluto)-[:HAS_MOON {source: "explicit"}]->(nStyx)

  // Haumea system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nNamaka)-[:ORBITS {source: "explicit"}]->(nHaumea),
    (nHaumea)-[:HAS_MOON {source: "explicit"}]->(nNamaka),
    (nHiiaka)-[:ORBITS {source: "explicit"}]->(nHaumea),
    (nHaumea)-[:HAS_MOON {source: "explicit"}]->(nHiiaka)

  // Makemake system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nMK2)-[:ORBITS {source: "explicit"}]->(nMakemake),
    (nMakemake)-[:HAS_MOON {source: "explicit"}]->(nMK2)

  // Eris system. ORBITS goes from moon to host. HAS_MOON goes back.
  CREATE
    (nDysnomia)-[:ORBITS {source: "explicit"}]->(nEris),
    (nEris)-[:HAS_MOON {source: "explicit"}]->(nDysnomia)

)

// Only count the final project's nodes and explicit edges, including on a repeat run.
WITH status
OPTIONAL MATCH (body:SolarFinal)
WITH status, count(body) AS node_count
OPTIONAL MATCH (:SolarFinal)-[rel {source: 'explicit'}]->(:SolarFinal)
RETURN status,
       node_count AS nodes,
       count(rel) AS relationships,
       count(CASE WHEN type(rel) = 'ORBITS' THEN 1 END) AS orbits,
       count(CASE WHEN type(rel) = 'HAS_MOON' THEN 1 END) AS has_moon,
       count(CASE WHEN type(rel) = 'NEXT_PLANET' THEN 1 END) AS next_planet,
       count(CASE WHEN type(rel) = 'IN_REGION' THEN 1 END) AS in_region;


// INF 528 | Solar System GraphRAG | 02 | Native Neo4j ontology
// Run this whole statement after 01_create_lpg.cypher. No APOC required.
// Each object gets one most specific class. SUBCLASS_OF points from child to parent.
// The two regions are entities, but they are not celestial bodies.
MATCH (n:SolarFinal) WHERE NOT n:Class
WITH collect(n) AS objects
WITH objects,
     COUNT { (:SolarFinal)-[:ORBITS {source:'explicit'}]->(:SolarFinal) } AS orbits,
     COUNT { (:SolarFinal)-[:HAS_MOON {source:'explicit'}]->(:SolarFinal) } AS moons,
     COUNT { (:SolarFinal)-[:NEXT_PLANET {source:'explicit'}]->(:SolarFinal) } AS nexts,
     COUNT { (:SolarFinal)-[:IN_REGION {source:'explicit'}]->(:SolarFinal) } AS regions,
     COUNT { (:SolarFinal:Class) } AS oldClasses,
     COUNT { (:SolarFinal)-[:INSTANCE_OF]->(:SolarFinal:Class) } AS oldInstances,
     COUNT { (:SolarFinal:Class)-[:SUBCLASS_OF]->(:SolarFinal:Class) } AS oldLinks
WITH objects, orbits + moons + nexts + regions AS lpgEdges,
     CASE
       WHEN size(objects) <> 70 OR orbits <> 67 OR moons <> 50 OR nexts <> 7 OR regions <> 7
         THEN 'CHECK_LPG'
       WHEN oldClasses = 12 AND oldInstances = 70 AND oldLinks = 11 THEN 'ALREADY_PRESENT'
       WHEN oldClasses > 0 OR oldInstances > 0 OR oldLinks > 0 THEN 'CHECK_ONTOLOGY'
       WHEN NOT all(x IN objects WHERE x:SolarStar OR x:SolarRegion OR x:SolarDwarfPlanet
            OR x:SolarMoon OR x:SolarAsteroid OR x:SolarComet
            OR (x:SolarPlanet AND coalesce(x.type,'') IN ['Terrestrial','Gas Giant','Ice Giant']))
         THEN 'CHECK_LPG'
       ELSE 'CREATED'
     END AS status
FOREACH (once IN CASE WHEN status = 'CREATED' THEN [1] ELSE [] END |
  CREATE (root:SolarFinal:Class {name:'SolarSystemEntity'})
  CREATE (body:SolarFinal:Class {name:'CelestialBody'})-[:SUBCLASS_OF {source:'explicit'}]->(root)
  CREATE (region:SolarFinal:Class {name:'Region'})-[:SUBCLASS_OF {source:'explicit'}]->(root)
  CREATE (star:SolarFinal:Class {name:'Star'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (planet:SolarFinal:Class {name:'Planet'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (dwarf:SolarFinal:Class {name:'DwarfPlanet'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (moon:SolarFinal:Class {name:'Moon'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (asteroid:SolarFinal:Class {name:'Asteroid'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (comet:SolarFinal:Class {name:'Comet'})-[:SUBCLASS_OF {source:'explicit'}]->(body)
  CREATE (rock:SolarFinal:Class {name:'TerrestrialPlanet'})-[:SUBCLASS_OF {source:'explicit'}]->(planet)
  CREATE (gas:SolarFinal:Class {name:'GasGiant'})-[:SUBCLASS_OF {source:'explicit'}]->(planet)
  CREATE (ice:SolarFinal:Class {name:'IceGiant'})-[:SUBCLASS_OF {source:'explicit'}]->(planet)
  FOREACH (n IN [x IN objects WHERE x:SolarStar] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(star))
  FOREACH (n IN [x IN objects WHERE x:SolarRegion] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(region))
  FOREACH (n IN [x IN objects WHERE x:SolarDwarfPlanet] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(dwarf))
  FOREACH (n IN [x IN objects WHERE x:SolarMoon] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(moon))
  FOREACH (n IN [x IN objects WHERE x:SolarAsteroid] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(asteroid))
  FOREACH (n IN [x IN objects WHERE x:SolarComet] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(comet))
  FOREACH (n IN [x IN objects WHERE x:SolarPlanet AND x.type='Terrestrial'] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(rock))
  FOREACH (n IN [x IN objects WHERE x:SolarPlanet AND x.type='Gas Giant'] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(gas))
  FOREACH (n IN [x IN objects WHERE x:SolarPlanet AND x.type='Ice Giant'] |
    CREATE (n)-[:INSTANCE_OF {source:'explicit'}]->(ice))
)
WITH status, size(objects) AS lpg_nodes, lpgEdges AS lpg_relationships
RETURN status, lpg_nodes, lpg_relationships,
       COUNT { (:SolarFinal:Class) } AS classes,
       COUNT { (:SolarFinal:Class)-[:SUBCLASS_OF]->(:SolarFinal:Class) } AS subclass_of,
       COUNT { (:SolarFinal)-[:INSTANCE_OF]->(:SolarFinal:Class) } AS instance_of,
       COUNT { (x:SolarFinal) WHERE NOT x:Class AND
               COUNT { (x)-[:INSTANCE_OF]->(:SolarFinal:Class) } <> 1 } AS classification_errors;


// INF 528 | Solar System GraphRAG | 03 | Three chained inference rules
// Run the entire statement after 02_create_ontology.cypher.
// Check this edition of the explicit graph first. Never write to Assignment 4.
MATCH (m:SolarFinal:SolarMoon)-[:ORBITS {source:'explicit'}]->(h:SolarFinal)
      -[:ORBITS {source:'explicit'}]->(:SolarFinal:SolarStar {name:'Sun'})
MATCH (h)-[:INSTANCE_OF {source:'explicit'}]->(kind:SolarFinal:Class)
WHERE (h:SolarPlanet AND kind.name IN ['TerrestrialPlanet','GasGiant','IceGiant'])
   OR (h:SolarDwarfPlanet AND kind.name = 'DwarfPlanet')
WITH count(*) AS paths, count(DISTINCT m) AS moons,
     count(CASE WHEN EXISTS {
       (kind)-[:SUBCLASS_OF {source:'explicit'}]->(:SolarFinal:Class {name:'Planet'})
     } THEN 1 END) AS viaPlanet
OPTIONAL MATCH (:SolarFinal)-[old:ORBITS_SUN_INDIRECTLY|ORBITS_SUN_VIA_CLASS]->(:SolarFinal)
WITH paths, moons, viaPlanet, count(old) AS previous,
     collect(CASE WHEN old.inferred = true AND old.source = 'inferred' THEN old.rule END) AS rules
WITH CASE
       WHEN paths <> 50 OR moons <> 50 OR viaPlanet <> 41
         OR COUNT { (:SolarFinal:SolarMoon) } <> 50 THEN 'CHECK_INPUT'
       WHEN previous = 0 THEN 'CREATED'
       WHEN previous = 141 AND size([v IN rules WHERE v = 'R1']) = 50
         AND size([v IN rules WHERE v = 'R2']) = 50
         AND size([v IN rules WHERE v = 'R3']) = 41 THEN 'ALREADY_PRESENT'
       ELSE 'CHECK_INFERENCE'
     END AS status
// R1. A moon orbits the Sun indirectly through its immediate host.
CALL (status) {
  MATCH (m:SolarFinal:SolarMoon)-[:ORBITS {source:'explicit'}]->(h:SolarFinal)
        -[:ORBITS {source:'explicit'}]->(sun:SolarFinal:SolarStar {name:'Sun'})
  WHERE status = 'CREATED' AND (h:SolarPlanet OR h:SolarDwarfPlanet)
  CREATE (m)-[:ORBITS_SUN_INDIRECTLY {
    inferred:true, source:'inferred', rule:'R1', via:h.name
  }]->(sun)
}
// R2. Use the host recorded by R1 to identify its most specific class.
CALL (status) {
  MATCH (m:SolarFinal:SolarMoon)-[r1:ORBITS_SUN_INDIRECTLY {inferred:true,rule:'R1'}]->
        (:SolarFinal:SolarStar {name:'Sun'})
  MATCH (m)-[:ORBITS {source:'explicit'}]->(h:SolarFinal)
        -[:INSTANCE_OF {source:'explicit'}]->(kind:SolarFinal:Class)
  WHERE status = 'CREATED' AND h.name = r1.via
  CREATE (m)-[:ORBITS_SUN_VIA_CLASS {
    inferred:true, source:'inferred', rule:'R2', via:r1.via
  }]->(kind)
}
// R3. Generalise only a host class declared to be a subclass of Planet.
// DwarfPlanet is a sibling of Planet, so Pluto's moons do not qualify.
CALL (status) {
  MATCH (m:SolarFinal:SolarMoon)-[r2:ORBITS_SUN_VIA_CLASS {inferred:true,rule:'R2'}]->
        (kind:SolarFinal:Class)-[:SUBCLASS_OF {source:'explicit'}]->
        (planet:SolarFinal:Class {name:'Planet'})
  WHERE status = 'CREATED'
  CREATE (m)-[:ORBITS_SUN_VIA_CLASS {
    inferred:true, source:'inferred', rule:'R3', via:r2.via, via_class:kind.name
  }]->(planet)
}
WITH status
OPTIONAL MATCH (:SolarFinal:SolarMoon)-[r:ORBITS_SUN_INDIRECTLY|ORBITS_SUN_VIA_CLASS]->(:SolarFinal)
WHERE r.inferred = true AND r.source = 'inferred'
RETURN status, count(CASE WHEN r.rule = 'R1' THEN 1 END) AS r1,
       count(CASE WHEN r.rule = 'R2' THEN 1 END) AS r2,
       count(CASE WHEN r.rule = 'R3' THEN 1 END) AS r3,
       count(r) AS total_inferred;


// INF 528 | Solar System GraphRAG | 04 | Read-only check after 03_inference.cypher
// Check each moon against the explicit graph, independently of the stored deductions.
// Only the two rule relationship types on the final project are in scope.
MATCH (m:SolarFinal:SolarMoon)
WITH m, COLLECT {
  MATCH (m)-[:ORBITS {source:'explicit'}]->(h:SolarFinal)
        -[:ORBITS {source:'explicit'}]->(s:SolarFinal:SolarStar {name:'Sun'})
  MATCH (h)-[:INSTANCE_OF {source:'explicit'}]->(k:SolarFinal:Class)
  WHERE (h:SolarPlanet AND k.name IN ['GasGiant','IceGiant','TerrestrialPlanet'])
     OR (h:SolarDwarfPlanet AND k.name = 'DwarfPlanet')
  RETURN {host:h, sun:s, kind:k}
} AS facts,
[(m)-[r:ORBITS_SUN_INDIRECTLY|ORBITS_SUN_VIA_CLASS]->() | r] AS links
WITH m, size(facts) AS paths, facts[0].host AS h, facts[0].sun AS sun,
     facts[0].kind AS k, links,
     [r IN links WHERE r.rule='R1'] AS r1,
     [r IN links WHERE r.rule='R2'] AS r2,
     [r IN links WHERE r.rule='R3'] AS r3
WITH m, links, r1, r2, r3,
     CASE WHEN paths = 1
       AND all(r IN links WHERE r.inferred = true AND r.source='inferred' AND r.via=h.name)
       AND size(links) = size(r1) + size(r2) + size(r3)
       AND size(r1) = 1 AND type(r1[0])='ORBITS_SUN_INDIRECTLY' AND endNode(r1[0])=sun
       AND size(r2) = 1 AND type(r2[0])='ORBITS_SUN_VIA_CLASS' AND endNode(r2[0])=k
       AND (
         (h:SolarDwarfPlanet AND size(r3)=0)
         OR (h:SolarPlanet AND size(r3)=1 AND type(r3[0])='ORBITS_SUN_VIA_CLASS'
             AND r3[0].via_class=k.name AND EXISTS {
               MATCH (k)-[:SUBCLASS_OF {source:'explicit'}]->(p:SolarFinal:Class {name:'Planet'})
               WHERE endNode(r3[0])=p
             })
       ) THEN true ELSE false END AS valid
WITH count(m) AS moons, count(DISTINCT m.name) AS names,
     sum(size(r1)) AS R1, sum(size(r2)) AS R2, sum(size(r3)) AS R3,
     sum(size(links)) AS checked,
     collect(CASE WHEN NOT valid THEN coalesce(m.name,'(unnamed)') END) AS failed_moons
WITH *, COUNT {
  (a)-[:ORBITS_SUN_INDIRECTLY|ORBITS_SUN_VIA_CLASS]->(b)
  WHERE a:SolarFinal OR b:SolarFinal
} AS total_inferred
RETURN CASE WHEN moons=50 AND names=50 AND R1=50 AND R2=50 AND R3=41
                 AND checked=141 AND total_inferred=141 AND size(failed_moons)=0
            THEN 'PASS' ELSE 'CHECK' END AS status,
       moons, R1, R2, R3, total_inferred, failed_moons;


// Execute the two statements separately, after the baseline profiles.
CREATE RANGE INDEX solar_moon_name IF NOT EXISTS FOR (m:SolarMoon) ON (m.name);
CREATE RANGE INDEX solar_planet_name IF NOT EXISTS FOR (p:SolarPlanet) ON (p.name);

// External properties and relationships from the archived Wikidata snapshot.
UNWIND [
{name: "Ceres", label: "SolarDwarfPlanet", qid: "Q596", attrs: {wikidata_id: "Q596", wd_url: "https://www.wikidata.org/wiki/Q596", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Ceres%20-%20RC3%20-%20Haulani%20Crater%20%2822381131691%29%20%28cropped%29.jpg"
], wd_commons_categories: [
"Ceres (dwarf planet)"
], wd_freebase_ids: [
"/m/0dv9zp"
]}},
{name: "Earth", label: "SolarPlanet", qid: "Q2", attrs: {wikidata_id: "Q2", wd_url: "https://www.wikidata.org/wiki/Q2", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P528",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Meteosat-12-fci-march-equinox-2025-noon.jpg"
], wd_commons_categories: [
"Earth"
], wd_catalog_codes: [
"806.4616.0110"
], wd_freebase_ids: [
"/m/02j71"
]}},
{name: "Eris", label: "SolarDwarfPlanet", qid: "Q611", attrs: {wikidata_id: "Q611", wd_url: "https://www.wikidata.org/wiki/Q611", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Eris%20and%20dysnomia.jpg"
], wd_commons_categories: [
"136199 Eris"
], wd_freebase_ids: [
"/m/0gb731"
]}},
{name: "Europa", label: "SolarMoon", qid: "Q3143", attrs: {wikidata_id: "Q3143", wd_url: "https://www.wikidata.org/wiki/Q3143", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Europa-moon.jpg"
], wd_commons_categories: [
"Europa (moon)"
], wd_freebase_ids: [
"/m/0bv05"
]}},
{name: "Haumea", label: "SolarDwarfPlanet", qid: "Q601", attrs: {wikidata_id: "Q601", wd_url: "https://www.wikidata.org/wiki/Q601", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Haumea%20Hubble.png"
], wd_commons_categories: [
"136108 Haumea"
], wd_freebase_ids: [
"/m/074hkr"
]}},
{name: "Jupiter", label: "SolarPlanet", qid: "Q319", attrs: {wikidata_id: "Q319", wd_url: "https://www.wikidata.org/wiki/Q319", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Jupiter%20OPAL%202024.png"
], wd_commons_categories: [
"Jupiter (planet)"
], wd_freebase_ids: [
"/m/09q84"
]}},
{name: "Makemake", label: "SolarDwarfPlanet", qid: "Q604", attrs: {wikidata_id: "Q604", wd_url: "https://www.wikidata.org/wiki/Q604", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Makemake%20with%20moon.png"
], wd_commons_categories: [
"136472 Makemake"
], wd_freebase_ids: [
"/m/074z2n"
]}},
{name: "Mars", label: "SolarPlanet", qid: "Q111", attrs: {wikidata_id: "Q111", wd_url: "https://www.wikidata.org/wiki/Q111", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Mars%20-%20August%2030%202021%20-%20Flickr%20-%20Kevin%20M.%20Gill.png"
], wd_commons_categories: [
"Mars (planet)"
], wd_freebase_ids: [
"/m/09cws"
]}},
{name: "Mercury", label: "SolarPlanet", qid: "Q308", attrs: {wikidata_id: "Q308", wd_url: "https://www.wikidata.org/wiki/Q308", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Mercury%20in%20color%20-%20Prockter07%20centered.jpg"
], wd_commons_categories: [
"Mercury (planet)"
], wd_freebase_ids: [
"/m/09cy8"
]}},
{name: "Neptune", label: "SolarPlanet", qid: "Q332", attrs: {wikidata_id: "Q332", wd_url: "https://www.wikidata.org/wiki/Q332", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Neptune%20Voyager2%20color%20calibrated.png"
], wd_commons_categories: [
"Neptune (planet)"
], wd_freebase_ids: [
"/m/0c31h"
]}},
{name: "Pluto", label: "SolarDwarfPlanet", qid: "Q339", attrs: {wikidata_id: "Q339", wd_url: "https://www.wikidata.org/wiki/Q339", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Pluto%20in%20True%20Color%20-%20High-Res.jpg"
], wd_commons_categories: [
"134340 Pluto"
], wd_freebase_ids: [
"/m/0c3qy"
]}},
{name: "Saturn", label: "SolarPlanet", qid: "Q193", attrs: {wikidata_id: "Q193", wd_url: "https://www.wikidata.org/wiki/Q193", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/8423%2020181%201saturn2016.jpg"
], wd_commons_categories: [
"Saturn (planet)"
], wd_freebase_ids: [
"/m/0c3s8"
]}},
{name: "Sun", label: "SolarStar", qid: "Q525", attrs: {wikidata_id: "Q525", wd_url: "https://www.wikidata.org/wiki/Q525", wd_source: "wikidata", wd_property_ids: [
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/The%20Sun%20in%20white%20light.jpg"
], wd_commons_categories: [
"Sun"
], wd_freebase_ids: [
"/m/06m_p"
]}},
{name: "Uranus", label: "SolarPlanet", qid: "Q324", attrs: {wikidata_id: "Q324", wd_url: "https://www.wikidata.org/wiki/Q324", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P61",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/Uranus%20Voyager2%20color%20calibrated.png"
], wd_commons_categories: [
"Uranus (planet)"
], wd_freebase_ids: [
"/m/0c3ss"
]}},
{name: "Venus", label: "SolarPlanet", qid: "Q313", attrs: {wikidata_id: "Q313", wd_url: "https://www.wikidata.org/wiki/Q313", wd_source: "wikidata", wd_property_ids: [
"P138",
"P18",
"P373",
"P646"
], wd_images: [
"http://commons.wikimedia.org/wiki/Special:FilePath/PIA23791-Venus-RealAndEnhancedContrastViews-20200608%20%28cropped%29.jpg"
], wd_commons_categories: [
"Venus (planet)"
], wd_freebase_ids: [
"/m/09bcm"
]}}
] AS row
MATCH (n:SolarFinal {name:row.name}) WHERE row.label IN labels(n)
SET n += row.attrs RETURN count(n) AS enriched;
UNWIND [
{qid: "Q596", pid: "P61", target: "Q14280", title: "Giuseppe Piazzi"},
{qid: "Q611", pid: "P61", target: "Q298913", title: "Michael E. Brown"},
{qid: "Q611", pid: "P61", target: "Q453758", title: "David L. Rabinowitz"},
{qid: "Q611", pid: "P61", target: "Q499195", title: "Chadwick Trujillo"},
{qid: "Q3143", pid: "P61", target: "Q76684", title: "Simon Marius"},
{qid: "Q3143", pid: "P61", target: "Q307", title: "Galileo Galilei"},
{qid: "Q601", pid: "P61", target: "Q53951917", title: "Pablo Santos-Sanz"},
{qid: "Q604", pid: "P61", target: "Q298913", title: "Michael E. Brown"},
{qid: "Q604", pid: "P61", target: "Q453758", title: "David L. Rabinowitz"},
{qid: "Q604", pid: "P61", target: "Q499195", title: "Chadwick Trujillo"},
{qid: "Q332", pid: "P61", target: "Q104154", title: "Urbain Le Verrier"},
{qid: "Q332", pid: "P61", target: "Q155013", title: "Heinrich Louis d'Arrest"},
{qid: "Q332", pid: "P61", target: "Q76431", title: "Johann Gottfried Galle"},
{qid: "Q332", pid: "P61", target: "Q20015", title: "John Couch Adams"},
{qid: "Q339", pid: "P61", target: "Q190232", title: "Clyde Tombaugh"},
{qid: "Q324", pid: "P61", target: "Q14277", title: "William Herschel"}
] AS row
MATCH (n:SolarFinal {wikidata_id:row.qid})
MERGE (t:SolarWikidataEntity {wikidata_id:row.target})
SET t.name=row.title, t.source='wikidata'
MERGE (n)-[r:WD_DISCOVERED_BY {source:'wikidata'}]->(t)
SET r.pid=row.pid RETURN count(r) AS links;
UNWIND [
{qid: "Q596", pid: "P138", target: "Q32102", title: "Ceres"},
{qid: "Q2", pid: "P138", target: "Q11081619", title: "land"},
{qid: "Q2", pid: "P138", target: "Q838611", title: "ball"},
{qid: "Q2", pid: "P138", target: "Q36133", title: "soil"},
{qid: "Q611", pid: "P138", target: "Q140001", title: "Eris"},
{qid: "Q3143", pid: "P138", target: "Q165170", title: "Europa"},
{qid: "Q601", pid: "P138", target: "Q1514359", title: "Haumea"},
{qid: "Q319", pid: "P138", target: "Q4649", title: "Jupiter"},
{qid: "Q604", pid: "P138", target: "Q233674", title: "Makemake"},
{qid: "Q111", pid: "P138", target: "Q112", title: "Mars"},
{qid: "Q308", pid: "P138", target: "Q1150", title: "Mercury"},
{qid: "Q308", pid: "P138", target: "Q41484", title: "Hermes"},
{qid: "Q332", pid: "P138", target: "Q3954", title: "Neptune"},
{qid: "Q339", pid: "P138", target: "Q152262", title: "Pluto"},
{qid: "Q193", pid: "P138", target: "Q134388", title: "Saturn"},
{qid: "Q193", pid: "P138", target: "Q218652", title: "Wu Xing"},
{qid: "Q324", pid: "P138", target: "Q104002", title: "Urania"},
{qid: "Q324", pid: "P138", target: "Q79999", title: "Uranus"},
{qid: "Q313", pid: "P138", target: "Q47652", title: "Venus"}
] AS row
MATCH (n:SolarFinal {wikidata_id:row.qid})
MERGE (t:SolarWikidataEntity {wikidata_id:row.target})
SET t.name=row.title, t.source='wikidata'
MERGE (n)-[r:WD_NAMED_AFTER {source:'wikidata'}]->(t)
SET r.pid=row.pid RETURN count(r) AS links;
RETURN COUNT { (:SolarFinal) } AS core, COUNT { (:SolarWikidataEntity) } AS external,
COUNT { (:SolarFinal)-[]->(:SolarFinal) } AS internal_links,
COUNT { (:SolarFinal)-[{source:'wikidata'}]->(:SolarWikidataEntity) } AS external_links;

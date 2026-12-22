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

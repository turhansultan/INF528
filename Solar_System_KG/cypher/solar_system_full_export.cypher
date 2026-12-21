// ============================================================================
// INF 528 - Final Project - Complete Reproducible Neo4j Cypher Export
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// Parts:
//   A. Scaled Pure LPG (36 domain nodes, 59 explicit relationships)
//   B. 3-Level RDFS Ontology Layer + INSTANCE_OF links (mirrors rdflib-neo4j)
//   C. 3 Chained Cypher Inference Rules (inferred: true)
//   D. Live Wikidata Knowledge Base Enrichment (source: 'wikidata')
//   E. Neo4j Range Indexes for Query Performance Optimization
// ============================================================================


// ============================================================================
// INF 528 - Final Project - Stage 1: Scaled Pure Labeled Property Graph (LPG)
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// 36 Domain Nodes: 1 Star, 8 Planets, 2 DwarfPlanets, 12 Moons, 4 Regions, 9 SpaceMissions
// 59 Explicit Relationships: 22 ORBITS, 10 LOCATED_IN, 24 EXPLORED, 3 NEXT_REGION
// ============================================================================

// 1. Star (1)
CREATE (sun:Star {
    name: 'Sun',
    spectral_type: 'G2V',
    diameter_km: 1392700,
    mass_earth: 332950.0,
    age_billion_years: 4.6,
    description: 'G-type main-sequence star at the center of the Solar System'
})

// 2. Planets (8) — moon totals aligned with 2026 Wikipedia counts
CREATE (mercury:Planet {name: 'Mercury', planet_type: 'Terrestrial', order_from_sun: 1, distance_au: 0.39, diameter_km: 4879, orbital_period_days: 88.0, has_rings: false, known_moons_total: 0})
CREATE (venus:Planet {name: 'Venus', planet_type: 'Terrestrial', order_from_sun: 2, distance_au: 0.72, diameter_km: 12104, orbital_period_days: 224.7, has_rings: false, known_moons_total: 0})
CREATE (earth:Planet {name: 'Earth', planet_type: 'Terrestrial', order_from_sun: 3, distance_au: 1.00, diameter_km: 12742, orbital_period_days: 365.25, has_rings: false, known_moons_total: 1})
CREATE (mars:Planet {name: 'Mars', planet_type: 'Terrestrial', order_from_sun: 4, distance_au: 1.52, diameter_km: 6779, orbital_period_days: 687.0, has_rings: false, known_moons_total: 2})
CREATE (jupiter:Planet {name: 'Jupiter', planet_type: 'Gas Giant', order_from_sun: 5, distance_au: 5.20, diameter_km: 139820, orbital_period_days: 4332.6, has_rings: true, known_moons_total: 115})
CREATE (saturn:Planet {name: 'Saturn', planet_type: 'Gas Giant', order_from_sun: 6, distance_au: 9.58, diameter_km: 116460, orbital_period_days: 10759.2, has_rings: true, known_moons_total: 293})
CREATE (uranus:Planet {name: 'Uranus', planet_type: 'Ice Giant', order_from_sun: 7, distance_au: 19.20, diameter_km: 50724, orbital_period_days: 30688.5, has_rings: true, known_moons_total: 29})
CREATE (neptune:Planet {name: 'Neptune', planet_type: 'Ice Giant', order_from_sun: 8, distance_au: 30.05, diameter_km: 49244, orbital_period_days: 60182.0, has_rings: true, known_moons_total: 16})

// 3. Dwarf Planets (2)
CREATE (ceres:DwarfPlanet {name: 'Ceres', distance_au: 2.77, diameter_km: 939, orbital_period_days: 1680.0, discovery_year: 1801})
CREATE (pluto:DwarfPlanet {name: 'Pluto', distance_au: 39.48, diameter_km: 2377, orbital_period_days: 90560.0, discovery_year: 1930})

// 4. Moons (12)
CREATE (moon:Moon {name: 'Moon', diameter_km: 3474, orbital_period_days: 27.3, discovery_year: 0, notable_feature: 'Only natural satellite of Earth and only celestial body visited by humans'})
CREATE (phobos:Moon {name: 'Phobos', diameter_km: 22.5, orbital_period_days: 0.32, discovery_year: 1877, notable_feature: 'Larger and closer of Mars two moons'})
CREATE (deimos:Moon {name: 'Deimos', diameter_km: 12.4, orbital_period_days: 1.26, discovery_year: 1877, notable_feature: 'Smaller and outer moon of Mars'})
CREATE (io:Moon {name: 'Io', diameter_km: 3643, orbital_period_days: 1.77, discovery_year: 1610, notable_feature: 'Most volcanically active body in the Solar System'})
CREATE (europa:Moon {name: 'Europa', diameter_km: 3122, orbital_period_days: 3.55, discovery_year: 1610, notable_feature: 'Icy crust covering a subsurface liquid water ocean'})
CREATE (ganymede:Moon {name: 'Ganymede', diameter_km: 5268, orbital_period_days: 7.15, discovery_year: 1610, notable_feature: 'Largest moon in the Solar System, larger than Mercury'})
CREATE (callisto:Moon {name: 'Callisto', diameter_km: 4821, orbital_period_days: 16.69, discovery_year: 1610, notable_feature: 'Heavily cratered outermost Galilean moon'})
CREATE (titan:Moon {name: 'Titan', diameter_km: 5150, orbital_period_days: 15.95, discovery_year: 1655, notable_feature: 'Dense nitrogen atmosphere and liquid hydrocarbon lakes'})
CREATE (enceladus:Moon {name: 'Enceladus', diameter_km: 504, orbital_period_days: 1.37, discovery_year: 1789, notable_feature: 'Cryovolcanic plumes erupting from a subsurface ocean'})
CREATE (rhea:Moon {name: 'Rhea', diameter_km: 1528, orbital_period_days: 4.52, discovery_year: 1672, notable_feature: 'Second-largest moon of Saturn'})
CREATE (triton:Moon {name: 'Triton', diameter_km: 2707, orbital_period_days: 5.88, discovery_year: 1846, notable_feature: 'Largest moon of Neptune with a retrograde orbit'})
CREATE (charon:Moon {name: 'Charon', diameter_km: 1212, orbital_period_days: 6.39, discovery_year: 1978, notable_feature: 'Largest moon of Pluto forming a mutually tidally locked binary system'})

// 5. Spatial Regions (4)
CREATE (inner_ss:Region {name: 'Inner Solar System', range_au: '0.3 - 2.0 AU', description: 'Region containing the four rocky terrestrial planets'})
CREATE (asteroid_belt:Region {name: 'Asteroid Belt', range_au: '2.2 - 3.2 AU', description: 'Torus-shaped region of rocky minor bodies between Mars and Jupiter'})
CREATE (outer_ss:Region {name: 'Outer Solar System', range_au: '5.0 - 30.1 AU', description: 'Region containing the four giant planets (gas giants and ice giants)'})
CREATE (kuiper_belt:Region {name: 'Kuiper Belt', range_au: '30.0 - 50.0 AU', description: 'Circumstellar disc of icy bodies beyond Neptune orbit'})

// 6. Space Missions (9)
CREATE (apollo11:SpaceMission {name: 'Apollo 11', agency: 'NASA', launch_year: 1969, mission_type: 'Crewed Landing'})
CREATE (mariner10:SpaceMission {name: 'Mariner 10', agency: 'NASA', launch_year: 1973, mission_type: 'Flyby'})
CREATE (voyager1:SpaceMission {name: 'Voyager 1', agency: 'NASA', launch_year: 1977, mission_type: 'Flyby / Interstellar'})
CREATE (voyager2:SpaceMission {name: 'Voyager 2', agency: 'NASA', launch_year: 1977, mission_type: 'Grand Tour Flyby'})
CREATE (galileo:SpaceMission {name: 'Galileo', agency: 'NASA', launch_year: 1989, mission_type: 'Orbiter'})
CREATE (cassini:SpaceMission {name: 'Cassini-Huygens', agency: 'NASA/ESA/ASI', launch_year: 1997, mission_type: 'Orbiter / Lander'})
CREATE (messenger:SpaceMission {name: 'MESSENGER', agency: 'NASA', launch_year: 2004, mission_type: 'Orbiter'})
CREATE (newhorizons:SpaceMission {name: 'New Horizons', agency: 'NASA', launch_year: 2006, mission_type: 'Flyby'})
CREATE (juno:SpaceMission {name: 'Juno', agency: 'NASA', launch_year: 2011, mission_type: 'Orbiter'})

// 7. Explicit ORBITS Relationships (22)
CREATE (mercury)-[:ORBITS]->(sun)
CREATE (venus)-[:ORBITS]->(sun)
CREATE (earth)-[:ORBITS]->(sun)
CREATE (mars)-[:ORBITS]->(sun)
CREATE (jupiter)-[:ORBITS]->(sun)
CREATE (saturn)-[:ORBITS]->(sun)
CREATE (uranus)-[:ORBITS]->(sun)
CREATE (neptune)-[:ORBITS]->(sun)
CREATE (ceres)-[:ORBITS]->(sun)
CREATE (pluto)-[:ORBITS]->(sun)

CREATE (moon)-[:ORBITS]->(earth)
CREATE (phobos)-[:ORBITS]->(mars)
CREATE (deimos)-[:ORBITS]->(mars)
CREATE (io)-[:ORBITS]->(jupiter)
CREATE (europa)-[:ORBITS]->(jupiter)
CREATE (ganymede)-[:ORBITS]->(jupiter)
CREATE (callisto)-[:ORBITS]->(jupiter)
CREATE (titan)-[:ORBITS]->(saturn)
CREATE (enceladus)-[:ORBITS]->(saturn)
CREATE (rhea)-[:ORBITS]->(saturn)
CREATE (triton)-[:ORBITS]->(neptune)
CREATE (charon)-[:ORBITS]->(pluto)

// 8. Explicit LOCATED_IN Relationships (10)
CREATE (mercury)-[:LOCATED_IN]->(inner_ss)
CREATE (venus)-[:LOCATED_IN]->(inner_ss)
CREATE (earth)-[:LOCATED_IN]->(inner_ss)
CREATE (mars)-[:LOCATED_IN]->(inner_ss)
CREATE (ceres)-[:LOCATED_IN]->(asteroid_belt)
CREATE (jupiter)-[:LOCATED_IN]->(outer_ss)
CREATE (saturn)-[:LOCATED_IN]->(outer_ss)
CREATE (uranus)-[:LOCATED_IN]->(outer_ss)
CREATE (neptune)-[:LOCATED_IN]->(outer_ss)
CREATE (pluto)-[:LOCATED_IN]->(kuiper_belt)

// 9. Explicit EXPLORED Relationships (24)
CREATE (apollo11)-[:EXPLORED {year: 1969}]->(moon)
CREATE (mariner10)-[:EXPLORED {year: 1974}]->(venus)
CREATE (mariner10)-[:EXPLORED {year: 1974}]->(mercury)
CREATE (voyager1)-[:EXPLORED {year: 1979}]->(jupiter)
CREATE (voyager1)-[:EXPLORED {year: 1980}]->(saturn)
CREATE (voyager1)-[:EXPLORED {year: 1980}]->(titan)
CREATE (voyager2)-[:EXPLORED {year: 1979}]->(jupiter)
CREATE (voyager2)-[:EXPLORED {year: 1981}]->(saturn)
CREATE (voyager2)-[:EXPLORED {year: 1986}]->(uranus)
CREATE (voyager2)-[:EXPLORED {year: 1989}]->(neptune)
CREATE (voyager2)-[:EXPLORED {year: 1989}]->(triton)
CREATE (galileo)-[:EXPLORED {year: 1995}]->(jupiter)
CREATE (galileo)-[:EXPLORED {year: 1995}]->(io)
CREATE (galileo)-[:EXPLORED {year: 1996}]->(europa)
CREATE (galileo)-[:EXPLORED {year: 1996}]->(ganymede)
CREATE (galileo)-[:EXPLORED {year: 1996}]->(callisto)
CREATE (cassini)-[:EXPLORED {year: 2004}]->(saturn)
CREATE (cassini)-[:EXPLORED {year: 2005}]->(titan)
CREATE (cassini)-[:EXPLORED {year: 2005}]->(enceladus)
CREATE (messenger)-[:EXPLORED {year: 2011}]->(mercury)
CREATE (newhorizons)-[:EXPLORED {year: 2007}]->(jupiter)
CREATE (newhorizons)-[:EXPLORED {year: 2015}]->(pluto)
CREATE (newhorizons)-[:EXPLORED {year: 2015}]->(charon)
CREATE (juno)-[:EXPLORED {year: 2016}]->(jupiter)

// 10. Explicit NEXT_REGION Relationships (3)
CREATE (inner_ss)-[:NEXT_REGION]->(asteroid_belt)
CREATE (asteroid_belt)-[:NEXT_REGION]->(outer_ss)
CREATE (outer_ss)-[:NEXT_REGION]->(kuiper_belt);

// ----------------------------------------------------------------------------
// PART B: RDFS ONTOLOGY LAYER (mirrors rdflib-neo4j SHORTEN import, 3 levels)
// ----------------------------------------------------------------------------
CREATE (c_cb:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#CelestialBody', rdfs__label: 'CelestialBody'})
CREATE (c_reg:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Region', rdfs__label: 'Region'})
CREATE (c_mis:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#SpaceMission', rdfs__label: 'SpaceMission'})
CREATE (c_ag:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Agent', rdfs__label: 'Agent'})
CREATE (c_star:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Star', rdfs__label: 'Star'})
CREATE (c_pb:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#PlanetaryBody', rdfs__label: 'PlanetaryBody'})
CREATE (c_moon:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Moon', rdfs__label: 'Moon'})
CREATE (c_plan:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Planet', rdfs__label: 'Planet'})
CREATE (c_dp:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#DwarfPlanet', rdfs__label: 'DwarfPlanet'})
CREATE (c_ast:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Astronomer', rdfs__label: 'Astronomer'})
CREATE (c_spa:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#SpaceAgency', rdfs__label: 'SpaceAgency'})

CREATE (c_star)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_pb)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_moon)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_plan)-[:rdfs__subClassOf]->(c_pb)
CREATE (c_dp)-[:rdfs__subClassOf]->(c_pb)
CREATE (c_ast)-[:rdfs__subClassOf]->(c_ag)
CREATE (c_spa)-[:rdfs__subClassOf]->(c_ag)

CREATE (p_orb:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS', rdfs__label: 'ORBITS'})
CREATE (p_loc:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#LOCATED_IN', rdfs__label: 'LOCATED_IN'})
CREATE (p_exp:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#EXPLORED', rdfs__label: 'EXPLORED'})
CREATE (p_nxt:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#NEXT_REGION', rdfs__label: 'NEXT_REGION'})
CREATE (p_osi:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS_SUN_INDIRECTLY', rdfs__label: 'ORBITS_SUN_INDIRECTLY'})
CREATE (p_ili:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#INDIRECTLY_LOCATED_IN', rdfs__label: 'INDIRECTLY_LOCATED_IN'})
CREATE (p_exr:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#EXPLORED_REGION', rdfs__label: 'EXPLORED_REGION'})
CREATE (p_dis:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#DISCOVERED_BY', rdfs__label: 'DISCOVERED_BY'})
CREATE (p_opb:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#OPERATED_BY', rdfs__label: 'OPERATED_BY'})

CREATE (p_orb)-[:rdfs__domain]->(c_cb), (p_orb)-[:rdfs__range]->(c_cb)
CREATE (p_loc)-[:rdfs__domain]->(c_cb), (p_loc)-[:rdfs__range]->(c_reg)
CREATE (p_exp)-[:rdfs__domain]->(c_mis), (p_exp)-[:rdfs__range]->(c_cb)
CREATE (p_nxt)-[:rdfs__domain]->(c_reg), (p_nxt)-[:rdfs__range]->(c_reg)
CREATE (p_osi)-[:rdfs__domain]->(c_moon), (p_osi)-[:rdfs__range]->(c_star)
CREATE (p_ili)-[:rdfs__domain]->(c_moon), (p_ili)-[:rdfs__range]->(c_reg)
CREATE (p_exr)-[:rdfs__domain]->(c_mis), (p_exr)-[:rdfs__range]->(c_reg)
CREATE (p_dis)-[:rdfs__domain]->(c_cb), (p_dis)-[:rdfs__range]->(c_ast)
CREATE (p_opb)-[:rdfs__domain]->(c_mis), (p_opb)-[:rdfs__range]->(c_spa);

// Link all initial LPG nodes via INSTANCE_OF
MATCH (n) WHERE NOT n:Resource
UNWIND labels(n) AS lbl
MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl})
MERGE (n)-[:INSTANCE_OF]->(cls);


// ============================================================================
// INF 528 - Final Project - Chained Cypher Inference Rules (all inferred: true)
// ============================================================================

// Rule 1 (Transitive Orbit): Moon ORBITS Planet/DwarfPlanet, Host ORBITS Sun
// -> Moon ORBITS_SUN_INDIRECTLY Sun (12 inferred edges, incl. Charon via Pluto)
MATCH (m:Moon)-[:ORBITS]->(host)-[:ORBITS]->(s:Star)
WHERE host:Planet OR host:DwarfPlanet
MERGE (m)-[r:ORBITS_SUN_INDIRECTLY]->(s)
SET r.inferred = true,
    r.rule = 'transitive_moon_host_sun_orbit',
    r.via_body = host.name,
    r.via_planet = host.name;

// Rule 2 (Inherited Spatial Region): Moon ORBITS Planet/DwarfPlanet, Host LOCATED_IN Region
// -> Moon INDIRECTLY_LOCATED_IN Region (12 inferred edges, incl. Charon -> Kuiper Belt)
MATCH (m:Moon)-[:ORBITS]->(host)-[:LOCATED_IN]->(reg:Region)
WHERE host:Planet OR host:DwarfPlanet
MERGE (m)-[r:INDIRECTLY_LOCATED_IN]->(reg)
SET r.inferred = true,
    r.rule = 'inherited_moon_region',
    r.via_body = host.name,
    r.via_planet = host.name;

// Rule 3 (Chained Rule — Mission Regional Coverage):
// Chains EXPLORED with Rule 2's inferred INDIRECTLY_LOCATED_IN (as well as direct LOCATED_IN)
// Example: Apollo 11 -[:EXPLORED]-> Moon -[:INDIRECTLY_LOCATED_IN {inferred:true}]-> Inner Solar System
//       => Apollo 11 -[:EXPLORED_REGION {inferred: true}]-> Inner Solar System
MATCH (ms:SpaceMission)-[:EXPLORED]->(b)-[loc:LOCATED_IN|INDIRECTLY_LOCATED_IN]->(reg:Region)
WITH ms, reg,
     collect(DISTINCT b.name) AS explored_bodies,
     any(x IN collect(coalesce(loc.inferred, false)) WHERE x = true) AS uses_chained_rule
MERGE (ms)-[r:EXPLORED_REGION]->(reg)
SET r.inferred = true,
    r.rule = 'chained_mission_region_coverage',
    r.via_bodies = explored_bodies,
    r.chained_from_inferred = uses_chained_rule;

// ============================================================================
// INF 528 - Final Project - Wikidata Knowledge Base Enrichment (source: 'wikidata')
// Retrieved live via SPARQL (https://query.wikidata.org/sparql) on 2026-12-18T18:16:34Z
// ============================================================================

// 1. Enrich existing domain nodes with Wikidata QID & retrieved scalar properties
MATCH (n:Star {name: 'Sun'}) SET n.wikidata_id = 'Q525', n.wikidata_description = 'star at the centre of the Solar System', n.surface_gravity_ms2 = 274.0, n.density_kgm3 = 162200.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Mercury'}) SET n.wikidata_id = 'Q308', n.wikidata_description = 'first planet from the Sun and smallest among all, tellurian and with extreme temperatures', n.orbital_eccentricity = 0.2056, n.surface_gravity_ms2 = 3.7278, n.density_kgm3 = 5427.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Venus'}) SET n.wikidata_id = 'Q313', n.wikidata_description = 'second planet from the Sun, tellurian and very similar to Earth', n.orbital_eccentricity = 0.0068, n.surface_gravity_ms2 = 8.9, n.density_kgm3 = 5243.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Earth'}) SET n.wikidata_id = 'Q2', n.wikidata_description = 'third planet from the Sun in the Solar System', n.orbital_eccentricity = 0.0167, n.surface_gravity_ms2 = 9.798, n.density_kgm3 = 5513.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Mars'}) SET n.wikidata_id = 'Q111', n.wikidata_description = 'fourth planet from the Sun, tellurian and orange-red due to iron oxide', n.orbital_eccentricity = 0.0934, n.surface_gravity_ms2 = 3.71, n.density_kgm3 = 3933.5, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Jupiter'}) SET n.wikidata_id = 'Q319', n.wikidata_description = 'fifth planet in the Solar System and largest among all, gaseous giant mainly composed of hydrogen and helium', n.orbital_eccentricity = 0.0484, n.surface_gravity_ms2 = 23.1, n.density_kgm3 = 1326.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Saturn'}) SET n.wikidata_id = 'Q193', n.wikidata_description = 'sixth planet in the Solar System, with a ring system mainly composed of ice particles', n.orbital_eccentricity = 0.0539, n.surface_gravity_ms2 = 8.96, n.density_kgm3 = 867.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Uranus'}) SET n.wikidata_id = 'Q324', n.wikidata_description = 'seventh planet in the Solar System, mainly composed of hydrogen and helium', n.orbital_eccentricity = 0.0473, n.surface_gravity_ms2 = 8.7, n.density_kgm3 = 1271.0, n.discovery_date_wikidata = '1781-03-13', n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Neptune'}) SET n.wikidata_id = 'Q332', n.wikidata_description = 'eighth and farthest planet from the Sun in the Solar System, mainly composed of ice and rock', n.orbital_eccentricity = 0.0095, n.surface_gravity_ms2 = 11.0, n.density_kgm3 = 1638.0, n.discovery_date_wikidata = '1846-09-23', n.wikidata_enriched = true;
MATCH (n:DwarfPlanet {name: 'Ceres'}) SET n.wikidata_id = 'Q596', n.wikidata_description = 'dwarf planet in the asteroid belt', n.orbital_eccentricity = 0.0796, n.density_kgm3 = 2162.0, n.discovery_date_wikidata = '1801-01-01', n.wikidata_enriched = true;
MATCH (n:DwarfPlanet {name: 'Pluto'}) SET n.wikidata_id = 'Q339', n.wikidata_description = 'dwarf planet in the Kuiper belt', n.orbital_eccentricity = 0.2488, n.surface_gravity_ms2 = 0.62, n.density_kgm3 = 1850.0, n.discovery_date_wikidata = '1930-02-18', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Moon'}) SET n.wikidata_id = 'Q405', n.wikidata_description = 'Earth\'s only natural satellite', n.orbital_eccentricity = 0.0567, n.surface_gravity_ms2 = 1.62, n.density_kgm3 = 3344.0, n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Phobos'}) SET n.wikidata_id = 'Q7547', n.wikidata_description = 'natural satellite of Mars', n.orbital_eccentricity = 0.0151, n.surface_gravity_ms2 = 0.0057, n.density_kgm3 = 1876.0, n.discovery_date_wikidata = '1877-08-18', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Deimos'}) SET n.wikidata_id = 'Q7548', n.wikidata_description = 'moon of Mars', n.orbital_eccentricity = 0.0002, n.surface_gravity_ms2 = 0.003, n.density_kgm3 = 1470.0, n.discovery_date_wikidata = '1877-08-12', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Io'}) SET n.wikidata_id = 'Q3123', n.wikidata_description = 'innermost of the 4 Galilean moons of Jupiter', n.orbital_eccentricity = 0.0041, n.surface_gravity_ms2 = 1.796, n.density_kgm3 = 3528.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Europa'}) SET n.wikidata_id = 'Q3143', n.wikidata_description = 'Galilean moon of Jupiter', n.orbital_eccentricity = 0.009, n.surface_gravity_ms2 = 1.314, n.density_kgm3 = 3013.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Ganymede'}) SET n.wikidata_id = 'Q3169', n.wikidata_description = 'Galilean moon of Jupiter', n.orbital_eccentricity = 0.0013, n.surface_gravity_ms2 = 1.428, n.density_kgm3 = 1936.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Callisto'}) SET n.wikidata_id = 'Q3134', n.wikidata_description = 'second largest Galilean moon of Jupiter and third largest in the solar system', n.orbital_eccentricity = 0.0074, n.surface_gravity_ms2 = 1.235, n.density_kgm3 = 1834.4, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Titan'}) SET n.wikidata_id = 'Q2565', n.wikidata_description = 'largest moon of Saturn', n.orbital_eccentricity = 0.0288, n.surface_gravity_ms2 = 1.354, n.density_kgm3 = 1880.0, n.discovery_date_wikidata = '1655-03-25', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Enceladus'}) SET n.wikidata_id = 'Q3303', n.wikidata_description = 'natural satellite orbiting Saturn', n.orbital_eccentricity = 0.0047, n.discovery_date_wikidata = '1789-08-28', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Rhea'}) SET n.wikidata_id = 'Q15050', n.wikidata_description = 'moon of Saturn', n.orbital_eccentricity = 0.001, n.surface_gravity_ms2 = 0.26, n.density_kgm3 = 1237.0, n.discovery_date_wikidata = '1672-12-23', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Triton'}) SET n.wikidata_id = 'Q3359', n.wikidata_description = 'largest moon of Neptune', n.orbital_eccentricity = 0.0, n.surface_gravity_ms2 = 0.779, n.density_kgm3 = 2061.0, n.discovery_date_wikidata = '1846-10-10', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Charon'}) SET n.wikidata_id = 'Q6604', n.wikidata_description = 'largest natural satellite of Pluto', n.orbital_eccentricity = 0.0001, n.surface_gravity_ms2 = 0.288, n.density_kgm3 = 1700.0, n.discovery_date_wikidata = '1978-06-22', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Apollo 11'}) SET n.wikidata_id = 'Q43653', n.wikidata_description = 'first Moon landing and fifth crewed flight of the United States Apollo program', n.launch_date_wikidata = '1969-07-16', n.launch_mass_kg = 49734.6, n.launch_site_wikidata = 'Kennedy Space Center Launch Complex 39A', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Mariner 10'}) SET n.wikidata_id = 'Q59131', n.wikidata_description = 'American space probe', n.launch_date_wikidata = '1973-11-03', n.cospar_id = '1973-085A', n.launch_mass_kg = 502.9, n.launch_site_wikidata = 'Cape Canaveral Launch Complex 36', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Voyager 1'}) SET n.wikidata_id = 'Q48469', n.wikidata_description = 'space probe launched by NASA to study the outer Solar System, furthest spacecraft from Earth', n.launch_date_wikidata = '1977-09-05', n.cospar_id = '1977-084A', n.launch_mass_kg = 815.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Voyager 2'}) SET n.wikidata_id = 'Q48475', n.wikidata_description = 'space probe launched by NASA to study the outer Solar System, second furthest spacecraft from Earth after Voyager 1', n.launch_date_wikidata = '1977-08-20', n.cospar_id = '1977-076A', n.launch_mass_kg = 815.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Galileo'}) SET n.wikidata_id = 'Q105425030', n.wikidata_description = 'NASA robotic space probe that studied the Jupiter system, as well as asteroids Gaspra and Ida', n.launch_date_wikidata = '1989-10-18', n.cospar_id = '1989-084B', n.launch_mass_kg = 2223.0, n.launch_site_wikidata = 'Kennedy Space Center Launch Complex 39B', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Cassini-Huygens'}) SET n.wikidata_id = 'Q165585', n.wikidata_description = 'NASA space mission sent to the Saturn system', n.launch_date_wikidata = '1997-10-15', n.launch_mass_kg = 5712.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 40', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'MESSENGER'}) SET n.wikidata_id = 'Q182539', n.wikidata_description = 'seventh mission of the Discovery program, orbital reconnaissance of the planet Mercury (2004–2015)', n.launch_date_wikidata = '2004-08-03', n.cospar_id = '2004-030A', n.launch_mass_kg = 1107.9, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 17B', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'New Horizons'}) SET n.wikidata_id = 'Q48461', n.wikidata_description = 'NASA probe that visited Pluto and Kuiper belt object 486958 Arrokoth', n.launch_date_wikidata = '2006-01-19', n.cospar_id = '2006-001A', n.launch_mass_kg = 478.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Juno'}) SET n.wikidata_id = 'Q48546', n.wikidata_description = 'NASA spacecraft orbiting the planet Jupiter', n.launch_date_wikidata = '2011-08-05', n.cospar_id = '2011-040A', n.launch_mass_kg = 3625.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;

// 2. Create Wikidata-sourced Astronomer nodes (source: 'wikidata')
MERGE (a:Astronomer {wikidata_id: 'Q106559'}) SET a += {name: 'Asaph Hall', wikidata_id: 'Q106559', source: 'wikidata', birth_year: 1829, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q39599'}) SET a += {name: 'Christiaan Huygens', wikidata_id: 'Q39599', source: 'wikidata', birth_year: 1629, nationality: 'Dutch Republic'};
MERGE (a:Astronomer {wikidata_id: 'Q190232'}) SET a += {name: 'Clyde Tombaugh', wikidata_id: 'Q190232', source: 'wikidata', birth_year: 1906, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q307'}) SET a += {name: 'Galileo Galilei', wikidata_id: 'Q307', source: 'wikidata', birth_year: 1564, nationality: 'Grand Duchy of Tuscany'};
MERGE (a:Astronomer {wikidata_id: 'Q14279'}) SET a += {name: 'Giovanni Domenico Cassini', wikidata_id: 'Q14279', source: 'wikidata', birth_year: 1625};
MERGE (a:Astronomer {wikidata_id: 'Q14280'}) SET a += {name: 'Giuseppe Piazzi', wikidata_id: 'Q14280', source: 'wikidata', birth_year: 1746};
MERGE (a:Astronomer {wikidata_id: 'Q155013'}) SET a += {name: 'Heinrich Louis d\'Arrest', wikidata_id: 'Q155013', source: 'wikidata', birth_year: 1822, nationality: 'Kingdom of Prussia'};
MERGE (a:Astronomer {wikidata_id: 'Q315845'}) SET a += {name: 'James W. Christy', wikidata_id: 'Q315845', source: 'wikidata', birth_year: 1938, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q76431'}) SET a += {name: 'Johann Gottfried Galle', wikidata_id: 'Q76431', source: 'wikidata', birth_year: 1812, nationality: 'Kingdom of Prussia'};
MERGE (a:Astronomer {wikidata_id: 'Q20015'}) SET a += {name: 'John Couch Adams', wikidata_id: 'Q20015', source: 'wikidata', birth_year: 1819, nationality: 'United Kingdom of Great Britain and Ireland'};
MERGE (a:Astronomer {wikidata_id: 'Q76684'}) SET a += {name: 'Simon Marius', wikidata_id: 'Q76684', source: 'wikidata', birth_year: 1573, nationality: 'Principality of Ansbach'};
MERGE (a:Astronomer {wikidata_id: 'Q104154'}) SET a += {name: 'Urbain Le Verrier', wikidata_id: 'Q104154', source: 'wikidata', birth_year: 1811, nationality: 'France'};
MERGE (a:Astronomer {wikidata_id: 'Q14277'}) SET a += {name: 'William Herschel', wikidata_id: 'Q14277', source: 'wikidata', birth_year: 1738, nationality: 'United Kingdom of Great Britain and Ireland'};
MERGE (a:Astronomer {wikidata_id: 'Q110869'}) SET a += {name: 'William Lassell', wikidata_id: 'Q110869', source: 'wikidata', birth_year: 1799, nationality: 'United Kingdom'};

// 3. Create Wikidata-sourced SpaceAgency nodes (source: 'wikidata')
MERGE (ag:SpaceAgency {wikidata_id: 'Q249373'}) SET ag += {name: 'Applied Physics Laboratory', full_name: 'Applied Physics Laboratory', wikidata_id: 'Q249373', source: 'wikidata', country: 'United States'};
MERGE (ag:SpaceAgency {wikidata_id: 'Q189325'}) SET ag += {name: 'JPL', full_name: 'Jet Propulsion Laboratory', wikidata_id: 'Q189325', source: 'wikidata', country: 'United States'};
MERGE (ag:SpaceAgency {wikidata_id: 'Q23548'}) SET ag += {name: 'NASA', full_name: 'National Aeronautics and Space Administration', wikidata_id: 'Q23548', source: 'wikidata', country: 'United States'};

// 4. Create DISCOVERED_BY relationships tagged with source: 'wikidata'
MATCH (b:Planet {name: 'Uranus'}), (a:Astronomer {wikidata_id: 'Q14277'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q20015'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q104154'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q76431'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q155013'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:DwarfPlanet {name: 'Ceres'}), (a:Astronomer {wikidata_id: 'Q14280'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:DwarfPlanet {name: 'Pluto'}), (a:Astronomer {wikidata_id: 'Q190232'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Phobos'}), (a:Astronomer {wikidata_id: 'Q106559'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Deimos'}), (a:Astronomer {wikidata_id: 'Q106559'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Io'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Europa'}), (a:Astronomer {wikidata_id: 'Q76684'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Europa'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Ganymede'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Callisto'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Titan'}), (a:Astronomer {wikidata_id: 'Q39599'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Enceladus'}), (a:Astronomer {wikidata_id: 'Q14277'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Rhea'}), (a:Astronomer {wikidata_id: 'Q14279'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Triton'}), (a:Astronomer {wikidata_id: 'Q110869'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Charon'}), (a:Astronomer {wikidata_id: 'Q315845'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';

// 5. Create OPERATED_BY relationships tagged with source: 'wikidata'
MATCH (m:SpaceMission {name: 'Apollo 11'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Mariner 10'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Voyager 1'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Voyager 2'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Galileo'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'MESSENGER'}), (ag:SpaceAgency {wikidata_id: 'Q249373'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'MESSENGER'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'New Horizons'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Juno'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';

// 6. Link newly created Wikidata Astronomer & SpaceAgency nodes to RDFS Ontology
MATCH (n) WHERE (n:Astronomer OR n:SpaceAgency) UNWIND labels(n) AS lbl MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl}) MERGE (n)-[:INSTANCE_OF]->(cls);

// ============================================================================
// INF 528 - Final Project - Neo4j Range Indexes for Query Performance
// ============================================================================

CREATE RANGE INDEX idx_planet_name IF NOT EXISTS FOR (p:Planet) ON (p.name);
CREATE RANGE INDEX idx_planet_type IF NOT EXISTS FOR (p:Planet) ON (p.planet_type);
CREATE RANGE INDEX idx_planet_order IF NOT EXISTS FOR (p:Planet) ON (p.order_from_sun);
CREATE RANGE INDEX idx_moon_name IF NOT EXISTS FOR (m:Moon) ON (m.name);
CREATE RANGE INDEX idx_moon_discovery IF NOT EXISTS FOR (m:Moon) ON (m.discovery_year);
CREATE RANGE INDEX idx_dwarf_name IF NOT EXISTS FOR (d:DwarfPlanet) ON (d.name);
CREATE RANGE INDEX idx_star_name IF NOT EXISTS FOR (s:Star) ON (s.name);
CREATE RANGE INDEX idx_region_name IF NOT EXISTS FOR (r:Region) ON (r.name);
CREATE RANGE INDEX idx_mission_name IF NOT EXISTS FOR (ms:SpaceMission) ON (ms.name);
CREATE RANGE INDEX idx_mission_launch IF NOT EXISTS FOR (ms:SpaceMission) ON (ms.launch_year);
CREATE RANGE INDEX idx_astronomer_name IF NOT EXISTS FOR (a:Astronomer) ON (a.name);
CREATE RANGE INDEX idx_agency_name IF NOT EXISTS FOR (ag:SpaceAgency) ON (ag.name);
CREATE RANGE INDEX idx_planet_qid IF NOT EXISTS FOR (p:Planet) ON (p.wikidata_id);
CREATE RANGE INDEX idx_moon_qid IF NOT EXISTS FOR (m:Moon) ON (m.wikidata_id);

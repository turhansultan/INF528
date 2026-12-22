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

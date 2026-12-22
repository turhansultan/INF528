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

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

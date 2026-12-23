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

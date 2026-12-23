// Run each statement before and after 05_indexes.cypher.
EXPLAIN MATCH (m:SolarFinal:SolarMoon {name:'Ganymede'}) RETURN m.name, m.mean_radius_km;
PROFILE MATCH (m:SolarFinal:SolarMoon {name:'Ganymede'}) RETURN m.name, m.mean_radius_km;
EXPLAIN MATCH (p:SolarFinal:SolarPlanet) WHERE p.name IN ['Venus','Mercury'] RETURN p.name, p.diameter_km;
PROFILE MATCH (p:SolarFinal:SolarPlanet) WHERE p.name IN ['Venus','Mercury'] RETURN p.name, p.diameter_km;

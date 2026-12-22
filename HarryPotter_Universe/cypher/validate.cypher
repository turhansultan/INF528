// Domain/range check for every relationship between data nodes. A source node must be
// an instance of the domain class or of one of its subclasses; likewise for the target.
MATCH (s)-[r]->(t)
WHERE NOT type(r) IN ['INSTANCE_OF', 'SUBCLASS_OF', 'DOMAIN', 'RANGE']
  AND NOT s:Class AND NOT s:Property
OPTIONAL MATCH (p:Property {name: type(r)})
OPTIONAL MATCH (p)-[:DOMAIN]->(d:Class)
OPTIONAL MATCH (p)-[:RANGE]->(v:Class)
WITH s, r, t, d, v,
     d IS NOT NULL AND EXISTS { MATCH (s)-[:INSTANCE_OF]->(:Class)-[:SUBCLASS_OF*0..]->(d) } AS domainOK,
     v IS NOT NULL AND EXISTS { MATCH (t)-[:INSTANCE_OF]->(:Class)-[:SUBCLASS_OF*0..]->(v) } AS rangeOK
WHERE NOT domainOK OR NOT rangeOK
RETURN s.name AS source, type(r) AS relation, t.name AS target,
       d.name AS expectedDomain, v.name AS expectedRange, domainOK, rangeOK
ORDER BY source, relation, target;

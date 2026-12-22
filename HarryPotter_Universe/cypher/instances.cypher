// Type every data node with exactly one INSTANCE_OF link to its most specific class:
// the class whose name is a label of the node and that has no subclass among its labels.
MATCH (n) WHERE NOT n:Class AND NOT n:Property
MATCH (c:Class) WHERE c.name IN labels(n)
  AND NOT EXISTS { MATCH (sub:Class)-[:SUBCLASS_OF]->(c) WHERE sub.name IN labels(n) }
MERGE (n)-[:INSTANCE_OF]->(c);

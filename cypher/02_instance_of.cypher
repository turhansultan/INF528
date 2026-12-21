// =====================================================================
// Step 2b: connect every graph node to its ontology class (INSTANCE_OF)
// Run AFTER 01_lpg_create.cypher and AFTER ontology/load_ontology_rdflib_neo4j.py
// Each node is linked to its MOST SPECIFIC class only. The superclass links
// (King -> Character, Siege -> Battle -> Event, ...) are produced by rule R1,
// and the Lord class by rule R6 (see 04_inference_rules.cypher).
// =====================================================================

MATCH (n) WHERE NOT n:Resource
WITH n, CASE
          WHEN n:King    THEN 'King'
          WHEN n:Siege   THEN 'Siege'
          WHEN n:Wedding THEN 'Wedding'
          WHEN n:Battle  THEN 'Battle'
          WHEN n:Castle  THEN 'Castle'
          WHEN n:Actor   THEN 'Actor'
          WHEN n:Character THEN 'Character'
          WHEN n:House     THEN 'House'
          WHEN n:Location  THEN 'Location'
          WHEN n:Event     THEN 'Event'
        END AS cls
MATCH (c:Class {name: cls})
MERGE (n)-[r:INSTANCE_OF]->(c)
ON CREATE SET r.inferred = false, r.source = 'manual'
RETURN cls, count(*) AS linked ORDER BY cls;

// Sanity check: every graph node must have an INSTANCE_OF link (expect 0 rows)
MATCH (n) WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->()
RETURN labels(n) AS unlinked, n.name AS name;

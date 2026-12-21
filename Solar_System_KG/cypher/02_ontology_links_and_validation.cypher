// ============================================================================
// INF 528 - Final Project - Ontology INSTANCE_OF Linking & RDFS Domain/Range Audit
// Compatible with 3-level RDFS hierarchy loaded via rdflib-neo4j (SHORTEN)
// ============================================================================

// 1. Link every domain node (including Wikidata Astronomer/SpaceAgency nodes) to its RDFS Class
MATCH (n)
WHERE NOT n:Resource
UNWIND labels(n) AS lbl
MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl})
MERGE (n)-[:INSTANCE_OF]->(cls);

// 2. Verify zero unlinked domain nodes
MATCH (n)
WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->(:Resource:rdfs__Class)
RETURN count(n) AS unlinked_domain_nodes;

// 3. Domain / Range Validation Audit across all 3 RDFS hierarchy levels (rdfs:subClassOf*0..)
MATCH (prop:Resource:rdf__Property)-[:rdfs__domain]->(dom:Resource:rdfs__Class),
      (prop)-[:rdfs__range]->(rng:Resource:rdfs__Class)
OPTIONAL MATCH (s)-[r]->(o)
WHERE type(r) = prop.rdfs__label
  AND NOT s:Resource AND NOT o:Resource
WITH prop.rdfs__label AS rel_type,
     dom, rng,
     dom.rdfs__label AS expected_domain,
     rng.rdfs__label AS expected_range,
     s, o
WITH rel_type, expected_domain, expected_range,
     CASE WHEN s IS NULL THEN 0 ELSE 1 END AS is_edge,
     CASE
       WHEN s IS NULL THEN 0
       WHEN EXISTS { (s)-[:INSTANCE_OF]->(:Resource:rdfs__Class)-[:rdfs__subClassOf*0..]->(dom) }
        AND EXISTS { (o)-[:INSTANCE_OF]->(:Resource:rdfs__Class)-[:rdfs__subClassOf*0..]->(rng) }
       THEN 1
       ELSE 0
     END AS is_valid
RETURN rel_type,
       expected_domain,
       expected_range,
       sum(is_edge) AS checked_edges,
       sum(is_valid) AS valid_edges,
       sum(is_edge) - sum(is_valid) AS violations
ORDER BY rel_type;

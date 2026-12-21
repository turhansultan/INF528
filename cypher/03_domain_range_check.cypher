// =====================================================================
// Step 2c: domain / range check against the RDFS ontology
// For every graph relationship, its start node must be an instance of the
// property's rdfs:domain class and its end node an instance of its rdfs:range
// class (directly or through rdfs:subClassOf*). Relationship types that are not
// declared in the ontology are reported too.
// Run after 02 (and again after 04 and after the Wikidata enrichment).
// Expected result: 0 rows.
// =====================================================================

MATCH (s)-[r]->(o)
WHERE NOT s:Resource AND NOT o:Resource
OPTIONAL MATCH (p:Property {name: type(r)})
OPTIONAL MATCH (p)-[:domain]->(d:Class)
OPTIONAL MATCH (p)-[:range]->(rg:Class)
WITH s, r, o, p, d, rg,
     d  IS NULL OR EXISTS { (s)-[:INSTANCE_OF]->(:Class)-[:subClassOf*0..]->(d) }  AS domainOk,
     rg IS NULL OR EXISTS { (o)-[:INSTANCE_OF]->(:Class)-[:subClassOf*0..]->(rg) } AS rangeOk
WHERE p IS NULL OR NOT domainOk OR NOT rangeOk
RETURN CASE WHEN p IS NULL THEN 'UNDECLARED TYPE' ELSE 'DOMAIN/RANGE VIOLATION' END AS problem,
       s.name AS start, type(r) AS rel, o.name AS end,
       d.name AS expectedDomain, rg.name AS expectedRange,
       coalesce(r.source, 'manual') AS source;

// Summary (one row): how many relationships were checked
MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource
RETURN count(r) AS relationshipsChecked,
       sum(CASE WHEN r.inferred = true THEN 1 ELSE 0 END) AS inferred,
       sum(CASE WHEN r.source = 'wikidata' THEN 1 ELSE 0 END) AS fromWikidata;

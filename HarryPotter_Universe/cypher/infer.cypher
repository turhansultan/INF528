// Three inference rules, run in this order. Every new relationship gets inferred: true.
// They only read our own facts (explicit or inferred), never source: "wikidata" edges.

// R1 (rule-based): two persons who share a parent are siblings.
MATCH (a:Person)-[c1:CHILD_OF]->(p:Person)<-[c2:CHILD_OF]-(b:Person)
WHERE a.id < b.id AND c1.inferred = false AND c2.inferred = false
  AND coalesce(c1.source, '') <> 'wikidata' AND coalesce(c2.source, '') <> 'wikidata'
  AND NOT (a)-[:SIBLING_OF]-(b)
WITH a, b, p ORDER BY p.name
WITH a, b, collect(DISTINCT p.name) AS parents
MERGE (a)-[r:SIBLING_OF]->(b)
ON CREATE SET r.inferred = true, r.rule = 'R1', r.via = parents;

// R2 (chained on R1): children of two siblings are cousins. The sibling link
// between the parents may be explicit or created by R1.
MATCH (a:Person)-[c1:CHILD_OF {inferred: false}]->(pa:Person)-[s:SIBLING_OF]-(pb:Person)<-[c2:CHILD_OF {inferred: false}]-(b:Person)
WHERE a.id < b.id AND coalesce(s.source, '') <> 'wikidata'
  AND coalesce(c1.source, '') <> 'wikidata' AND coalesce(c2.source, '') <> 'wikidata'
  AND NOT (a)-[:SIBLING_OF]-(b) AND NOT (a)-[:COUSIN_OF]-(b)
WITH a, b, pa, pb, s ORDER BY pa.name, pb.name
WITH a, b, collect(DISTINCT pa.name + ' & ' + pb.name) AS parents, any(x IN collect(s.inferred) WHERE x) AS usesR1
MERGE (a)-[r:COUSIN_OF]->(b)
ON CREATE SET r.inferred = true, r.rule = 'R2', r.via = parents, r.uses_inferred_sibling = usesR1;

// R3 (transitive): CHILD_OF chains of two or more generations become DESCENDANT_OF.
MATCH path = (d:Person|Ghost)-[:CHILD_OF*2..6]->(a:Person)
WHERE all(x IN relationships(path) WHERE x.inferred = false AND coalesce(x.source, '') <> 'wikidata')
WITH d, a, min(length(path)) AS generations
MERGE (d)-[r:DESCENDANT_OF]->(a)
ON CREATE SET r.inferred = true, r.rule = 'R3', r.generations = generations;

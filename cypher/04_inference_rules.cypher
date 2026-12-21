// =====================================================================
// Step 2d: inference rules (final project version)
// Every relationship created here gets  inferred: true, source: 'inference',
// rule: '<rule id>'.  Hand-written edges get inferred: false, source: 'manual' (R0).
// Run AFTER 02_instance_of.cypher, top to bottom (the order matters: rules are chained).
//
//   R0  provenance marking (explicit edges)
//   R6  HEAD_OF a house                       => INSTANCE_OF Lord        (classification)
//   R1  INSTANCE_OF C, C subClassOf* D         => INSTANCE_OF D           (transitive, rdfs9)   <- uses R6
//   R2  opposite sides of the same battle      => ENEMY_OF
//   R3  ALLIED_WITH                            => reverse ALLIED_WITH     (symmetry)
//   R4  common parent                          => SIBLING_OF
//   R5  servant acts against his king          => BETRAYED
//   R7  PARENT_OF chain of length >= 2         => ANCESTOR_OF             (transitive)
//   R8  SIBLING_OF + PARENT_OF                 => UNCLE_OR_AUNT_OF        (chained on R4)
//   R9  ENEMY_OF + MEMBER_OF                   => House FOUGHT_AGAINST House (chained on R2)
//
// Expected new edges (checked offline with tools/kgmodel.py):
//   R6 16, R1 29, R2 19, R3 6, R4 25, R5 4, R7 15, R8 31, R9 9   = 154
// =====================================================================

// R0 – mark all hand-written relationships (incl. INSTANCE_OF) as explicit
MATCH (a)-[r]->(b)
WHERE NOT a:Resource AND r.inferred IS NULL
SET r.inferred = false, r.source = coalesce(r.source, 'manual');


// R6 – classification: the head of a noble house is a Lord
MATCH (n:Character)-[:HEAD_OF]->(:House)
WITH DISTINCT n
MATCH (c:Class {name:'Lord'})
WHERE NOT (n)-[:INSTANCE_OF]->(c)
MERGE (n)-[r:INSTANCE_OF]->(c)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R6-head-of-house-is-Lord'
RETURN count(r) AS r6_created;


// R1 – RDFS subclass entailment (rdfs9), transitive over subClassOf*:
//      x INSTANCE_OF C  and  C subClassOf+ D   =>  x INSTANCE_OF D
//      Runs after R6, so the new Lords also become Characters.
MATCH (n)-[:INSTANCE_OF]->(:Class)-[:subClassOf*1..]->(sup:Class)
WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->(sup)
WITH DISTINCT n, sup
MERGE (n)-[r:INSTANCE_OF]->(sup)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R1-rdfs9-subClassOf'
RETURN count(r) AS r1_created;


// R2 – opposing sides of the same battle  =>  ENEMY_OF  (one edge per pair, symmetric)
MATCH (a:Character)-[fa:FOUGHT_IN]->(b:Battle)<-[fc:FOUGHT_IN]-(c:Character)
WHERE fa.side <> fc.side AND elementId(a) < elementId(c)
WITH a, c, collect(DISTINCT b.name) AS battles
MERGE (a)-[e:ENEMY_OF]-(c)
ON CREATE SET e.inferred = true, e.source = 'inference', e.rule = 'R2-opposing-sides-of-battle', e.battles = battles
RETURN count(e) AS r2_created;


// R3 – symmetric completion of ALLIED_WITH (copies basis / status)
MATCH (a:House)-[r:ALLIED_WITH]->(b:House)
WHERE NOT (b)-[:ALLIED_WITH]->(a)
MERGE (b)-[n:ALLIED_WITH]->(a)
ON CREATE SET n += properties(r), n.inferred = true, n.source = 'inference', n.rule = 'R3-symmetric-ALLIED_WITH'
RETURN count(n) AS r3_created;


// R4 – common parent  =>  SIBLING_OF (one edge per pair; explicit siblings are kept)
MATCH (p:Character)-[:PARENT_OF]->(a:Character),
      (p)-[:PARENT_OF]->(b:Character)
WHERE elementId(a) < elementId(b)
WITH a, b, collect(DISTINCT p.name) AS parents
WHERE NOT (a)-[:SIBLING_OF]-(b)
MERGE (a)-[s:SIBLING_OF]->(b)
ON CREATE SET s.inferred = true, s.source = 'inference', s.rule = 'R4-common-parent', s.commonParents = parents
RETURN count(s) AS r4_created;


// R5 – a servant who acts against the king he serves  =>  BETRAYED
MATCH (a:Character)-[:SERVES]->(k:King)
WITH a, k,
     [(a)-[:ORCHESTRATED]->(e:Event)<-[:VICTIM_OF]-(k) | 'orchestrated ' + e.name] +
     [(a)-[:KILLED]->(k)                               | 'killed ' + k.name] +
     [(a)-[:SEIZED]->(l:Location)<-[:RULES_FROM]-(k)   | 'seized ' + l.name] AS evidence
WHERE size(evidence) > 0
MERGE (a)-[b:BETRAYED]->(k)
ON CREATE SET b.inferred = true, b.source = 'inference', b.rule = 'R5-servant-acts-against-king', b.evidence = evidence
RETURN a.name AS traitor, k.name AS king, evidence;


// R7 – transitive rule: a chain of 2+ PARENT_OF edges  =>  ANCESTOR_OF
//      (only hand-written PARENT_OF edges are followed)
MATCH p = (a:Character)-[:PARENT_OF*2..]->(d:Character)
WHERE all(x IN relationships(p) WHERE x.source = 'manual')
WITH a, d, min(length(p)) AS generations
MERGE (a)-[r:ANCESTOR_OF]->(d)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R7-transitive-PARENT_OF', r.generations = generations
RETURN count(r) AS r7_created;


// R8 – CHAINED on R4: sibling of a parent  =>  UNCLE_OR_AUNT_OF
//      uses both explicit SIBLING_OF edges and the ones inferred by R4
MATCH (u:Character)-[:SIBLING_OF]-(p:Character)-[:PARENT_OF]->(c:Character)
WHERE u <> c AND NOT (u)-[:PARENT_OF]->(c)
WITH u, c, collect(DISTINCT p.name) AS via
MERGE (u)-[r:UNCLE_OR_AUNT_OF]->(c)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R8-sibling-of-parent', r.via = via
RETURN count(r) AS r8_created;


// R9 – CHAINED on R2: members of two different houses were enemies in battle
//      =>  (House)-[:FOUGHT_AGAINST]-(House)   (one edge per pair, symmetric)
MATCH (a:Character)-[e:ENEMY_OF]-(b:Character),
      (a)-[:MEMBER_OF]->(h1:House), (b)-[:MEMBER_OF]->(h2:House)
WHERE elementId(h1) < elementId(h2)
WITH h1, h2,
     collect(DISTINCT CASE WHEN a.name < b.name THEN a.name + ' vs ' + b.name
                           ELSE b.name + ' vs ' + a.name END) AS evidence,
     collect(DISTINCT e.battles[0]) AS battles
MERGE (h1)-[r:FOUGHT_AGAINST]-(h2)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R9-house-level-enmity',
              r.evidence = evidence, r.battles = battles
RETURN count(r) AS r9_created;


// ---- Summary of everything that was inferred (expected total: 154) ----
MATCH ()-[r]->() WHERE r.inferred = true
RETURN type(r) AS relType, r.rule AS rule, count(*) AS n
ORDER BY rule;

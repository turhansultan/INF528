// ============================================================================
// INF 528 - Final Project: Verification, Validation, 4-5 Hop & Provenance Queries
// ============================================================================

// V1. Check INSTANCE_OF completeness (Expected: 0 unlinked across ALL non-Resource nodes)
MATCH (n) WHERE NOT n:Resource
OPTIONAL MATCH (n)-[r:INSTANCE_OF]->(:Resource:Class)
RETURN count(n) AS TotalDomainAndExternalNodes, count(r) AS LinkedToOntology, count(n) - count(r) AS Unlinked;

// V2. Domain & Range Compliance Check (RDFS subClassOf*0.. aware; Expected: 0 violations)
MATCH (s)-[r]->(o)
WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF'
MATCH (p:Resource:Property {label: type(r)})
OPTIONAL MATCH (p)-[:domain]->(dom:Resource:Class)
OPTIONAL MATCH (p)-[:range]->(rng:Resource:Class)
OPTIONAL MATCH (s)-[:INSTANCE_OF]->(sClass:Resource:Class)
OPTIONAL MATCH (o)-[:INSTANCE_OF]->(oClass:Resource:Class)
WITH s, r, o, dom, rng, sClass, oClass,
     (dom IS NULL OR (sClass IS NOT NULL AND EXISTS { MATCH (sClass)-[:subClassOf*0..]->(dom) })) AS domainOk,
     (rng IS NULL OR (oClass IS NOT NULL AND EXISTS { MATCH (oClass)-[:subClassOf*0..]->(rng) })) AS rangeOk
WHERE NOT domainOk OR NOT rangeOk
RETURN s.name AS Source, type(r) AS Relationship, o.name AS Target,
       sClass.label AS ActualDomain, dom.label AS ExpectedDomain,
       oClass.label AS ActualRange, rng.label AS ExpectedRange;

// V3. Count all relationships by provenance category (explicit vs. inferred vs. wikidata)
MATCH (a)-[r]->(b)
WHERE NOT a:Resource AND NOT b:Resource AND type(r) <> 'INSTANCE_OF'
RETURN CASE
         WHEN r.source = 'wikidata' THEN 'WIKIDATA (source: "wikidata")'
         WHEN coalesce(r.inferred, false) = true THEN 'INFERRED (inferred: true)'
         ELSE 'EXPLICIT (hand-built)'
       END AS Provenance,
       count(r) AS EdgeCount
ORDER BY EdgeCount DESC;

// V4. Breakdown of all 8 Inferred Relationship Types & Chain Stages
MATCH ()-[r {inferred: true}]->()
RETURN r.chainStage AS ChainStage, type(r) AS InferredRelType, r.rule AS Rule, count(r) AS Count
ORDER BY ChainStage, Count DESC;

// V5. Control Group Zero-False-Positive Verification (Both private & public compliant controls = 0 sanctions)
MATCH (act:ProcessingActivity)
OPTIONAL MATCH (act)-[r:EXPOSED_TO_SANCTION {inferred: true}]->(s)
OPTIONAL MATCH (act)-[agg:AGGRAVATED_PENALTY_APPLIES {inferred: true}]->(cs)
RETURN act.name AS Activity, act.controllerType AS ControllerType,
       count(DISTINCT s) AS SanctionRiskCount,
       count(DISTINCT cs) AS AggravatedCount
ORDER BY SanctionRiskCount DESC, Activity;

// V6. 5-Hop Path Query Example: ProcessingActivity -> Obligation <- Article -> Article -> Statute -> Constitution
MATCH p = (act:ProcessingActivity {id: "act_genetik_lab"})-[:MUST_COMPLY_WITH]->(ob)<-[:DEFINES_OBLIGATION]-(a1:Article)-[:REFERS_TO]->(a2:Article)-[:PART_OF]->(st:Statute)-[:GROUNDED_IN]->(con:Constitution)
RETURN length(p) AS Hops, [n IN nodes(p) | n.name] AS PathNodes, [r IN relationships(p) | type(r)] AS PathRels
LIMIT 5;

// V7. 4-Hop Path Query Example: BoardDecision -> Article -> Article -> Statute -> Constitution
MATCH p = (d:BoardDecision {id: "dec_2024_959"})-[:INTERPRETS]->(a1:Article)-[:REFERS_TO]->(a2:Article)-[:PART_OF]->(st:Statute)-[:GROUNDED_IN]->(con:Constitution)
RETURN length(p) AS Hops, [n IN nodes(p) | n.name] AS PathNodes, [r IN relationships(p) | type(r)] AS PathRels
LIMIT 5;

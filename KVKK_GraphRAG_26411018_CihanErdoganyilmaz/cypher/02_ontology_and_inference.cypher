// ============================================================================
// INF 528 - Final Project - Task 2: INSTANCE_OF Links & 8 Chained Cypher Inference Rules
// Prerequisite:
//   1. cypher/01_lpg_create.cypher executed (105 domain nodes, 224 explicit rels)
//   2. ontology/load_ontology.py executed via rdflib-neo4j (kvkk_ontology.ttl)
//
// Chained Inference Pipeline (4 stages, all marked with inferred: true):
//   Stage 1 -> Rule 1 (MUST_COMPLY_WITH via RDFS subClassOf* inheritance)
//   Stage 2 -> Rule 2 (EXPOSED_TO_SANCTION chained on Rule 1)
//           -> Rule 7 (BOUND_BY_PRECEDENT chained on Rule 1 + BoardDecision)
//   Stage 3 -> Rule 3 (AGGRAVATED_PENALTY_APPLIES chained on Rule 2)
//           -> Rule 8 (SUBJECT_TO_ENFORCEMENT_BY chained on Rule 2 + Authority/Court)
//   Plus    -> Rule 4 (JOINTLY_LIABLE_FOR), Rule 5 (IMPACTS_IF_AMENDED 2..5 hops),
//              Rule 6 (DERIVES_AUTHORITY_FROM transitive constitutional grounding)
// ============================================================================

// --- PART 1: Connect every non-Resource node to its RDFS ontology class (INSTANCE_OF) ---
MATCH (n)
WHERE NOT n:Resource
MATCH (c:Resource:Class)
WHERE c.label IN labels(n)
MERGE (n)-[:INSTANCE_OF]->(c);

// --- PART 2: 8 Chained & Transitive Cypher Inference Rules (all marked inferred: true) ---

// Rule 1 [STAGE 1] (MUST_COMPLY_WITH): Derive mandatory obligations via RDFS
// PersonalData / SpecialCategoryData inheritance (subClassOf*0..) and cross-border flag.
MATCH (act:ProcessingActivity)-[:PROCESSES]->(d)-[:INSTANCE_OF]->(dClass:Resource:Class)
MATCH (dClass)-[:subClassOf*0..]->(targetClass:Resource:Class)
MATCH (ob)-[:INSTANCE_OF]->(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: "Obligation"})
WHERE ob.appliesToClass = targetClass.label
  AND coalesce(ob.conditionalOnly, false) = false
  AND (coalesce(ob.crossBorderOnly, false) = false OR coalesce(act.crossBorderTransfer, false) = true)
WITH act, ob,
     collect(DISTINCT d.name) AS triggerData,
     collect(DISTINCT targetClass.label) AS matchedClasses
MERGE (act)-[r:MUST_COMPLY_WITH]->(ob)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "RDFS_DataCategory_Inheritance_Rule",
    r.viaData = triggerData,
    r.viaOntologyClass = matchedClasses;

// Rule 2 [STAGE 2 — CHAINED ON RULE 1] (EXPOSED_TO_SANCTION): Derive sanction exposure
// whenever an inferred MUST_COMPLY_WITH obligation is not covered by an observed FULFILLS edge.
MATCH (act:ProcessingActivity)-[:MUST_COMPLY_WITH {inferred: true}]->(ob)-[:ENFORCED_BY]->(s)
WHERE NOT EXISTS { MATCH (act)-[:FULFILLS]->(ob) }
WITH act, s, collect(DISTINCT ob.name) AS missingObligations
MERGE (act)-[r:EXPOSED_TO_SANCTION]->(s)
SET r.inferred = true,
    r.chainStage = 2,
    r.rule = "Chained_Compliance_Gap_Sanction_Rule",
    r.dueToMissingObligations = missingObligations;

// Rule 3 [STAGE 3 — CHAINED ON RULE 2] (AGGRAVATED_PENALTY_APPLIES): TCK m. 135/2 (+50%
// prison increase -> 1.5-4.5 years) applies when an activity processes SpecialCategoryData
// AND is exposed via Rule 2 to TCK m. 135.
MATCH (act:ProcessingActivity)-[:PROCESSES]->(d)-[:INSTANCE_OF]->(:Resource:Class {label: "SpecialCategoryData"})
MATCH (act)-[:EXPOSED_TO_SANCTION {inferred: true}]->(s:CriminalPenalty {id: "sanc_tck_135"})
WITH act, s, collect(DISTINCT d.name) AS sensitiveData
MERGE (act)-[r:AGGRAVATED_PENALTY_APPLIES]->(s)
SET r.inferred = true,
    r.chainStage = 3,
    r.rule = "Chained_TCK_135_2_Aggravated_Penalty_Rule",
    r.legalBasis = "TCK m. 135/2 (+50% artırım)",
    r.adjustedMinYears = 1.5,
    r.adjustedMaxYears = 4.5,
    r.triggeredByData = sensitiveData;

// Rule 4 (JOINTLY_LIABLE_FOR): KVKK m. 12/2 joint liability of DataProcessor
// acting on behalf of DataController strictly for technical/administrative security measures.
MATCH (dp:DataProcessor)-[:ACTS_ON_BEHALF_OF]->(:DataController)
MATCH (ob:RemedialObligation {id: "ob_veri_guvenligi"})
MERGE (dp)-[r:JOINTLY_LIABLE_FOR]->(ob)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "KVKK_12_2_Joint_Liability_Rule",
    r.scopeNote = "KVKK m. 12/2 müşterek sorumluluğu yalnızca teknik ve idari veri güvenliği tedbirleri içindir; 72 saatlik ihlal bildirimi m. 12/5 uyarınca veri sorumlusuna aittir.",
    r.legalBasis = "KVKK m. 12/2 (Teknik ve idari güvenlik tedbirlerinde müşterek sorumluluk)";

// Rule 5 [TRANSITIVE 2..5 HOPS] (IMPACTS_IF_AMENDED): Normative amendment ripple effect
// across multi-hop REFERS_TO citation chains (2 to 5 hops, excluding direct 1-hop references).
MATCH path = (downstream:Article)-[:REFERS_TO*2..5]->(upstream:Article)
WHERE downstream <> upstream
  AND NOT EXISTS { MATCH (downstream)-[:REFERS_TO]->(upstream) }
WITH upstream, downstream, min(length(path)) AS hops
MERGE (upstream)-[r:IMPACTS_IF_AMENDED]->(downstream)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "Transitive_Normative_Impact_Rule",
    r.hopDistance = hops;

// Rule 6 [TRANSITIVE HIERARCHY] (DERIVES_AUTHORITY_FROM): Constitutional grounding of all
// SecondaryLegislation (Regulation, Communique, BoardDecision) via BASED_ON + GROUNDED_IN.
MATCH (sec)-[:INSTANCE_OF]->(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: "SecondaryLegislation"})
MATCH (sec)-[:BASED_ON]->(stat:Statute)-[:GROUNDED_IN]->(con:Constitution)
MERGE (sec)-[r:DERIVES_AUTHORITY_FROM]->(con)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "Normative_Hierarchy_Transitivity_Rule",
    r.viaStatute = stat.name;

// Rule 7 [STAGE 2 — CHAINED ON RULE 1] (BOUND_BY_PRECEDENT): Whenever a ProcessingActivity
// MUST_COMPLY_WITH (inferred) an obligation defined by an Article interpreted by a KVKK
// BoardDecision, the activity is automatically bound by that Board precedent decision.
MATCH (act:ProcessingActivity)-[:MUST_COMPLY_WITH {inferred: true}]->(ob)<-[:DEFINES_OBLIGATION]-(art:Article)<-[:INTERPRETS]-(dec:BoardDecision)
WITH act, dec, collect(DISTINCT ob.name) AS viaObligations, collect(DISTINCT art.name) AS viaArticles
MERGE (act)-[r:BOUND_BY_PRECEDENT]->(dec)
SET r.inferred = true,
    r.chainStage = 2,
    r.rule = "Chained_Board_Precedent_Binding_Rule",
    r.viaObligations = viaObligations,
    r.viaArticles = viaArticles;

// Rule 8 [STAGE 3 — CHAINED ON RULE 2] (SUBJECT_TO_ENFORCEMENT_BY): Whenever an activity is
// EXPOSED_TO_SANCTION (inferred), link it to the competent enforcement authority (KVKK Board
// for AdministrativeFines via IMPOSES; Turkish Criminal Courts for CriminalPenalties via ADJUDICATES).
MATCH (act:ProcessingActivity)-[:EXPOSED_TO_SANCTION {inferred: true}]->(s)<-[:IMPOSES|ADJUDICATES]-(auth)
WHERE auth:SupervisoryAuthority OR auth:JudicialBody
WITH act, auth, collect(DISTINCT s.name) AS viaSanctions
MERGE (act)-[r:SUBJECT_TO_ENFORCEMENT_BY]->(auth)
SET r.inferred = true,
    r.chainStage = 3,
    r.rule = "Chained_Enforcement_Jurisdiction_Rule",
    r.viaSanctions = viaSanctions;

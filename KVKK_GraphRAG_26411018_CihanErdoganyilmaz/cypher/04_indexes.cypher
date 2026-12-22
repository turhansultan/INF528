// ============================================================================
// INF 528 - Final Project - Task 5 (Part A): Performance Optimization — Range Indexes
// Creates Neo4j Range Indexes on the most frequently queried domain, ontology,
// and Wikidata labels/properties for fast NodeIndexSeek / NodeIndexRangeSeek plans.
// ============================================================================

CREATE RANGE INDEX idx_article_id IF NOT EXISTS FOR (n:Article) ON (n.id);
CREATE RANGE INDEX idx_article_name IF NOT EXISTS FOR (n:Article) ON (n.name);
CREATE RANGE INDEX idx_article_no IF NOT EXISTS FOR (n:Article) ON (n.articleNo);

CREATE RANGE INDEX idx_activity_id IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.id);
CREATE RANGE INDEX idx_activity_name IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.name);
CREATE RANGE INDEX idx_activity_sector IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.sector);

CREATE RANGE INDEX idx_statute_lawno IF NOT EXISTS FOR (n:Statute) ON (n.lawNo);
CREATE RANGE INDEX idx_statute_id IF NOT EXISTS FOR (n:Statute) ON (n.id);
CREATE RANGE INDEX idx_constitution_id IF NOT EXISTS FOR (n:Constitution) ON (n.id);
CREATE RANGE INDEX idx_regulation_id IF NOT EXISTS FOR (n:Regulation) ON (n.id);
CREATE RANGE INDEX idx_communique_id IF NOT EXISTS FOR (n:Communique) ON (n.id);
CREATE RANGE INDEX idx_boarddecision_id IF NOT EXISTS FOR (n:BoardDecision) ON (n.id);
CREATE RANGE INDEX idx_intl_id IF NOT EXISTS FOR (n:InternationalInstrument) ON (n.id);

CREATE RANGE INDEX idx_prev_ob_id IF NOT EXISTS FOR (n:PreventiveObligation) ON (n.id);
CREATE RANGE INDEX idx_rem_ob_id IF NOT EXISTS FOR (n:RemedialObligation) ON (n.id);
CREATE RANGE INDEX idx_admin_fine_id IF NOT EXISTS FOR (n:AdministrativeFine) ON (n.id);
CREATE RANGE INDEX idx_crim_pen_id IF NOT EXISTS FOR (n:CriminalPenalty) ON (n.id);

CREATE RANGE INDEX idx_pdata_name IF NOT EXISTS FOR (n:PersonalData) ON (n.name);
CREATE RANGE INDEX idx_sdata_name IF NOT EXISTS FOR (n:SpecialCategoryData) ON (n.name);

CREATE RANGE INDEX idx_ontology_class_label IF NOT EXISTS FOR (n:Class) ON (n.label);
CREATE RANGE INDEX idx_ontology_prop_label IF NOT EXISTS FOR (n:Property) ON (n.label);
CREATE RANGE INDEX idx_external_wikidata_id IF NOT EXISTS FOR (n:ExternalEntity) ON (n.wikidata_id);

// =====================================================================
// Step 5: performance – range indexes on the most frequently queried properties.
// Almost every chatbot query starts by looking a node up by name
// (e.g. MATCH (c:Character {name:'Robb Stark'})), so `name` is indexed on every
// data label. Class.name is used by the INSTANCE_OF / domain-range queries.
// The notebook (section 6) runs EXPLAIN / PROFILE before and after these.
// =====================================================================
CREATE RANGE INDEX character_name IF NOT EXISTS FOR (n:Character) ON (n.name);
CREATE RANGE INDEX house_name     IF NOT EXISTS FOR (n:House)     ON (n.name);
CREATE RANGE INDEX location_name  IF NOT EXISTS FOR (n:Location)  ON (n.name);
CREATE RANGE INDEX event_name     IF NOT EXISTS FOR (n:Event)     ON (n.name);
CREATE RANGE INDEX class_name     IF NOT EXISTS FOR (n:Class)     ON (n.name);
CREATE RANGE INDEX event_year     IF NOT EXISTS FOR (n:Event)     ON (n.year);
CREATE RANGE INDEX actor_name     IF NOT EXISTS FOR (n:Actor)     ON (n.name);
// relationship-property index used by provenance filters (r.source = 'wikidata', ...)
CREATE RANGE INDEX rel_fought_side IF NOT EXISTS FOR ()-[r:FOUGHT_IN]-() ON (r.side);

// To undo (for the "before" measurement):
// DROP INDEX character_name IF EXISTS; DROP INDEX house_name IF EXISTS; ...
SHOW INDEXES YIELD name, type, labelsOrTypes, properties, state;

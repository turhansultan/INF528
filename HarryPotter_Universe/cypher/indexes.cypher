// Range indexes on the properties the chatbot filters on most often (see results/performance.md).
CREATE RANGE INDEX person_name IF NOT EXISTS FOR (n:Person) ON (n.name);
CREATE RANGE INDEX house_name IF NOT EXISTS FOR (n:House) ON (n.name);
CREATE RANGE INDEX organization_name IF NOT EXISTS FOR (n:Organization) ON (n.name);
CREATE RANGE INDEX subject_name IF NOT EXISTS FOR (n:Subject) ON (n.name);
CREATE RANGE INDEX student_entry_year IF NOT EXISTS FOR (n:Student) ON (n.entry_year);
CREATE RANGE INDEX person_wikidata_id IF NOT EXISTS FOR (n:Person) ON (n.wikidata_id);
CREATE RANGE INDEX actor_name IF NOT EXISTS FOR (n:Actor) ON (n.name);

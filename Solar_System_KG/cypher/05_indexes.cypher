// ============================================================================
// INF 528 - Final Project - Neo4j Range Indexes for Query Performance
// ============================================================================

CREATE RANGE INDEX idx_planet_name IF NOT EXISTS FOR (p:Planet) ON (p.name);
CREATE RANGE INDEX idx_planet_type IF NOT EXISTS FOR (p:Planet) ON (p.planet_type);
CREATE RANGE INDEX idx_planet_order IF NOT EXISTS FOR (p:Planet) ON (p.order_from_sun);
CREATE RANGE INDEX idx_moon_name IF NOT EXISTS FOR (m:Moon) ON (m.name);
CREATE RANGE INDEX idx_moon_discovery IF NOT EXISTS FOR (m:Moon) ON (m.discovery_year);
CREATE RANGE INDEX idx_dwarf_name IF NOT EXISTS FOR (d:DwarfPlanet) ON (d.name);
CREATE RANGE INDEX idx_star_name IF NOT EXISTS FOR (s:Star) ON (s.name);
CREATE RANGE INDEX idx_region_name IF NOT EXISTS FOR (r:Region) ON (r.name);
CREATE RANGE INDEX idx_mission_name IF NOT EXISTS FOR (ms:SpaceMission) ON (ms.name);
CREATE RANGE INDEX idx_mission_launch IF NOT EXISTS FOR (ms:SpaceMission) ON (ms.launch_year);
CREATE RANGE INDEX idx_astronomer_name IF NOT EXISTS FOR (a:Astronomer) ON (a.name);
CREATE RANGE INDEX idx_agency_name IF NOT EXISTS FOR (ag:SpaceAgency) ON (ag.name);
CREATE RANGE INDEX idx_planet_qid IF NOT EXISTS FOR (p:Planet) ON (p.wikidata_id);
CREATE RANGE INDEX idx_moon_qid IF NOT EXISTS FOR (m:Moon) ON (m.wikidata_id);

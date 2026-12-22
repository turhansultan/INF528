// ============================================================================
// INF 528 - Final Project - Wikidata Knowledge Base Enrichment (source: 'wikidata')
// Retrieved live via SPARQL (https://query.wikidata.org/sparql) on 2026-12-18T18:16:34Z
// ============================================================================

// 1. Enrich existing domain nodes with Wikidata QID & retrieved scalar properties
MATCH (n:Star {name: 'Sun'}) SET n.wikidata_id = 'Q525', n.wikidata_description = 'star at the centre of the Solar System', n.surface_gravity_ms2 = 274.0, n.density_kgm3 = 162200.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Mercury'}) SET n.wikidata_id = 'Q308', n.wikidata_description = 'first planet from the Sun and smallest among all, tellurian and with extreme temperatures', n.orbital_eccentricity = 0.2056, n.surface_gravity_ms2 = 3.7278, n.density_kgm3 = 5427.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Venus'}) SET n.wikidata_id = 'Q313', n.wikidata_description = 'second planet from the Sun, tellurian and very similar to Earth', n.orbital_eccentricity = 0.0068, n.surface_gravity_ms2 = 8.9, n.density_kgm3 = 5243.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Earth'}) SET n.wikidata_id = 'Q2', n.wikidata_description = 'third planet from the Sun in the Solar System', n.orbital_eccentricity = 0.0167, n.surface_gravity_ms2 = 9.798, n.density_kgm3 = 5513.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Mars'}) SET n.wikidata_id = 'Q111', n.wikidata_description = 'fourth planet from the Sun, tellurian and orange-red due to iron oxide', n.orbital_eccentricity = 0.0934, n.surface_gravity_ms2 = 3.71, n.density_kgm3 = 3933.5, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Jupiter'}) SET n.wikidata_id = 'Q319', n.wikidata_description = 'fifth planet in the Solar System and largest among all, gaseous giant mainly composed of hydrogen and helium', n.orbital_eccentricity = 0.0484, n.surface_gravity_ms2 = 23.1, n.density_kgm3 = 1326.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Saturn'}) SET n.wikidata_id = 'Q193', n.wikidata_description = 'sixth planet in the Solar System, with a ring system mainly composed of ice particles', n.orbital_eccentricity = 0.0539, n.surface_gravity_ms2 = 8.96, n.density_kgm3 = 867.0, n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Uranus'}) SET n.wikidata_id = 'Q324', n.wikidata_description = 'seventh planet in the Solar System, mainly composed of hydrogen and helium', n.orbital_eccentricity = 0.0473, n.surface_gravity_ms2 = 8.7, n.density_kgm3 = 1271.0, n.discovery_date_wikidata = '1781-03-13', n.wikidata_enriched = true;
MATCH (n:Planet {name: 'Neptune'}) SET n.wikidata_id = 'Q332', n.wikidata_description = 'eighth and farthest planet from the Sun in the Solar System, mainly composed of ice and rock', n.orbital_eccentricity = 0.0095, n.surface_gravity_ms2 = 11.0, n.density_kgm3 = 1638.0, n.discovery_date_wikidata = '1846-09-23', n.wikidata_enriched = true;
MATCH (n:DwarfPlanet {name: 'Ceres'}) SET n.wikidata_id = 'Q596', n.wikidata_description = 'dwarf planet in the asteroid belt', n.orbital_eccentricity = 0.0796, n.density_kgm3 = 2162.0, n.discovery_date_wikidata = '1801-01-01', n.wikidata_enriched = true;
MATCH (n:DwarfPlanet {name: 'Pluto'}) SET n.wikidata_id = 'Q339', n.wikidata_description = 'dwarf planet in the Kuiper belt', n.orbital_eccentricity = 0.2488, n.surface_gravity_ms2 = 0.62, n.density_kgm3 = 1850.0, n.discovery_date_wikidata = '1930-02-18', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Moon'}) SET n.wikidata_id = 'Q405', n.wikidata_description = 'Earth\'s only natural satellite', n.orbital_eccentricity = 0.0567, n.surface_gravity_ms2 = 1.62, n.density_kgm3 = 3344.0, n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Phobos'}) SET n.wikidata_id = 'Q7547', n.wikidata_description = 'natural satellite of Mars', n.orbital_eccentricity = 0.0151, n.surface_gravity_ms2 = 0.0057, n.density_kgm3 = 1876.0, n.discovery_date_wikidata = '1877-08-18', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Deimos'}) SET n.wikidata_id = 'Q7548', n.wikidata_description = 'moon of Mars', n.orbital_eccentricity = 0.0002, n.surface_gravity_ms2 = 0.003, n.density_kgm3 = 1470.0, n.discovery_date_wikidata = '1877-08-12', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Io'}) SET n.wikidata_id = 'Q3123', n.wikidata_description = 'innermost of the 4 Galilean moons of Jupiter', n.orbital_eccentricity = 0.0041, n.surface_gravity_ms2 = 1.796, n.density_kgm3 = 3528.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Europa'}) SET n.wikidata_id = 'Q3143', n.wikidata_description = 'Galilean moon of Jupiter', n.orbital_eccentricity = 0.009, n.surface_gravity_ms2 = 1.314, n.density_kgm3 = 3013.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Ganymede'}) SET n.wikidata_id = 'Q3169', n.wikidata_description = 'Galilean moon of Jupiter', n.orbital_eccentricity = 0.0013, n.surface_gravity_ms2 = 1.428, n.density_kgm3 = 1936.0, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Callisto'}) SET n.wikidata_id = 'Q3134', n.wikidata_description = 'second largest Galilean moon of Jupiter and third largest in the solar system', n.orbital_eccentricity = 0.0074, n.surface_gravity_ms2 = 1.235, n.density_kgm3 = 1834.4, n.discovery_date_wikidata = '1610-01-07', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Titan'}) SET n.wikidata_id = 'Q2565', n.wikidata_description = 'largest moon of Saturn', n.orbital_eccentricity = 0.0288, n.surface_gravity_ms2 = 1.354, n.density_kgm3 = 1880.0, n.discovery_date_wikidata = '1655-03-25', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Enceladus'}) SET n.wikidata_id = 'Q3303', n.wikidata_description = 'natural satellite orbiting Saturn', n.orbital_eccentricity = 0.0047, n.discovery_date_wikidata = '1789-08-28', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Rhea'}) SET n.wikidata_id = 'Q15050', n.wikidata_description = 'moon of Saturn', n.orbital_eccentricity = 0.001, n.surface_gravity_ms2 = 0.26, n.density_kgm3 = 1237.0, n.discovery_date_wikidata = '1672-12-23', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Triton'}) SET n.wikidata_id = 'Q3359', n.wikidata_description = 'largest moon of Neptune', n.orbital_eccentricity = 0.0, n.surface_gravity_ms2 = 0.779, n.density_kgm3 = 2061.0, n.discovery_date_wikidata = '1846-10-10', n.wikidata_enriched = true;
MATCH (n:Moon {name: 'Charon'}) SET n.wikidata_id = 'Q6604', n.wikidata_description = 'largest natural satellite of Pluto', n.orbital_eccentricity = 0.0001, n.surface_gravity_ms2 = 0.288, n.density_kgm3 = 1700.0, n.discovery_date_wikidata = '1978-06-22', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Apollo 11'}) SET n.wikidata_id = 'Q43653', n.wikidata_description = 'first Moon landing and fifth crewed flight of the United States Apollo program', n.launch_date_wikidata = '1969-07-16', n.launch_mass_kg = 49734.6, n.launch_site_wikidata = 'Kennedy Space Center Launch Complex 39A', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Mariner 10'}) SET n.wikidata_id = 'Q59131', n.wikidata_description = 'American space probe', n.launch_date_wikidata = '1973-11-03', n.cospar_id = '1973-085A', n.launch_mass_kg = 502.9, n.launch_site_wikidata = 'Cape Canaveral Launch Complex 36', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Voyager 1'}) SET n.wikidata_id = 'Q48469', n.wikidata_description = 'space probe launched by NASA to study the outer Solar System, furthest spacecraft from Earth', n.launch_date_wikidata = '1977-09-05', n.cospar_id = '1977-084A', n.launch_mass_kg = 815.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Voyager 2'}) SET n.wikidata_id = 'Q48475', n.wikidata_description = 'space probe launched by NASA to study the outer Solar System, second furthest spacecraft from Earth after Voyager 1', n.launch_date_wikidata = '1977-08-20', n.cospar_id = '1977-076A', n.launch_mass_kg = 815.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Galileo'}) SET n.wikidata_id = 'Q105425030', n.wikidata_description = 'NASA robotic space probe that studied the Jupiter system, as well as asteroids Gaspra and Ida', n.launch_date_wikidata = '1989-10-18', n.cospar_id = '1989-084B', n.launch_mass_kg = 2223.0, n.launch_site_wikidata = 'Kennedy Space Center Launch Complex 39B', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Cassini-Huygens'}) SET n.wikidata_id = 'Q165585', n.wikidata_description = 'NASA space mission sent to the Saturn system', n.launch_date_wikidata = '1997-10-15', n.launch_mass_kg = 5712.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 40', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'MESSENGER'}) SET n.wikidata_id = 'Q182539', n.wikidata_description = 'seventh mission of the Discovery program, orbital reconnaissance of the planet Mercury (2004–2015)', n.launch_date_wikidata = '2004-08-03', n.cospar_id = '2004-030A', n.launch_mass_kg = 1107.9, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 17B', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'New Horizons'}) SET n.wikidata_id = 'Q48461', n.wikidata_description = 'NASA probe that visited Pluto and Kuiper belt object 486958 Arrokoth', n.launch_date_wikidata = '2006-01-19', n.cospar_id = '2006-001A', n.launch_mass_kg = 478.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;
MATCH (n:SpaceMission {name: 'Juno'}) SET n.wikidata_id = 'Q48546', n.wikidata_description = 'NASA spacecraft orbiting the planet Jupiter', n.launch_date_wikidata = '2011-08-05', n.cospar_id = '2011-040A', n.launch_mass_kg = 3625.0, n.launch_site_wikidata = 'Cape Canaveral Space Launch Complex 41', n.wikidata_enriched = true;

// 2. Create Wikidata-sourced Astronomer nodes (source: 'wikidata')
MERGE (a:Astronomer {wikidata_id: 'Q106559'}) SET a += {name: 'Asaph Hall', wikidata_id: 'Q106559', source: 'wikidata', birth_year: 1829, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q39599'}) SET a += {name: 'Christiaan Huygens', wikidata_id: 'Q39599', source: 'wikidata', birth_year: 1629, nationality: 'Dutch Republic'};
MERGE (a:Astronomer {wikidata_id: 'Q190232'}) SET a += {name: 'Clyde Tombaugh', wikidata_id: 'Q190232', source: 'wikidata', birth_year: 1906, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q307'}) SET a += {name: 'Galileo Galilei', wikidata_id: 'Q307', source: 'wikidata', birth_year: 1564, nationality: 'Grand Duchy of Tuscany'};
MERGE (a:Astronomer {wikidata_id: 'Q14279'}) SET a += {name: 'Giovanni Domenico Cassini', wikidata_id: 'Q14279', source: 'wikidata', birth_year: 1625};
MERGE (a:Astronomer {wikidata_id: 'Q14280'}) SET a += {name: 'Giuseppe Piazzi', wikidata_id: 'Q14280', source: 'wikidata', birth_year: 1746};
MERGE (a:Astronomer {wikidata_id: 'Q155013'}) SET a += {name: 'Heinrich Louis d\'Arrest', wikidata_id: 'Q155013', source: 'wikidata', birth_year: 1822, nationality: 'Kingdom of Prussia'};
MERGE (a:Astronomer {wikidata_id: 'Q315845'}) SET a += {name: 'James W. Christy', wikidata_id: 'Q315845', source: 'wikidata', birth_year: 1938, nationality: 'United States'};
MERGE (a:Astronomer {wikidata_id: 'Q76431'}) SET a += {name: 'Johann Gottfried Galle', wikidata_id: 'Q76431', source: 'wikidata', birth_year: 1812, nationality: 'Kingdom of Prussia'};
MERGE (a:Astronomer {wikidata_id: 'Q20015'}) SET a += {name: 'John Couch Adams', wikidata_id: 'Q20015', source: 'wikidata', birth_year: 1819, nationality: 'United Kingdom of Great Britain and Ireland'};
MERGE (a:Astronomer {wikidata_id: 'Q76684'}) SET a += {name: 'Simon Marius', wikidata_id: 'Q76684', source: 'wikidata', birth_year: 1573, nationality: 'Principality of Ansbach'};
MERGE (a:Astronomer {wikidata_id: 'Q104154'}) SET a += {name: 'Urbain Le Verrier', wikidata_id: 'Q104154', source: 'wikidata', birth_year: 1811, nationality: 'France'};
MERGE (a:Astronomer {wikidata_id: 'Q14277'}) SET a += {name: 'William Herschel', wikidata_id: 'Q14277', source: 'wikidata', birth_year: 1738, nationality: 'United Kingdom of Great Britain and Ireland'};
MERGE (a:Astronomer {wikidata_id: 'Q110869'}) SET a += {name: 'William Lassell', wikidata_id: 'Q110869', source: 'wikidata', birth_year: 1799, nationality: 'United Kingdom'};

// 3. Create Wikidata-sourced SpaceAgency nodes (source: 'wikidata')
MERGE (ag:SpaceAgency {wikidata_id: 'Q249373'}) SET ag += {name: 'Applied Physics Laboratory', full_name: 'Applied Physics Laboratory', wikidata_id: 'Q249373', source: 'wikidata', country: 'United States'};
MERGE (ag:SpaceAgency {wikidata_id: 'Q189325'}) SET ag += {name: 'JPL', full_name: 'Jet Propulsion Laboratory', wikidata_id: 'Q189325', source: 'wikidata', country: 'United States'};
MERGE (ag:SpaceAgency {wikidata_id: 'Q23548'}) SET ag += {name: 'NASA', full_name: 'National Aeronautics and Space Administration', wikidata_id: 'Q23548', source: 'wikidata', country: 'United States'};

// 4. Create DISCOVERED_BY relationships tagged with source: 'wikidata'
MATCH (b:Planet {name: 'Uranus'}), (a:Astronomer {wikidata_id: 'Q14277'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q20015'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q104154'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q76431'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Planet {name: 'Neptune'}), (a:Astronomer {wikidata_id: 'Q155013'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:DwarfPlanet {name: 'Ceres'}), (a:Astronomer {wikidata_id: 'Q14280'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:DwarfPlanet {name: 'Pluto'}), (a:Astronomer {wikidata_id: 'Q190232'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Phobos'}), (a:Astronomer {wikidata_id: 'Q106559'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Deimos'}), (a:Astronomer {wikidata_id: 'Q106559'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Io'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Europa'}), (a:Astronomer {wikidata_id: 'Q76684'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Europa'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Ganymede'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Callisto'}), (a:Astronomer {wikidata_id: 'Q307'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Titan'}), (a:Astronomer {wikidata_id: 'Q39599'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Enceladus'}), (a:Astronomer {wikidata_id: 'Q14277'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Rhea'}), (a:Astronomer {wikidata_id: 'Q14279'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Triton'}), (a:Astronomer {wikidata_id: 'Q110869'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';
MATCH (b:Moon {name: 'Charon'}), (a:Astronomer {wikidata_id: 'Q315845'}) MERGE (b)-[r:DISCOVERED_BY]->(a) SET r.source = 'wikidata', r.wikidata_property = 'P61';

// 5. Create OPERATED_BY relationships tagged with source: 'wikidata'
MATCH (m:SpaceMission {name: 'Apollo 11'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Mariner 10'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Voyager 1'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Voyager 2'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Galileo'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'MESSENGER'}), (ag:SpaceAgency {wikidata_id: 'Q249373'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'MESSENGER'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'New Horizons'}), (ag:SpaceAgency {wikidata_id: 'Q23548'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';
MATCH (m:SpaceMission {name: 'Juno'}), (ag:SpaceAgency {wikidata_id: 'Q189325'}) MERGE (m)-[r:OPERATED_BY]->(ag) SET r.source = 'wikidata', r.wikidata_property = 'P137';

// 6. Link newly created Wikidata Astronomer & SpaceAgency nodes to RDFS Ontology
MATCH (n) WHERE (n:Astronomer OR n:SpaceAgency) UNWIND labels(n) AS lbl MATCH (cls:Resource:rdfs__Class {rdfs__label: lbl}) MERGE (n)-[:INSTANCE_OF]->(cls);

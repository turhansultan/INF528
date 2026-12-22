# Neo4j Range Indexing Performance Report (EXPLAIN & PROFILE)

**Active Range Indexes Created:** **14**  
**Total PROFILE DB Hits (6 Benchmark Queries):** **321 → 168** (**-47.7%** reduction)

## 1. Before vs. After Indexing Comparison

| Query | Description | Rows | Plan Before (`EXPLAIN`) | Plan After (`EXPLAIN`) | DB Hits Before | DB Hits After | Reduction | Median ms (Before → After) |
|---|---|---:|---|---|---:|---:|---:|---|
| **Q1** | Exact Moon Lookup + Inferred Orbit | 1 | `NodeByLabelScan` | `NodeIndexSeek` | 32 | 9 | **-71.9%** | 1.959 → 1.345 ms |
| **Q2** | Range Filter on Moon Discovery Year + Wikidata Discoverer | 7 | `NodeByLabelScan` | `NodeIndexSeek + NodeIndexSeekByRange` | 88 | 56 | **-36.4%** | 3.292 → 1.349 ms |
| **Q3** | Planet Type Equality Filter + Moon Count | 2 | `NodeByLabelScan` | `NodeIndexSeek` | 42 | 28 | **-33.3%** | 1.865 → 1.315 ms |
| **Q4** | SpaceMission Lookup + Chained Inferred Region | 1 | `NodeByLabelScan` | `NodeIndexSeek` | 26 | 9 | **-65.4%** | 2.127 → 1.053 ms |
| **Q5** | 5-Hop Path-Finding Between Indexed Endpoints | 1 | `NodeByLabelScan` | `NodeIndexSeek` | 80 | 36 | **-55.0%** | 2.04 → 1.276 ms |
| **Q6** | Wikidata Astronomer Lookup -> Discovered Moons | 1 | `NodeByLabelScan` | `NodeIndexSeek` | 53 | 30 | **-43.4%** | 1.41 → 2.023 ms |

## 2. Benchmark Cypher Queries (Q1–Q6)

### Q1 — Exact Moon Lookup + Inferred Orbit
```cypher
MATCH (m:Moon {name: 'Europa'})-[r:ORBITS_SUN_INDIRECTLY]->(s:Star) RETURN m.name AS moon, s.name AS star, r.via_body AS via_body, r.inferred AS inferred
```

### Q2 — Range Filter on Moon Discovery Year + Wikidata Discoverer
```cypher
MATCH (m:Moon)-[r:DISCOVERED_BY]->(a:Astronomer) WHERE m.discovery_year >= 1610 AND m.discovery_year <= 1700 RETURN m.name AS moon, m.discovery_year AS year, a.name AS discoverer, r.source AS source ORDER BY m.discovery_year
```

### Q3 — Planet Type Equality Filter + Moon Count
```cypher
MATCH (p:Planet {planet_type: 'Gas Giant'}) OPTIONAL MATCH (m:Moon)-[:ORBITS]->(p) RETURN p.name AS planet, p.known_moons_total AS total_moons, count(m) AS modeled_moons
```

### Q4 — SpaceMission Lookup + Chained Inferred Region
```cypher
MATCH (ms:SpaceMission {name: 'Apollo 11'})-[r:EXPLORED_REGION]->(reg:Region) RETURN ms.name AS mission, reg.name AS region, r.inferred AS inferred, r.chained_from_inferred AS chained
```

### Q5 — 5-Hop Path-Finding Between Indexed Endpoints
```cypher
MATCH p = shortestPath((ms:SpaceMission {name: 'Apollo 11'})-[:ORBITS|EXPLORED*..8]-(m:Moon {name: 'Charon'})) RETURN [n IN nodes(p) | n.name] AS path_nodes, length(p) AS hops
```

### Q6 — Wikidata Astronomer Lookup -> Discovered Moons
```cypher
MATCH (m:Moon)-[r:DISCOVERED_BY]->(a:Astronomer {name: 'Galileo Galilei'}) RETURN a.name AS astronomer, collect(m.name) AS moons, r.source AS source
```

## 3. Active Range Indexes

| Index Name | Label | Property | State |
|---|---|---|---|
| `idx_agency_name` | `SpaceAgency` | `name` | `ONLINE` |
| `idx_astronomer_name` | `Astronomer` | `name` | `ONLINE` |
| `idx_dwarf_name` | `DwarfPlanet` | `name` | `ONLINE` |
| `idx_mission_launch` | `SpaceMission` | `launch_year` | `ONLINE` |
| `idx_mission_name` | `SpaceMission` | `name` | `ONLINE` |
| `idx_moon_discovery` | `Moon` | `discovery_year` | `ONLINE` |
| `idx_moon_name` | `Moon` | `name` | `ONLINE` |
| `idx_moon_qid` | `Moon` | `wikidata_id` | `ONLINE` |
| `idx_planet_name` | `Planet` | `name` | `ONLINE` |
| `idx_planet_order` | `Planet` | `order_from_sun` | `ONLINE` |
| `idx_planet_qid` | `Planet` | `wikidata_id` | `ONLINE` |
| `idx_planet_type` | `Planet` | `planet_type` | `ONLINE` |
| `idx_region_name` | `Region` | `name` | `ONLINE` |
| `idx_star_name` | `Star` | `name` | `ONLINE` |

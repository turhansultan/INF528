# Neo4j indexing experiment

| Query | Stage | Start operator | DB hits | Median ms |
|---|---|---|---|---|
| Q_name_lookup | graph before | NodeByLabelScan | 128 | 0.77 |
| Q_name_lookup | graph after | NodeIndexSeek | 3 | 0.453 |
| Q_two_hop | graph before | DirectedRelationshipTypeScan | 208 | 0.571 |
| Q_two_hop | graph after | NodeIndexSeek | 24 | 0.354 |
| Q_shortest_path | graph before | NodeByLabelScan | 333 | 0.547 |
| Q_shortest_path | graph after | NodeIndexSeek | 83 | 0.379 |
| Q_org_members | graph before | NodeByLabelScan | 53 | 0.412 |
| Q_org_members | graph after | NodeIndexSeek | 48 | 0.306 |
| Q_year_range | graph before | NodeByLabelScan | 61 | 0.484 |
| Q_year_range | graph after | NodeIndexSeekByRange | 13 | 0.381 |
| Q_name_lookup | scaled before | NodeByLabelScan | 200128 | 19.703 |
| Q_name_lookup | scaled after | NodeIndexSeek | 3 | 0.508 |
| Q_two_hop | scaled before | DirectedRelationshipTypeScan | 208 | 0.399 |
| Q_two_hop | scaled after | NodeIndexSeek | 24 | 0.251 |
| Q_shortest_path | scaled before | NodeByLabelScan | 400333 | 37.541 |
| Q_shortest_path | scaled after | NodeIndexSeek | 83 | 0.322 |
| Q_org_members | scaled before | NodeByLabelScan | 53 | 0.339 |
| Q_org_members | scaled after | NodeIndexSeek | 48 | 0.364 |
| Q_year_range | scaled before | NodeByLabelScan | 137581 | 20.427 |
| Q_year_range | scaled after | NodeIndexSeekByRange | 75053 | 22.728 |

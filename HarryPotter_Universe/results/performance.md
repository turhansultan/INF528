# Performance measurements

## Indexing on the corrected graph

Neo4j Community 5.26.0 ran on the same host as the Python 3.12 client. We used EXPLAIN to read each plan and PROFILE to sum DB hits over the operator tree. We consumed each result, warmed the query 30 times and then timed 300 runs on the graph and 100 at the larger size. The synthetic workload added 50,000 Person and 50,000 Person + Student nodes without edges. The seven range indexes cover six name or QID lookups and the student entry year.

| Query | Nodes | DB hits before → after | Median ms before → after |
|---|---:|---:|---:|
| Name | 193 | 128 → 3 | 0.770 → 0.453 |
| Two hops | 193 | 208 → 24 | 0.571 → 0.354 |
| Shortest path | 193 | 333 → 83 | 0.547 → 0.379 |
| Organization | 193 | 53 → 48 | 0.412 → 0.306 |
| Year range | 193 | 61 → 13 | 0.484 → 0.381 |
| Name | 100,193 | 200,128 → 3 | 19.703 → 0.508 |
| Two hops | 100,193 | 208 → 24 | 0.399 → 0.251 |
| Shortest path | 100,193 | 400,333 → 83 | 37.541 → 0.322 |
| Organization | 100,193 | 53 → 48 | 0.339 → 0.364 |
| Year range | 100,193 | 137,581 → 75,053 | 20.427 → 22.728 |

Name and path lookups switched from NodeByLabelScan to NodeIndexSeek. The two-hop query started with DirectedRelationshipTypeScan before indexing. The year range used NodeIndexSeekByRange afterwards. With many matching students the year query took longer, even with fewer DB hits. The larger experiment mainly stresses the starting lookup. Timings include client overhead and vary by machine and cache state.

The run restored all seven indexes and left 193 nodes and 563 relationships. See [plans and p95](indexing.json) and [operator table](indexing.md). Rerunning the experiment regenerates these two supporting files. The table above records the submitted measurement.

## Schema pruning in GPT-6 Luna Flex

The full and pruned modes each used the same 45 translated tasks. The first input is the prompt for the initial Text2Cypher call. Totals include the answer stage and a single repair for English R1 with pruning.

| Metric | Full | Pruned |
|---|---:|---:|
| Requests | 90 | 91 |
| Mean first input, tokens | 1,637.76 | 733.31 |
| All input tokens | 93,618 | 53,377 |
| Cached input tokens | 40,228 | 0 |
| Output tokens | 10,663 | 11,291 |
| Estimated cost for 45 answers, USD | 0.00554 | 0.00549 |
| Mean wall time, seconds per answer | 10.52 | 11.35 |
| Median wall time, seconds per answer | 7.58 | 7.90 |
| Automatic passes | 43/45 | 45/45 |

Pruning reduced mean first-input tokens by 55.2%. Mean elapsed time rose by 0.84 seconds using unrounded times. English P3 with pruning took 123.57 seconds and Turkish P2 in full mode took 119.25 seconds. With one trial per condition, network variation and caching limit comparisons. The estimates use the application rates at the time of the run. They are not invoices. See the flex group in [comparison.json](flex/comparison.json) and the individual [responses](answers.csv).

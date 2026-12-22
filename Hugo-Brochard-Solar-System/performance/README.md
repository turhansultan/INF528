# Performance measurements

## Indexing on Neo4j Aura

The following measurements were transcribed from Aura Query in Cypher 25 with the cost planner and pipelined runtime. Each pair uses the same MATCH and RETURN. EXPLAIN predicted a NodeByLabelScan before indexing and a NodeIndexSeek after indexing in both cases. PROFILE confirmed these operators and the following runtime measurements.

| Query and index state | Rows at first operator | Result rows | DB hits | Pipeline ms | Aura completion ms | Allocated bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ganymede, before | 50 | 1 | 102 | 0.645 | 51 | 304 |
| Ganymede, after | 1 | 1 | 3 | 0.797 | 25 | 304 |
| Venus and Mercury, before | 8 | 2 | 19 | 0.406 | 24 | 304 |
| Venus and Mercury, after | 2 | 2 | 12 | 1.797 | 32 | 304 |

The reduction in logical accesses was (102 − 3) / 102 = 97.06% for SolarMoon.name and (19 − 12) / 19 = 36.84% for SolarPlanet.name. Looking up one of fifty moons saved more work than selecting two of eight planets. Both pipeline times rose. Aura completion times moved in opposite directions. One observation per condition cannot establish a stable latency improvement.

To reproduce on a separate empty database, run the numbered Cypher files 01 through 04 in order. Execute the first pair in [queries.cypher](queries.cypher), create only the moon index from [05_indexes.cypher](../cypher/05_indexes.cypher), wait for ONLINE using SHOW INDEXES and repeat that pair. Do the same for the planet pair and index. Keep the baseline measurements before adding each index. Use the archived Wikidata import afterwards for the full project.

## Schema pruning on Qwen3 4B

The [benchmark](../evaluation/schema_pruning.py) varied the schema block while holding instructions and questions constant. Each question ran twice per condition with reversed ordering in the second round. One warm-up was excluded. Each call generated one candidate without retries. The [60 measurements](../evaluation/schema_pruning.jsonl) cover Text2Cypher generation only.

| Metric | Full | Pruned |
| --- | ---: | ---: |
| Calls | 30 | 30 |
| Input tokens, total | 15,188 | 6,796 |
| Output tokens, total | 1,098 | 1,202 |
| All tokens, total | 16,286 | 7,998 |
| Mean input tokens | 506.27 | 226.53 |
| Mean generation time, ms | 1,302.47 | 1,461.80 |
| Median generation time, ms | 1,165.50 | 1,420.50 |
| Accepted by the local compiler | 16/30 | 4/30 |

Pruning cut input tokens by 55.25% and total tokens by 50.89%. Mean response time increased by 12.23%. Output length grew by 9.47%. The measurements cannot isolate the cause of the slowdown. With shorter prompts the model sometimes used WHERE equality filters outside the parser's accepted grammar, including E1 through E3. Acceptance tests compatibility with the local parser. A query that passes can still retrieve incorrect facts. The end-to-end chatbot uses separate instructions and can retry once, so its score is a separate measure.

To repeat without overwriting evidence, use a fresh copy of the project. Move the archived schema_pruning.jsonl out of that copy's evaluation directory. Start Ollama, complete chatbot setup and run the following from the project root.

    ~/.venvs/inf528-solar/bin/python evaluation/schema_pruning.py

# Task 5 Performance Report

Consolidated saved indexing and schema-pruning measurements. Benchmark Q1-Q5 identify five performance cases, independently of chatbot evaluation Q1-Q15.

## Indexing

Generated (UTC): 2026-12-21T04:50:49.529621+00:00

Database: 224 nodes, 1565 relationships, 181 data nodes.
Method: 2 warm-up runs and 7 measured runs per query per state; median values reported. Before state has zero :Label(name) range indexes; after state has 14 :Label(name) range indexes.

| Query | db hits before | db hits after | reduction | server ms before | server ms after | plan before | plan after |
|---|---:|---:|---:|---:|---:|---|---|
| Q1 Entity information (Hero lookup by name) | 48 | 3 | 93.8% | 1.000 | 1.000 | ProduceResults -> Projection -> Filter -> NodeByLabelScan | ProduceResults -> Projection -> NodeIndexSeek |
| Q2 Relationship (Hero -WIELDS-> Weapon) | 33 | 12 | 63.6% | 1.000 | 1.000 | ProduceResults -> Projection -> Filter -> Expand(All) -> NodeByLabelScan | ProduceResults -> Projection -> Filter -> Expand(All) -> NodeIndexSeek |
| Q3 Path-finding (Mjolnir to Wade Wilson, 4 hops) | 129 | 71 | 45.0% | 1.000 | 1.000 | ProduceResults -> Projection -> ShortestPath -> CartesianProduct -> Filter -> NodeByLabelScan -> Filter -> NodeByLabelScan | ProduceResults -> Projection -> ShortestPath -> MultiNodeIndexSeek |
| Q4 Listing (Heroes in a Film) | 120 | 75 | 37.5% | 1.000 | 1.000 | ProduceResults -> Sort -> Projection -> Filter -> Expand(All) -> Filter -> NodeByLabelScan | ProduceResults -> Sort -> Projection -> Filter -> Expand(All) -> NodeIndexSeek |
| Q5 Comparison (teammate counts) | 87 | 46 | 47.1% | 1.000 | 1.000 | ProduceResults -> Sort -> EagerAggregation -> Filter -> Expand(All) -> Filter -> NodeByLabelScan | ProduceResults -> OrderedAggregation -> Filter -> Expand(All) -> NodeIndexSeek |

Plan strings list the PROFILE operator sequence.

## Schema pruning

Generated (UTC): 2026-12-21T15:09:14.732989+00:00

Catalog entries introspected live: 181. Encoding: cl100k_base (tiktoken).

| Question type | Example question | full tok | label-pruned tok | catalog-pruned tok (pick_entities) | combined tok | combined saved |
|---|---|---:|---:|---:|---:|---:|
| Entity information | What is Tony Stark's alias? | 3379 | 361 | 1254 | 129 | 96.2% |
| Relationship | Which weapon does Thor wield? | 3379 | 486 | 1262 | 204 | 94.0% |
| Path-finding | How is the Eye of Agamotto connected to Jon Favreau? | 3379 | 949 | 1269 | 319 | 90.6% |
| Listing | List the heroes who are members of the Avengers. | 3379 | 852 | 1264 | 236 | 93.0% |
| Comparison | Who has more teammates, Tony Stark or Steve Rogers? | 3379 | 1207 | 1264 | 401 | 88.1% |
| Average | | 3379 | 771 | 1263 | 258 | 92.4% |

Full = all 14 labels/properties, 26 relationship types, 181 catalog entries.
Label-pruned = relevant labels/properties/relationships with catalog filtered by those labels.
Catalog-pruned = full schema with catalog reduced by notebook pick_entities logic.
Combined = relevant labels/properties/relationships with pick_entities catalog.

LLM model: nvidia/nemotron-3.5-super-vl:free.
LLM response-time measurement: measured=True. Median of 3 timed runs (+1 warm-up) per prompt against OpenRouter model nvidia/nemotron-3.5-super-vl:free.

| Question type | full-schema ms | combined-pruned ms | time saved |
|---|---:|---:|---:|
| Entity information | 6005 | 5299 | 11.8% |
| Relationship | 16736 | 7527 | 55.0% |
| Path-finding | 74042 | 24290 | 67.2% |
| Listing | 8515 | 6926 | 18.7% |
| Comparison | 24727 | 28572 | -15.5% |
| Average | 26005 | 14522.8 | 44.2% |

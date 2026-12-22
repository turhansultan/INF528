# Performance Optimization Report: Range Indexing & Schema Pruning (Task 5)

## Part A — Neo4j Range Indexing (`EXPLAIN` & `PROFILE` Before vs. After)

- **Range Indexes Created:** `22` (all ONLINE on `kvkkfinal`)
- **Total `PROFILE` DB Hits (8 queries):** **624 → 308 (-50.6%)**
- **Sum of Warm Median Latencies (30 runs/query):** **14.511 ms → 12.001 ms (-17.3%)**

| ID | Benchmark Query | Indexed Target | `EXPLAIN` Scan Operator (Before → After) | `PROFILE` DB Hits (Before → After) | DB Hit Savings | Median ms (Before → After) |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| IQ1 | Article ID Point Lookup | `:Article(id)` | `NodeByLabelScan` → `NodeIndexSeek` | 75 → 4 | **-94.7%** | 1.215 → 1.505 |
| IQ2 | Article Name Lookup + Obligation Join | `:Article(name)` | `DirectedRelationshipTypeScan` → `NodeIndexSeek` | 29 → 5 | **-82.8%** | 1.551 → 1.436 |
| IQ3 | Article Range Query (articleNo 10..18) | `:Article(articleNo)` | `NodeByLabelScan` → `NodeIndexSeekByRange` | 93 → 21 | **-77.4%** | 2.104 → 1.520 |
| IQ4 | ProcessingActivity Audit by ID (Inferred) | `:ProcessingActivity(id)` | `NodeByLabelScan` → `NodeIndexSeek` | 34 → 19 | **-44.1%** | 1.893 → 1.493 |
| IQ5 | ProcessingActivity Filter by Sector | `:ProcessingActivity(sector)` | `NodeByLabelScan` → `NodeIndexSeek` | 35 → 22 | **-37.1%** | 1.683 → 1.468 |
| IQ6 | RDFS Ontology subClassOf* Lookup | `:Class(label)` | `NodeByLabelScan` → `NodeIndexSeek` | 118 → 39 | **-67.0%** | 2.221 → 1.433 |
| IQ7 | 5-Hop Constitutional Grounding Path | `:ProcessingActivity(id)` | `NodeByLabelScan` → `NodeIndexSeek` | 181 → 166 | **-8.3%** | 2.178 → 2.017 |
| IQ8 | Wikidata External Entity Lookup by QID | `:ExternalEntity(wikidata_id)` | `NodeByLabelScan` → `NodeIndexSeek` | 59 → 32 | **-45.8%** | 1.666 → 1.129 |

## Part B — Dynamic Question-Aware Schema Pruning (Full vs. Pruned Schema)

- **Mean Text2Cypher Prompt Tokens (15 questions):** **5132.3 → 2839.9 (-44.7%)**
- **Total Text2Cypher Prompt Tokens (15 questions):** **76984 → 42599 (-44.7%)**
- **Mean Text2Cypher Latency:** **11155.9 ms → 10977.8 ms (-1.6%)**
- **Mean End-to-End Latency:** **28968.7 ms → 27646.4 ms (-4.6%)**
- **Accuracy Preservation:** Full Schema **93.3%** vs. Pruned Schema **93.3%**

| ID | Question Type | Active Modules | T2C Prompt Tokens (Full → Pruned) | Token Savings | T2C Latency ms (Full → Pruned) | Verdict (Full / Pruned) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| Q01 | Entity information | 4/9 | 5127 → 3155 | **-38.5%** | 14309 → 13925 | CORRECT / CORRECT |
| Q02 | Entity information | 4/9 | 5124 → 3088 | **-39.7%** | 5986 → 8625 | CORRECT / CORRECT |
| Q03 | Entity information | 5/9 | 5135 → 3200 | **-37.7%** | 12643 → 6680 | CORRECT / CORRECT |
| Q04 | Relationship | 4/9 | 5135 → 2925 | **-43.0%** | 9264 → 8596 | CORRECT / CORRECT |
| Q05 | Relationship | 5/9 | 5129 → 2944 | **-42.6%** | 6007 → 10650 | CORRECT / CORRECT |
| Q06 | Relationship | 4/9 | 5121 → 2723 | **-46.8%** | 7386 → 6177 | CORRECT / CORRECT |
| Q07 | Path-finding | 4/9 | 5144 → 2995 | **-41.8%** | 9838 → 10398 | CORRECT / CORRECT |
| Q08 | Path-finding | 4/9 | 5132 → 2755 | **-46.3%** | 12213 → 12568 | CORRECT / CORRECT |
| Q09 | Path-finding | 4/9 | 5150 → 3291 | **-36.1%** | 21772 → 22880 | CORRECT / CORRECT |
| Q10 | Listing | 4/9 | 5144 → 2767 | **-46.2%** | 8567 → 7650 | CORRECT / CORRECT |
| Q11 | Listing | 2/9 | 5131 → 1976 | **-61.5%** | 6988 → 6644 | PARTIAL / PARTIAL |
| Q12 | Listing | 3/9 | 5112 → 2715 | **-46.9%** | 8976 → 7586 | CORRECT / CORRECT |
| Q13 | Comparison | 4/9 | 5132 → 2771 | **-46.0%** | 12436 → 14687 | CORRECT / CORRECT |
| Q14 | Comparison | 4/9 | 5141 → 2232 | **-56.6%** | 10776 → 13385 | CORRECT / CORRECT |
| Q15 | Comparison | 4/9 | 5127 → 3062 | **-40.3%** | 20178 → 14216 | CORRECT / CORRECT |

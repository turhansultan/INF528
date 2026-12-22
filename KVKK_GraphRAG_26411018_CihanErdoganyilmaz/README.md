# INF 528 — Final Project: Scaling the Knowledge Graph — Full-Scale 6698 KVKK GraphRAG System

**Author:** Cihan Erdoğanyılmaz (26411018) — M.Sc. in Computer Engineering, Galatasaray University  
**Course:** INF 528 – Advanced Topics in Computer Engineering  
**Instructor:** Dr. Sultan N. Turhan (Lecturer Dr., Galatasaray University)  
**Scope Delivered:** Complete **3-Person + Bonus** specification (completed by a 1-person team)

---

## Links (Course Repository & Submission)

- **Course Repository:** https://github.com/turhansultan/INF528
- **Forked GitHub Repository:** https://github.com/icgcihan/INF528 (Project folder: `KVKK_GraphRAG_26411018_CihanErdoganyilmaz/`)
- **Pull Request Link:** https://github.com/turhansultan/INF528/pull/6

---

## Executive Summary & Key Metrics

Building directly on Assignment #4 (*Turkish Personal Data Protection Law — Law No. 6698 KVKK*), this final project scales the prototype into a full-scale, performance-optimized, Wikidata-enriched **Explainable GraphRAG** system:

`Scaled LPG (105 nodes, 216 explicit rels) → RDFS Ontology (40 classes, 376 triples) + 3-Stage Chained Inference (8 rules, 145 inferred rels) → Live Wikidata SPARQL Enrichment (15 QIDs, 19 wikidata edges) → 22 Neo4j Range Indexes + 9-Module Dynamic Schema Pruner → 15-Question Gold-Standard Evaluation`

| Dimension | Assignment #4 | Final Project (Full-Scale) | Highlight |
| :--- | :---: | :---: | :--- |
| **Domain Nodes / Explicit Rels** | 62 / 107 | **105 / 216** *(201 total nodes)* | +69% nodes, +102% explicit edges |
| **RDFS Ontology (`rdflib-neo4j`)** | 31 cls / 261 triples | **40 cls (4 levels) / 42 props / 376 triples** | 119/119 `INSTANCE_OF`, **0** Domain/Range violations |
| **Chained Cypher Inference** | 6 rules / 43 edges | **8 rules (3-stage chain) / 145 `inferred: true` edges** | **0** false positives on Private & Public controls |
| **Wikidata Enrichment (`SPARQL`)** | — | **15 QIDs / 14 `:ExternalEntity` / 19 `source: "wikidata"` edges** | Full ambiguity resolution & 3-way provenance |
| **Range Indexing (`EXPLAIN`/`PROFILE`)** | — | **22 Range Indexes** | **624 → 308 DB Hits (-50.6%)**, up to **-94.7%**, **8/8** Index Seeks |
| **Dynamic Schema Pruning** | — | **9 Modular Slices** (`chatbot/schema_pruner.py`) | **5,132 → 2,840 T2C Tokens (-44.7%)**, latency **-4.6%** end-to-end |
| **Quantitative Evaluation** | 7 Qs (no gold std) | **15 Gold-Standard Qs (3/type, incl. 4–5 hop & Wikidata-only)** | **14 / 15 (93.3%)** accuracy (Full & Pruned identical!) |

---

## Repository Structure

```text
.
├── README.md                              # Project overview, metrics, links & execution guide
├── .env.example                           # Environment variable template (NO API keys committed)
├── requirements.txt                       # Python dependencies
├── docs/
│   ├── source_text_kvkk_scaled.md         # Expanded public Turkish/EU KVKK legislative corpus
│   └── entity_relation_list.md            # Scaled schema & 3-tier provenance inventory
├── cypher/
│   ├── 01_lpg_create.cypher               # Task 1: 105 domain nodes, 216 explicit relationships
│   ├── 02_ontology_and_inference.cypher   # Task 2: INSTANCE_OF + 8 chained Cypher inference rules
│   ├── 03_wikidata_enrichment.cypher      # Task 6: Deterministic Wikidata properties & source:"wikidata" edges
│   ├── 04_indexes.cypher                  # Task 5A: 22 Neo4j Range Indexes
│   ├── 05_verification_queries.cypher     # Validation, 4-5 hop paths, control groups & provenance checks
│   └── graph_export.cypher                # Complete standalone Cypher export (LPG + RDFS + Inference + Wikidata + Indexes)
├── ontology/
│   ├── build_ontology.py                  # Builds 40-class / 376-triple RDFS Turtle ontology
│   ├── kvkk_ontology.ttl                  # Full RDFS ontology in Turtle format
│   └── load_ontology.py                   # Loads kvkk_ontology.ttl into Neo4j via rdflib-neo4j
├── wikidata/
│   ├── enrich_wikidata.py                 # Live Wikidata SPARQL enrichment & Neo4j integration
│   ├── entity_linking_table.md            # Complete 15-node QID linking table & ambiguity resolution notes
│   └── wikidata_enrichment.json           # Structured live SPARQL retrieval log
├── chatbot/
│   ├── schema_pruner.py                   # Task 5B: 9-module dynamic question-aware schema pruner
│   ├── graphrag_chatbot.py                # Tasks 3 & 6D: Dual-output Text2Cypher GraphRAG (3-way provenance)
│   ├── graphrag_chatbot.ipynb             # Self-contained Google Colab notebook (zero API keys)
│   ├── eval_questions.json                # Task 4: 15 questions (3/type) with human-authored gold standards
│   ├── run_evaluation.py                  # Runs Full vs. Pruned 15-Q eval + accuracy & error analysis
│   ├── evaluation_results.json            # Full structured evaluation logs
│   └── evaluation_results.md              # Human-readable accuracy table, traces & error analysis
├── performance/
│   ├── run_indexing_benchmark.py          # Task 5A: Before/After Range Indexing EXPLAIN & PROFILE benchmark
│   ├── indexing_results.json              # Concrete DB hits, operators & warm median latencies
│   ├── pruning_results.json               # Concrete Full vs. Pruned token cost & latency metrics
│   └── performance_report.md              # Combined Task 5A + 5B before/after performance report
├── scripts/
│   ├── run_kg_setup.py                    # End-to-end LPG + RDFS + Chained Inference builder & validator
│   ├── build_graph_export.py              # Compiles standalone cypher/graph_export.cypher
│   └── generate_figures.py                # Generates 300-DPI figures for report & slides
├── report/
│   ├── figures/                           # 4 high-DPI benchmark & architecture figures
│   └── INF528_FinalProject_Report.pdf     # Final Project Report (4-page main body + Refs, AI-use, Appendices)
└── presentation/
    └── INF528_FinalProject_Presentation.pdf # Final Presentation Slides (15 slides, PDF format)
```

---

## How to Run

### Prerequisites
- **Python 3.10+** and a running **Neo4j 5+ / 2026** instance (Neo4j Desktop, Docker, or Neo4j AuraDB Free).
- A **Google Gemini API key** (`GEMINI_API_KEY`) for the Text2Cypher chatbot and evaluation scripts.

### 1. Environment Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` with your credentials:
- `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`
- `NEO4J_DATABASE`: use `kvkkfinal` on Neo4j Desktop/Enterprise (auto-created by `run_kg_setup.py`), or set `NEO4J_DATABASE=neo4j` on **Neo4j AuraDB Free / Community Edition** (single-database deployments).
- `GEMINI_API_KEY` and `GEMINI_MODEL` (evaluated with `gemini-4-hydrogen`; compatible with any Gemini model supported by `google-genai`, e.g., `gemini-2.5-flash`).

### 2. Populate Neo4j Knowledge Graph (Choose Option A or Option B)
- **Option A — One-Step Standalone Cypher Import (Fastest, Works Offline):**
  Execute `cypher/graph_export.cypher` directly in Neo4j Browser, AuraDB Query, or `cypher-shell` (all 298 statements verified with Cypher 25 `EXPLAIN`, 0 errors). This builds the 105-node LPG, 40-class RDFS ontology, `INSTANCE_OF` links, 8 chained inference rules (145 `inferred: true` edges), Wikidata enrichment, and 22 Range Indexes in one pass.
- **Option B — Full Python Pipeline (Live `rdflib-neo4j` + Live Wikidata SPARQL):**
```bash
# Tasks 1 & 2: Build 105-node LPG, load 40-class RDFS ontology via rdflib-neo4j, run 8 chained rules & validate
python scripts/run_kg_setup.py

# Task 6: Live Wikidata SPARQL enrichment (15 QIDs, >=2 properties/rels each, source: "wikidata")
python wikidata/enrich_wikidata.py

# Optional: Re-compile standalone cypher/graph_export.cypher
python scripts/build_graph_export.py
```

### 3. Run Performance Benchmarks & 15-Question Evaluation
```bash
# Task 5A: Range Indexing EXPLAIN/PROFILE before vs. after benchmark (creates 22 range indexes)
python performance/run_indexing_benchmark.py

# Tasks 4 & 5B: 15-Question Gold-Standard Evaluation (Full Schema vs. Pruned Schema)
python chatbot/run_evaluation.py

# Interactive CLI Chatbot (with Schema Pruning & 3-Way Provenance)
python chatbot/graphrag_chatbot.py
```

### 4. Google Colab
Open `chatbot/graphrag_chatbot.ipynb` in Google Colab, point `NEO4J_URI` to a Neo4j instance populated with `cypher/graph_export.cypher`, and provide `NEO4J_PASSWORD` and `GEMINI_API_KEY` via Colab Secrets or interactive prompts.

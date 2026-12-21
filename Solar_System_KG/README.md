# INF 528 Final Project — Scaling the Solar System Knowledge Graph & GraphRAG System

**Topic:** The Solar System (*Le Système Solaire*)  
**Author:** Seyit Bilal Çelik (17411007) — **1-Person Team (+ Wikidata Enrichment Bonus)**  
**Course:** INF 528 — Advanced Topics in Computer Engineering (Galatasaray University)

## Repository & Pull Request Links
- **Course Repository:** https://github.com/turhansultan/INF528
- **Forked Repository Link:** https://github.com/SB1lal/INF528
- **Pull Request Link:** `https://github.com/turhansultan/INF528/pull/<PR_NUMBER>` *(to be updated upon opening PR)*
- **HW4 Base Repository:** https://github.com/SB1lal/Solar-System-KG

---

## Architecture & Key Results

```text
Scaled LPG (36 nodes, 59 rels)
  -> 3-Level RDFS Ontology via rdflib-neo4j (85 triples, 11 classes, 9 properties, 0 violations)
  -> 3 Chained Cypher Inference Rules (34 inferred: true edges)
  -> Live Wikidata SPARQL Enrichment (32 verified QIDs, +17 nodes, +28 source:'wikidata' edges)
  -> 14 Neo4j Range Indexes (-47.7% PROFILE DB hits: 321 -> 168)
  -> Extended GraphRAG Chatbot (3-Way Provenance: explicit | inferred | wikidata)
  -> Quantitative Evaluation (10 Gold-Standard Questions: 9 / 10 = 90.0% accuracy)
```

| Dimension | 1-Person Requirement | Achieved in This Project |
|---|---|---|
| **Domain Nodes / Relationships** | ≥25 nodes / ≥40 rels | **36 LPG nodes / 59 explicit rels** → **73 total nodes / 199 total rels** |
| **Ontology & Inference** | ≥4–5 classes (≥2 levels), ≥1 rule | **11 RDFS classes (3 levels)**, **3 chained rules (34 `inferred: true` edges)**, **0 violations** across 121 domain edges |
| **Wikidata Enrichment** | Optional (Bonus) | **Completed:** 32 linked QIDs, live SPARQL SI properties, +14 `:Astronomer`, +3 `:SpaceAgency`, +28 `source: "wikidata"` rels |
| **Performance Optimization** | Range Indexing (`EXPLAIN`/`PROFILE`) | **14 RANGE indexes**, `NodeByLabelScan` → `NodeIndexSeek`/`NodeIndexSeekByRange`, **-47.7% PROFILE DB hits** |
| **Quantitative Evaluation** | ≥8 gold-standard questions | **10 gold-standard questions** (2 per each of 5 types, incl. 5-hop paths & Wikidata), **90.0% live accuracy** + E8 failure analysis |

---

## Project Structure

```text
Solar_System_KG/
├── .env.example                                  # Environment variable template (no secrets committed)
├── .gitignore                                    # Excludes .env, .venv, caches, local PDF build scripts
├── README.md                                     # Architecture, links, and reproduction instructions
├── requirements.txt                              # Python dependencies
├── data/
│   ├── source_text.md                            # Expanded verbatim English Wikipedia corpus (14 articles, 9,487 words, 36/36 entities)
│   └── entity_relationship_list.md               # Flat list of 36 hand-built LPG entities & 59 explicit relationships
├── cypher/
│   ├── 01_lpg_create.cypher                      # Stage 1: Scaled pure LPG CREATE statements
│   ├── 02_ontology_links_and_validation.cypher   # INSTANCE_OF linking + 3-level RDFS domain/range audit
│   ├── 03_inference_rules.cypher                 # 3 chained Cypher inference rules (inferred: true)
│   ├── 04_wikidata_enrichment.cypher             # Reproducible Cypher export of live Wikidata properties & edges
│   ├── 05_indexes.cypher                         # 14 Neo4j RANGE index definitions
│   └── solar_system_full_export.cypher           # Single-file reproducible export (LPG + Ontology + Inference + Wikidata + Indexes)
├── ontology/
│   ├── build_ontology.py                         # Generates 3-level RDFS Turtle ontology (.ttl) via rdflib
│   ├── solar_system.ttl                          # 85-triple RDFS ontology (11 classes, 9 properties)
│   └── load_ontology_neo4j.py                    # End-to-end Neo4j loader (rdflib-neo4j + inference + Wikidata + audit)
├── wikidata/
│   ├── enrich_from_wikidata.py                   # Live Wikidata SPARQL retrieval & Neo4j integration
│   ├── entity_linking_table.md                   # 32-node QID linking table & ambiguity resolution notes
│   └── wikidata_entities.json                    # Structured live SPARQL results
├── performance/
│   ├── benchmark_indexing.py                     # Automated EXPLAIN & PROFILE before/after indexing benchmark
│   └── indexing_performance_report.md            # Concrete DB-hit, operator & latency comparison report
├── chatbot/
│   ├── graphrag_chatbot.py                       # Extended GraphRAG (Text2Cypher) with 3-way provenance & CLI mode
│   └── Solar_System_GraphRAG_Chatbot.ipynb       # Executed Google Colab-compatible notebook (zero hardcoded API keys)
├── evaluation/
│   ├── test_set_gold.json                        # 10 gold-standard evaluation questions (all 5 types)
│   ├── run_evaluation.py                         # Live quantitative evaluation & accuracy scorer
│   └── evaluation_results.md                     # Gold vs. chatbot accuracy table & error analysis
├── outputs/                                      # Saved JSON outputs from live KG, indexing, and evaluation runs
├── report/
│   ├── fig1_kg_architecture.png                  # 3-layer scaled KG architecture diagram
│   ├── fig2_indexing_benchmark.png               # Before vs. after Range Indexing PROFILE DB hits chart
│   ├── fig3_graphrag_3provenance.png             # Extended GraphRAG 3-way provenance pipeline diagram
│   └── Solar_System_KG_Final_Report.pdf          # Final 4–5 page PDF report + References + AI-Use Note + Appendices 1–4
└── presentation/
    └── Solar_System_KG_Final_Presentation.pdf    # Final 17-slide 16:9 PDF presentation
```

---

## How to Run

### 1. Environment Setup
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Fill in NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, NEO4J_DATABASE, and GEMINI_API_KEY in .env
```

### 2. Build Ontology & Load the Full Knowledge Graph into Neo4j
```bash
python ontology/build_ontology.py
python wikidata/enrich_from_wikidata.py --fetch-only   # optional: refreshes live Wikidata SPARQL data
python ontology/load_ontology_neo4j.py                 # loads LPG + rdflib-neo4j RDFS + 3 chained rules + Wikidata + 0-violation audit
```
*(Alternatively, paste `cypher/solar_system_full_export.cypher` directly into Neo4j Browser.)*

### 3. Run the Range Indexing Performance Benchmark (`EXPLAIN` & `PROFILE`)
```bash
python performance/benchmark_indexing.py
```

### 4. Run the GraphRAG Chatbot & 10-Question Quantitative Evaluation
- **Interactive CLI chatbot:** `python chatbot/graphrag_chatbot.py`
- **10-question gold-standard evaluation:** `python evaluation/run_evaluation.py`
- **Google Colab / Jupyter Notebook:** Open `chatbot/Solar_System_GraphRAG_Chatbot.ipynb` and store credentials in **Colab Secrets** (or local `.env`).

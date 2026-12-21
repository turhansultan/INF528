# Game of Thrones – The War of the Five Kings: a full-scale GraphRAG system

**INF 528 – Advanced Topics in Computer Engineering, Final Project (Topic 6)**
Group: Sarper Özer (26411004) · Bahadır Atılgan (26411001) · Şamil Bilal Özaydın (26411013)

- **GitHub repository:** `https://github.com/sarperozer/INF528`
- **Pull request:** `https://github.com/turhansultan/INF528/pull/1`

## How to run

1. **Neo4j:** create a Neo4j Aura instance (free tier is enough) or use Neo4j 5 locally. APOC is needed only for the final export cell.
2. **Colab:** open `chatbot/FinalProject_GraphRAG.ipynb` in Google Colab. In 🔑 *Secrets*, add `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `GEMINI_API_KEY`. No key is stored in the repository.
3. In section 0, set `REPO_URL` repo (or leave it empty and upload the zipped project folder), and set `MODEL` to an available Gemini model.
4. Run the sections in order:
   - **1 – Build:** LPG → ontology (rdflib-neo4j) → INSTANCE_OF → domain/range check → rules → domain/range check again.
   - **2 – Wikidata:** linking table, SPARQL retrieval, integration, APOC export.
   - **3 – Chatbot**, **4 – Evaluation**, **5 – Performance**, **6 – Demo**.

Without Colab:
```bash
pip install neo4j rdflib rdflib-neo4j google-genai pandas requests tabulate
export NEO4J_URI=neo4j+s://xxxx.databases.neo4j.io NEO4J_USER=neo4j NEO4J_PASSWORD=...
python tools/build_kg.py --wipe                 # sections 1
python wikidata/wikidata_enrichment.py          # section 2
python tools/kgmodel.py                         # offline check, no database needed
```

## Deliverables in this package

| Deliverable (assignment III) | File(s) |
|---|---|
| Project report (PDF, 4–5 pages) | `report/INF528_FinalProject_Report.pdf` |
| Presentation (PDF) | `slides/INF528_FinalProject_Slides.pdf` |
| Neo4j Cypher export | `cypher/full_export_apoc.cypher` (complete final graph: LPG, ontology classes, INSTANCE_OF, subClassOf, inferred edges, Wikidata) and `cypher/full_export.cypher` (build script) |
| Ontology | `ontology/got_ontology.ttl` + `ontology/build_ontology.py` |
| Chatbot code | `chatbot/FinalProject_GraphRAG.ipynb` (final, v3) · `chatbot/FinalProject_GraphRAG_executed_v1.ipynb` (our run with outputs) |
| Wikidata integration | `wikidata/wikidata_enrichment.py` + `wikidata/output/wikidata_linking_table.csv` (node → QID) |
| Evaluation results | `evaluation/test_set.json` (15 questions, gold answers) · `evaluation/results_pruned_v1/v2/v3.csv` · `evaluation/evaluation_results.md` (accuracy table) |
| Performance report | `evaluation/performance_report.md` + `performance_*.csv` |

## Results at a glance

- Accuracy (manual review): v1 12/15 → v2 13/15 → **v3 15/15** (all five question types 3/3).
- Indexing: 788 → 403 db hits on 7 typical queries (**−49%**); entity lookup NodeByLabelScan 96 → NodeIndexSeek 3.
- Schema pruning: Text2Cypher prompt 2 536 → 1 070 tokens (**−58%**), latency 1.46 → 0.70 s, same accuracy.
- Wikidata: 72 / 92 nodes linked, 48 actors; 24 of the 25 siblings inferred by rule R4 confirmed by Wikidata.

Scaled up from Assignment #4. Architecture:
**LPG → Ontology / Inference → GraphRAG chatbot → Evaluation → Performance optimization**, plus Wikidata enrichment.

| | Assignment #4 | Final project | Required (3 people) |
|---|---|---|---|
| Nodes (hand-built) | 46 | **92** | 60 |
| Relationships (hand-built) | 104 | **273** (21 types) | 100 |
| Ontology classes / levels | 6 / 2 | **11 / 3** (Siege ⊂ Battle ⊂ Event) | 4–5 / 2 |
| Inference rules | 5 | **9 + provenance marking**, 3 chains | 2–3 chained |
| Inferred relationships | 33 | **154** | 15 |
| Test questions | 15 | **15** with gold answers, 3 per type | 15 |
| Wikidata | – | entity linking, SPARQL, `:Actor` nodes, `source:'wikidata'` | required |
| Performance | – | range indexes (EXPLAIN/PROFILE) + schema pruning | both |

Canon: HBO TV series, seasons 1–6, from Robert's death (S1E7) to the fall of Riverrun (S6E8).

## Project structure

```
GOT_FiveKings_FinalProject/
├── README.md
├── cypher/
│   ├── 01_lpg_create.cypher          hand-written CREATE statements (LPG)
│   ├── 02_instance_of.cypher         node -> most specific ontology class
│   ├── 03_domain_range_check.cypher  rdfs:domain / rdfs:range check (expect 0 rows)
│   ├── 04_inference_rules.cypher     rules R0–R9 (inferred: true, source: 'inference')
│   ├── 05_indexes.cypher             range indexes (Task 5)
│   ├── full_export.cypher            01 + 02 + 04 + 05 in one file
│   └── full_export_apoc.cypher       complete final graph, exported by the notebook (APOC)
├── ontology/
│   ├── build_ontology.py             rdflib -> got_ontology.ttl
│   ├── got_ontology.ttl              RDFS ontology (Turtle)
│   └── load_ontology_rdflib_neo4j.py loads the .ttl into Neo4j with rdflib-neo4j
├── wikidata/
│   ├── wikidata_enrichment.py        entity linking, SPARQL retrieval, integration
│   └── output/                       wikidata_linking_table.csv/.md, wikidata_raw.json (generated)
├── chatbot/
│   └── FinalProject_GraphRAG.ipynb   Colab notebook: build, Wikidata, chatbot, evaluation, performance
├── evaluation/
│   ├── test_set.json                 15 questions + gold answers
│   └── results_*.csv, evaluation_results.md, performance_*.csv, performance_report.md (generated)
├── docs/
│   ├── entity_relationship_list.md   flat entity / relationship list (generated)
│   └── expected_inferences.md        every inferred edge, computed offline (generated)
└── tools/
    ├── build_kg.py                   runs the whole build in the right order
    ├── kgmodel.py                    offline checker: counts, rules, domain/range, gold answers
    ├── make_docs.py / make_notebook.py
```


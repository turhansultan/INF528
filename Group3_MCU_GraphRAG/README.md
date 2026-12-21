# MCU GraphRAG Final Project

INF 528, Group 3. Moodle submission files.

## Links

- Project repository: https://github.com/myavkat/mcu-graphrag
- Course repository fork: https://github.com/asudepeker/INF528
- Pull Request: pending. Add the PR URL before uploading the ZIP.

Original project source: myavkat/mcu-graphrag, commit ae443263084e1fd5bd9e0ff73a844753cbb0b131. The original repository retains the group's development history. This folder contains the final submission copy with the updated presentation.

## Deliverables

| Requirement | File |
| --- | --- |
| Complete Cypher graph export, including ontology and inference | `01_Cypher_Export/all_in_one_export.cypher` |
| Turtle ontology | `02_Ontology/mcu_ontology.ttl` |
| Chatbot notebook and saved outputs | `03_Chatbot/MCU_GraphRAG_final.ipynb` |
| Node-to-QID linking table | `04_Wikidata_Integration/wikidata_links.csv` |
| Wikidata retrieval code | `04_Wikidata_Integration/fetch_wikidata.py` |
| Wikidata integration statements | `04_Wikidata_Integration/05_wikidata_enrichment.cypher` |
| Cache required for offline Wikidata reproduction | `04_Wikidata_Integration/wikidata_cache.json` |
| Entity-linking ambiguity explanations | `04_Wikidata_Integration/ambiguity_report.md` |
| 15 questions with gold answers | `05_Evaluation_Results/gold.json` |
| Latest chatbot answers, Cypher and graph results | `05_Evaluation_Results/chatbot_results.json` |
| Accuracy table and individual correctness judgments | `05_Evaluation_Results/evaluation_results.csv` |
| Combined indexing and schema-pruning performance report | `06_Performance_Report/performance_report.md` |
| Project report | `07_Project_Report/report.pdf` |
| Presentation | `08_Presentation/presentation.pdf` |

## Run the chatbot

1. Open `03_Chatbot/MCU_GraphRAG_final.ipynb` in Google Colab. A GPU is not required.
2. Add `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` and `OPENROUTER_API_KEY` to Colab Secrets and allow notebook access.
3. Run the installation and definition cells, then individual question cells. The notebook is self-contained and needs no separate Python mirror or shared configuration file.
4. The saved model setting is `nvidia/nemotron-3.5-super-vl:free`. A new question normally sends two model requests. Saved outputs can be inspected without requests.
5. The final evaluation section uses manual judgments against graph-backed gold answers. Saved reviewed results are 15/15 after prompt refinements. Alternative valid graph paths are accepted.

## Graph and Wikidata

Load `01_Cypher_Export/all_in_one_export.cypher` into a fresh Neo4j database in statement order. It includes class definitions, SUBCLASS_OF and INSTANCE_OF links, inference structures, enrichment and indexes. Do not load the separate enrichment file again after the complete export.

The Wikidata script uses the Python standard library. From this folder, run `python 04_Wikidata_Integration/fetch_wikidata.py --offline` to regenerate outputs from the included cache. Running without `--offline` contacts Wikidata. No credentials are included.

## Evaluation and performance

The evaluation folder contains exactly three files: the 15-question gold set, latest chatbot results and accuracy CSV. The CSV also retains timing, usage and review notes from the saved evaluation.

The single performance report contains the before/after indexing and schema-pruning measurements, methods, tables and response-time results, including the slower Comparison case.

## Final submission

Include the project repository and Pull Request links above in the README, then compress this folder into one ZIP. One group member uploads the ZIP to Moodle on behalf of the group.
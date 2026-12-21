# MCU Knowledge Graph and GraphRAG

INF 528 Final Project · Group 3

This project models characters, films, series and their connections across MCU Phases 1–6 using Neo4j. It combines an ontology, rule-based inference and Wikidata enrichment with a GraphRAG chatbot that generates Cypher queries and answers questions using graph results.

The chatbot distinguishes three provenance types: explicit graph data, inferred relationships and information retrieved from Wikidata.

## Repository links

- Project repository: https://github.com/myavkat/mcu-graphrag
- Course repository fork: https://github.com/asudepeker/INF528
- Pull request: **[PR URL]**

The project repository contains the development history. This folder contains the submission deliverables.

## Project structure

| Folder | Contents |
| --- | --- |
| `01_Cypher_Export/` | `all_in_one_export.cypher`: complete graph construction, ontology definitions, class hierarchy, instance links, Wikidata enrichment, inference rules and indexes. |
| `02_Ontology/` | `mcu_ontology.ttl`: ontology in Turtle format. |
| `03_Chatbot/` | `MCU_GraphRAG_final.ipynb`: Colab implementation, saved outputs and evaluation section. |
| `04_Wikidata_Integration/` | `wikidata_links.csv`: entity-to-QID table. `fetch_wikidata.py`: retrieval code. `05_wikidata_enrichment.cypher`: integration statements. `wikidata_cache.json`: cached data. `ambiguity_report.md`: entity-linking decisions. |
| `05_Evaluation_Results/` | `gold.json`: 15 questions and gold answers. `chatbot_results.json`: saved chatbot answers, generated Cypher and graph results. `evaluation_results.csv`: correctness judgments and evaluation measurements. |
| `06_Performance_Report/` | `performance_report.md`: before-and-after indexing and schema-pruning measurements. |
| `07_Project_Report/` | `report.pdf`: project report. |
| `08_Presentation/` | `presentation.pdf`: presentation slides. |

## Set up the graph

Use a fresh Neo4j database and execute `01_Cypher_Export/all_in_one_export.cypher` in statement order.

The export includes the graph, ontology classes and properties, `subClassOf` and `INSTANCE_OF` relationships, Wikidata enrichment, inference rules and indexes. The class hierarchy uses the relationship name `subClassOf` in the exported Neo4j representation.

The complete export already includes the Wikidata integration statements. The separate enrichment file does not need to be executed again.

## Run the chatbot in Google Colab

1. Open `03_Chatbot/MCU_GraphRAG_final.ipynb` in Google Colab.
2. Add the following values to Colab Secrets and grant the notebook access:
   - `NEO4J_URI`
   - `NEO4J_USERNAME`
   - `NEO4J_PASSWORD`
   - `NEO4J_DATABASE`
   - `OPENROUTER_API_KEY`
3. Run the installation, configuration and function-definition cells in order.
4. Run individual question cells to generate Cypher queries, retrieve graph evidence and produce answers.
5. Use the final evaluation section to review correctness against the gold answers.

The configured model is `nvidia/nemotron-3.5-super-vl:free` through OpenRouter. Generating new answers requires a valid API key and access to the configured model. No credentials are included in the submission.

Saved notebook outputs and evaluation files can be inspected without sending API requests. To resume from the supplied results, upload `05_Evaluation_Results/chatbot_results.json` to the Colab working directory before running the configuration cell.

## Wikidata integration

The entity-linking table records node names, Wikidata QIDs and linking decisions. The ambiguity report explains how similarly named entities were distinguished.

To regenerate the integration files from the supplied cache, run this command from the project folder:

```bash
python 04_Wikidata_Integration/fetch_wikidata.py --offline
```

The script uses the Python standard library. Running it without `--offline` retrieves data from Wikidata.

## Evaluation

The test set contains 15 questions: three each for entity information, relationships, path-finding, listing and comparison.

Answers were reviewed manually against graph-backed gold answers. Valid alternative paths are accepted for path-finding questions. The final reviewed results are **15/15 correct after prompt refinements**.

## Performance

The performance report presents indexing effects on database hits and query plans, together with schema-pruning effects on token counts and Text2Cypher response times. It includes the measurement methods and results for all five question types, including the comparison case where pruning increased response time.

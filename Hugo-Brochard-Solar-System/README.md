# Solar System GraphRAG

Hugo Brochard · INF 528 · Galatasaray University

Ask a question in English. Local Qwen3 proposes a Cypher path, Python checks its structure and binds parameters, and Neo4j returns the evidence for an answer. The program reports whether that evidence is explicit, inferred or imported from Wikidata.

## Rebuild on an empty database

Use Neo4j with Cypher 25, Python 3.9+ and Ollama. The graph reconstruction was tested locally with Neo4j Community 2025.09.0. The macOS launcher creates a virtual environment outside the repository. Use the project root for the commands below.

1. Run [the complete export](cypher/full_export.cypher) one statement at a time in Aura Query, or use the following command with your own URI and username. Cypher Shell prompts for the password.

       cypher-shell -a "$NEO4J_URI" -u "$NEO4J_USERNAME" -f cypher/full_export.cypher

2. Check for PASS in the inference validation and 82 core nodes, 32 external nodes, 353 internal edges and 35 external links in the last result. The export includes the two indexes and the archived Wikidata facts. For the indexing experiment, use the staged build in the [performance report](performance/README.md) instead.
3. Start Ollama. Use the same database for the chatbot. Set NEO4J_USERNAME if your account differs from the default neo4j. Supply the URI and password at the prompts. Use read-only credentials for queries.

       bash chatbot/run.sh --check
       bash chatbot/run.sh --ask "What is Saturn?"
       bash chatbot/run.sh --demo
       bash chatbot/run.sh --ask "Who discovered Pluto?"

The last two checks should identify Jupiter as Europa's host and report Clyde Tombaugh with Wikidata attribution. See the [chatbot guide](chatbot/README.md) for the CLI and tests.

## Project files

| Location | Contents |
| --- | --- |
| [Corpus](data/solar_system_corpus.md) | Domain scope, factual tables and NASA/JPL references |
| [Cypher](cypher/) | LPG, native ontology, three inference rules, validation, indexes and single-file export |
| [Evaluation](evaluation/README.md) | Reference answers, recorded responses, grading and [per-question scores](evaluation/accuracy.csv) |
| [Performance](performance/README.md) | Query plans, timing results and schema comparison |
| [Wikidata](wikidata/README.md) | Entity links, SPARQL, import code and frozen data |
| [Evidence](evidence/) | Five exploratory conversations, excluded from the main score |

## Evaluation

The 15-question run preceded enrichment. It took 3.324 seconds per question on average, including retrieval and generation. Each answer receives one point if correct and fully supported by the returned evidence. The factual column separately counts correct answers even if some supporting evidence was missing.

| Question type | Factual | Fully supported |
| --- | ---: | ---: |
| Entity information | 2/3 | 2/3 |
| Relationship | 3/3 | 2/3 |
| Path-finding | 3/3 | 3/3 |
| Listing | 1/3 | 1/3 |
| Comparison | 3/3 | 3/3 |
| Total | 12/15 (80%) | 11/15 (73.33%) |

E2, L2 and L3 returned no rows. REL3 retrieved Uranus as Titania's host through R1 but lacked evidence of its Planet class. The [grading log](evaluation/grades.jsonl) gives the causes and alternative queries. The [separate Pluto log](evaluation/wikidata_test.jsonl) preserves both an unsuccessful orbital query and the subsequent successful P61 lookup. Neither is part of the 15 scored questions.

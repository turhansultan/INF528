# The Hogwarts Knowledge Graph

INF 528 final project  
Authors and project reviewers  
Kylian Gousselot, Eşref Eren Bulut and Nahit Eren Bulut.

Our Python app turns a question into Cypher, checks it, runs a read query in Neo4j and asks GPT to explain the rows. The interface shows which links come from the reading, family rules and Wikidata. The sample cards work without an API key.

## Submission
- [Project report](docs/Report.pdf) with five main pages, references and a QID appendix.
- [Slides in English](docs/Slides.pdf)
- [Course repository](https://github.com/turhansultan/INF528)
- [Group repository](https://github.com/nebulut/INF528)
- [Pull request #2](https://github.com/turhansultan/INF528/pull/2)

## Running the project

Use macOS or Linux with Bash, Python 3.12 and JDK 17 or 21. The launcher also recognizes Python 3.12 installed through uv. Set JAVA_HOME if needed. Open a terminal in HarryPotter_Universe. The first launch installs requirements in .venv and downloads Neo4j Community 5.26.0 into .cache. It checks the download, starts a temporary database on localhost and loads the export.

1. Run `bash run.command check` for 15 reference queries without GPT.
2. Run `bash run.command ui`. Open the local address printed in the terminal. Select English and click the actor example. Daniel Radcliffe and the Wikidata link should appear. Use Ctrl+C in the terminal to stop.
3. For a new question, enter a valid OpenAI API key in the local interface and select **Ask**. Live requests send the question, schema and retrieved information to OpenAI and incur charges. The default uses GPT-6 Luna with Flex. The project contains no API key.

## Reproduction

- `bash run.command test` verifies the stored trial, reloads the graph and runs regression tests with simulated API responses. It makes no model calls.
- `.venv/bin/python -m src.check_results` recomputes the saved scores and usage offline after installation.
- `bash run.command build` rebuilds the graph from the authored Cypher and saved Wikidata responses. It rewrites the export and audit files. Use a separate copy to preserve the submitted snapshot.
- `bash run.command multilingual` requests **90 new paid responses** and saves them under runs/. It requires API access and may take several minutes. Each new run has its own timing and scores.
- To repeat indexing, load cypher/export.cypher and cypher/indexes.cypher on an isolated copy of Neo4j. Set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD in your environment. Run `.venv/bin/python -m src.performance`. This experiment changes indexes and adds temporary nodes. Do not run it on a shared database.

If you edit the source tables or the ontology, regenerate them in a separate working copy with `.venv/bin/python -m src.make_cypher` and `.venv/bin/python -m src.ontology` before rebuilding.

## Files and results

| Folder | Contents |
|---|---|
| data, docs | Expanded reading, source tables, ontology.ttl and testset.json with 15 gold answers and queries |
| cypher | [Complete CREATE export](cypher/export.cypher), ontology, rules, validation and indexes |
| src, ui, tests | Chatbot, local server, translations, Wikidata integration and regression tests |
| wikidata | [Main QIDs](wikidata/links.tsv), [actors](wikidata/actors.tsv), manual choices, saved SPARQL and search responses |
| results | [Evaluation](results/evaluation.md), [90 answers](results/answers.csv), [performance](results/performance.md), build audits and plans |

The graph contains 193 nodes and 563 relationships. The automatic screen accepted 88 of 90 Flex answers. The three languages share the same 15 tasks. The reference checks and the model scores measure different things.

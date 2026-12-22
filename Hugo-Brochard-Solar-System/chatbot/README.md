# Solar System GraphRAG · INF 528

This CLI turns English questions into read-only Cypher, retrieves facts from Neo4j and uses a second local model call to write an answer. It uses the SolarFinal graph after running the inference rules. The same database can also contain Assignment 4.

## First run on macOS

1. Start your Neo4j instance and follow the [graph setup](../README.md#rebuild-on-an-empty-database). Open the `chatbot` folder.
2. Install [Python 3](https://www.python.org/downloads/macos/) if necessary (3.9 or newer, 3.12 recommended). Install and open [Ollama](https://ollama.com/download/mac).
3. In Terminal, type `bash` followed by a space. Drag `run.sh` from Finder into Terminal. Add a space followed by `--demo` and press Return. From inside this directory, the equivalent command is below.

```bash
bash run.sh --demo
```

The launcher checks for the local model, downloads `qwen3:4b` if absent (about 2.5 GB), and creates a Python environment in `~/.venvs/inf528-solar`. It installs the Neo4j driver there. The first run requires internet access for downloads. Later runs still require a connection to the Aura database.

Paste the full `neo4j+s://…` URI from the original Aura credentials file. Enter the database password when prompted. Terminal deliberately hides the password. The program defaults to user `neo4j` and the account's home database. If your database user differs, set `NEO4J_USERNAME` before starting the launcher. Use a read-only database account when one is available.

The launcher can also read `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_DATABASE` and `NEO4J_PASSWORD` from the environment. Keep credentials outside this directory. No paid LLM API, external inference server, or Colab runtime is required.

## Checkpoints

- The graph check expects 82 nodes, 353 edges, 50 moons and 141 inferred edges within SolarFinal. It stops on a different snapshot. External nodes and their links are outside these counts.
- The demonstration asks “Does Europa orbit the Sun indirectly?” The evidence should show an R1 edge via Jupiter. The program checks the path, the rule, the host, the source and key terms in the generated answer. The final line should read `Europa demo | PASS`. This is a smoke test. The later evaluation requires separate questions and human-reviewed gold answers.
- If the model rejects a question, inspect the evidence or rephrase it. A rejected query or an empty result does not establish a negative astronomical fact.

## Other commands

Run these in the chatbot directory. Enter `/quit` to exit interactive mode.

```bash
bash run.sh --check
bash run.sh
bash run.sh --ask "What is the outward path from Earth to Neptune using NEXT_PLANET?"
bash run.sh --ask "Which moons of Pluto are represented in the graph?" --save trial.jsonl
```

The optional log records the question, generated and executed query, parameters, results, answer, provenance, model, inference times and token counts when provided. Check the contents before sharing any log. No trace file is created by default.

For a manual Python setup, install the dependencies in a virtual environment and run `python3 solar_chat.py --demo` while the model is available through the local Ollama server. The offline parser tests run with `python3 -m unittest test_patterns` in that environment.

## Design and limits

1. Qwen3 proposes a Cypher path using the schema. Questions comparing two named planets by size use a more focused prompt. The model has one retry on invalid syntax.
2. Python parses an allowlisted subset of Cypher and builds a parameterised query from recognised components. It scopes the main graph to SolarFinal, does not run arbitrary model output and allows at most five hops. At most 60 paths are accepted. An extra row detects overflow.
3. The driver queries Neo4j in read mode. Python turns the returned paths and their properties into short facts. Empty retrieval or an incomplete pair of planets causes an abstention.
4. The model receives the question and those facts. The program derives the source line directly from the retrieved properties and shows the measured values alongside size comparisons.

This version supports single entities, directed relationships, short paths, listings and simple comparisons. External questions use a separate grammar for WD_DISCOVERED_BY and WD_NAMED_AFTER. Both require Wikidata provenance. The answer must match an evidence-backed sentence or the program renders a template from the retrieved names. Complex joins, general aggregation and unrestricted Cypher are outside this version. The example questions in the generation prompt are syntax examples and should be kept separate from a held-out evaluation set. A plausible answer can still be wrong if the model selects an unsuitable path. Check the displayed evidence.

## Reference material

- [Ollama Qwen3 4B](https://ollama.com/library/qwen3:4b)
- [Ollama chat endpoint](https://docs.ollama.com/api/chat) and [structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- [Neo4j Python driver](https://neo4j.com/docs/python-manual/current/connect/)

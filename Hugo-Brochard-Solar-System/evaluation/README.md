# INF 528 · Solar System GraphRAG evaluation

This folder tests the existing local chatbot on 15 new questions. Each category has three questions. The five preliminary trials and the Europa demo stay outside this score.

Run the commands below from inside `chatbot`, after completing the first chatbot setup. The scripts reuse the existing Python environment and Neo4j driver.

The saved run is complete. Use --grade to display the recorded scores. For a new run, work in a separate copy without results.jsonl, grades.jsonl or accuracy.csv. The archived grades include AI-assisted review. See `grades.jsonl` for the evidence and reasons behind each score.

## 1. Prepare the reference answers

```bash
bash ../evaluation/run.sh --preview
```

Review the proposed facts in `gold_answers.json` against the graph. Write and finalize your own reference answers in the `gold_answer` fields before running the model. Keep the JSON keys, double quotes and commas intact. Preview again to validate any edits. Decide on scoring criteria in advance. Keep the question set, references and model fixed once the run begins.

## 2. Collect evidence

Open Ollama and start the same Aura instance used in the demo. Use the same database username and URI. If necessary, set the environment variable `NEO4J_USERNAME` to your own username before running this command.

```bash
bash ../evaluation/run.sh
```

Enter your database password at the hidden prompt. Keep credentials outside the repository. The run checks the pre-enrichment SolarFinal graph for 82 nodes, 353 relationships, 50 moons and 141 inferred links. It calls the original chatbot with just the question. Reference answers and expected sources are added to the local record after each attempt.

The file `evaluation/results.jsonl` stores the question, reference, model, generated Cypher, parameters, graph evidence, source, answer and timing where available. The chatbot's built-in second attempt for invalid Cypher remains part of the same question. Rejected and empty results remain in the file. An answered status means that data was returned. A human still checks correctness.

Run the same command to resume after an interruption. Only one process should write to the file at a time. Keep the complete first run for evaluation. For a separate experiment, use a fresh copy of this folder without any log files.

## 3. Review and score offline

```bash
bash ../evaluation/run.sh --grade
```

Read each response alongside its evidence. Use 1 for a correct, supported answer and 0 otherwise. Give a short cause for each failure, such as a wrong label, a reversed relationship, a missing filter, incomplete data or an unsupported statement. All 15 questions have answers in this graph, so a rejected query or empty retrieval receives 0. Review the remaining rows manually.

| Category | Review criterion |
| --- | --- |
| Entity information | Check each requested property and unit. Accept equivalent formatting. |
| Relationship | Verify the direction and host or region. REL1 uses R1. REL3 requires evidence for the host's Planet class, available through R3. |
| Path-finding | Require the entire sequence in order, including endpoints. P1 has five hops. P2 and P3 have four. P3 combines three relationship types. |
| Listing | Compare the complete set of names within graph coverage, in any order. L3 uses the inferred R2 relationship for TerrestrialPlanet. |
| Comparison | Check the selected body, the direction of the comparison, both numbers and units. Read the complete displayed answer, including values appended by Python. |

Equivalent evidence is acceptable if it supports all requested facts. Record whether the actual evidence was explicit or inferred. Distinguish factual errors from awkward wording.

Marks and error explanations are saved to `evaluation/grades.jsonl`. Grading can resume after interruption. The final output reports correct answers divided by 15, plus counts out of three per category.

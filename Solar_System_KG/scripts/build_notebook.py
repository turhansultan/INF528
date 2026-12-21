"""
INF 528 - Final Project: Google Colab-Compatible GraphRAG Chatbot Notebook Builder
Generates `chatbot/Solar_System_GraphRAG_Chatbot.ipynb` with zero hardcoded secrets.
"""

from pathlib import Path
import nbformat as nbf

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "chatbot" / "Solar_System_GraphRAG_Chatbot.ipynb"


def build_notebook() -> None:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(
        nbf.v4.new_markdown_cell(
            """# INF 528 — Final Project: Full-Scale Solar System Knowledge Graph & GraphRAG Chatbot

**Topic:** The Solar System (*Le Système Solaire*)  
**Author:** Seyit Bilal Çelik (17411007) — 1-Person Team (+ Wikidata Enrichment Bonus)

This notebook runs the extended **GraphRAG (Text2Cypher)** pipeline over our three-layer, range-indexed Knowledge Graph:

```text
LPG (36 nodes, 59 rels) -> 3-Level RDFS + 3 Chained Inference Rules (34 inferred)
-> Live Wikidata SPARQL Enrichment (+17 nodes, +28 source:'wikidata' rels)
-> 14 Neo4j Range Indexes (-47.7% PROFILE DB hits)
-> GraphRAG Chatbot (3-Way Provenance: explicit | inferred: true | source: "wikidata")
```

### Credentials Setup (Zero Hardcoded API Keys)
- **Google Colab:** Save `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE`, and `GEMINI_API_KEY` in **Colab Secrets** (left sidebar key icon).
- **Local Jupyter / VS Code:** Place the same keys in a local `.env` file (excluded from Git via `.gitignore`).
"""
        )
    )

    cells.append(nbf.v4.new_markdown_cell("## 1. Install Dependencies (Google Colab)"))
    cells.append(
        nbf.v4.new_code_cell(
            "# Uncomment when running in a fresh Google Colab runtime:\n"
            "# !pip install -q neo4j rdflib rdflib-neo4j google-genai python-dotenv\n"
        )
    )

    cells.append(nbf.v4.new_markdown_cell("## 2. Load Configuration (Colab Secrets or `.env`)"))
    cells.append(
        nbf.v4.new_code_cell(
            """import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase


def get_secret(key: str, default: str = "") -> str:
    try:
        from google.colab import userdata  # type: ignore
        val = userdata.get(key)
        if val:
            return val
    except Exception:
        pass
    return os.getenv(key, default)


for env_candidate in [Path(".env"), Path("../.env")]:
    if env_candidate.exists():
        load_dotenv(env_candidate)
        break

NEO4J_URI = get_secret("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = get_secret("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = get_secret("NEO4J_PASSWORD", "")
NEO4J_DATABASE = get_secret("NEO4J_DATABASE", "solarsystem")
GEMINI_API_KEY = get_secret("GEMINI_API_KEY", "")
GEMINI_MODEL = get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite")

assert NEO4J_PASSWORD and NEO4J_PASSWORD != "CHANGE_ME", "Set NEO4J_PASSWORD in .env or Colab Secrets."
assert GEMINI_API_KEY and GEMINI_API_KEY != "CHANGE_ME", "Set GEMINI_API_KEY in .env or Colab Secrets."

print(f"Neo4j URI      : {NEO4J_URI} (database: {NEO4J_DATABASE})")
print(f"Gemini Model   : {GEMINI_MODEL}")
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell("## 3. Inspect Scaled Knowledge Graph (3 Layers + 14 Range Indexes)")
    )
    cells.append(
        nbf.v4.new_code_cell(
            """driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
driver.verify_connectivity()

with driver.session(database=NEO4J_DATABASE) as session:
    stats = session.run(\"\"\"
        RETURN
          COUNT { MATCH (n) } AS total_nodes,
          COUNT { MATCH (n) WHERE NOT n:Resource } AS domain_nodes,
          COUNT { MATCH (n:Resource:rdfs__Class) } AS rdfs_classes,
          COUNT { MATCH (n:Resource:rdf__Property) } AS rdfs_properties,
          COUNT { MATCH ()-[r]->() } AS total_relationships,
          COUNT { MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource AND coalesce(r.inferred, false) = false AND coalesce(r.source, '') <> 'wikidata' } AS explicit_rels,
          COUNT { MATCH ()-[r]->() WHERE r.inferred = true } AS inferred_rels,
          COUNT { MATCH ()-[r]->() WHERE r.source = 'wikidata' } AS wikidata_rels,
          COUNT { MATCH ()-[r:INSTANCE_OF]->() } AS instance_of_rels
    \"\"\").single().data()
    idx_count = session.run(
        "SHOW INDEXES YIELD type, owningConstraint WHERE type = 'RANGE' AND owningConstraint IS NULL RETURN count(*) AS c"
    ).single()["c"]

driver.close()
for k, v in stats.items():
    print(f"{k:22s}: {v}")
print(f"{'active_range_indexes':22s}: {idx_count}")
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "## 4. Initialize Extended 3-Way Provenance GraphRAG Chatbot & Run Representative Live Demos"
        )
    )
    cells.append(
        nbf.v4.new_code_cell(
            """# Ensure project root is importable when notebook is executed from chatbot/
project_root = Path.cwd().parent if Path.cwd().name == "chatbot" else Path.cwd()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from chatbot.graphrag_chatbot import SolarSystemGraphRAGChatbot

bot = SolarSystemGraphRAGChatbot(
    neo4j_uri=NEO4J_URI,
    neo4j_user=NEO4J_USER,
    neo4j_password=NEO4J_PASSWORD,
    neo4j_database=NEO4J_DATABASE,
    gemini_api_key=GEMINI_API_KEY,
    gemini_model=GEMINI_MODEL,
)

demo_questions = [
    ("Relationship (Chained Inferred)", "Which Solar System region did Apollo 11 explore according to the graph's chained inference rule?"),
    ("Listing (Wikidata Bonus)", "Which moons in the Knowledge Graph were discovered by Galileo Galilei according to Wikidata?"),
    ("Path-Finding (5-Hop Explicit)", "Find the shortest path using only explicit ORBITS and EXPLORED relationships from Apollo 11 to Charon."),
]

import time
for i, (qtype, q) in enumerate(demo_questions):
    turn = bot.ask(q, question_type=qtype)
    print("=" * 76)
    print(f"[{qtype}] Q: {turn.question}")
    print(f"Cypher:\\n{turn.generated_cypher}")
    print(f"Raw Neo4j Rows ({len(turn.raw_results)}): {json.dumps(turn.raw_results, ensure_ascii=False)}")
    print(f"Detected 3-Way Provenance: {turn.provenance}  |  Latency: {turn.latency_sec}s")
    print(f"Answer:\\n{turn.answer}")
    if i < len(demo_questions) - 1:
        time.sleep(5)

bot.close()
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell("## 5. Display Saved 10-Question Quantitative Evaluation & Indexing Summary")
    )
    cells.append(
        nbf.v4.new_code_cell(
            """eval_path = project_root / "outputs" / "evaluation_results.json"
bench_path = project_root / "outputs" / "indexing_benchmark.json"

if eval_path.exists():
    ev = json.loads(eval_path.read_text(encoding="utf-8"))
    print(f"Quantitative Evaluation Accuracy: {ev['correct_answers']} / {ev['total_questions']} ({ev['accuracy_pct']}%)")
    for r in ev["results"]:
        status = "PASS" if r["is_correct"] else "FAIL"
        print(f"  {r['id']} | {r['question_type']:18s} | {r['detected_provenance']:28s} | {status}")

if bench_path.exists():
    bn = json.loads(bench_path.read_text(encoding="utf-8"))
    print(f"\\nRange Indexing Benchmark: {bn['total_db_hits_before']} -> {bn['total_db_hits_after']} DB hits (-{bn['overall_db_hits_reduction_pct']}%)")
"""
        )
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    }
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(NB_PATH))
    print(f"Built Colab-compatible notebook: {NB_PATH}")


if __name__ == "__main__":
    build_notebook()

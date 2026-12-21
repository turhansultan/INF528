"""Generates chatbot/FinalProject_GraphRAG.ipynb (run: python tools/make_notebook.py)."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cells = []
md = lambda s: cells.append(("markdown", s.strip("\n")))
code = lambda s: cells.append(("code", s.strip("\n")))

md(r"""
# Final Project – Full-Scale GraphRAG: Game of Thrones, the War of the Five Kings
**INF 528 – Advanced Topics in Computer Engineering**

Architecture: **LPG → Ontology/Inference → GraphRAG Chatbot → Evaluation → Performance Optimization** (+ Wikidata enrichment)

Chatbot flow: **User question → LLM (Text2Cypher) → Neo4j → LLM (grounded answer with provenance)**

| Section | What it does | Run |
|---|---|---|
| 0 | Setup: packages, project files, secrets, Neo4j connection | always |
| 1 | Build the knowledge graph (LPG + ontology + INSTANCE_OF + rules R0–R9 + domain/range check) | once |
| 2 | Wikidata enrichment (entity linking, SPARQL retrieval, integration) | once, after 1 |
| 3 | GraphRAG chatbot (full and pruned schema, 3 provenance types) | always |
| 4 | Quantitative evaluation (15 questions, gold answers, accuracy) | for the report |
| 5 | Performance: indexing (EXPLAIN/PROFILE) and schema pruning (tokens, latency) | for the report |
| 6 | Demo for the presentation + interactive mode | presentation |

**Before running:** in the Colab 🔑 *Secrets* panel add `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `GEMINI_API_KEY` and give this notebook access. Never paste keys into cells.

All outputs used in the report are written to `evaluation/` and `wikidata/output/`.
""")

md("## 0. Setup")
code(r"""
!pip -q install neo4j rdflib rdflib-neo4j google-genai pandas tabulate requests
""")
code(r"""
import os, sys, glob, zipfile
# Where is the project folder? Option A: clone your fork of the course repository.
REPO_URL = ''          # e.g. 'https://github.com/<your-user>/INF528.git'  (leave empty to use Option B)
PROJECT_NAME = 'GOT_FiveKings_FinalProject'

if REPO_URL and not os.path.exists('/content/repo'):
    import subprocess; subprocess.run(['git', 'clone', '-q', REPO_URL, '/content/repo'], check=True)
candidates = glob.glob(f'/content/**/{PROJECT_NAME}', recursive=True)
if not candidates:
    # Option B: upload the project zip (the folder zipped) when asked
    from google.colab import files
    up = files.upload()
    for f in up:
        zipfile.ZipFile(f).extractall('/content')
    candidates = glob.glob(f'/content/**/{PROJECT_NAME}', recursive=True)
PROJECT_DIR = candidates[0]
sys.path[:0] = [os.path.join(PROJECT_DIR, 'tools'), os.path.join(PROJECT_DIR, 'wikidata'),
                os.path.join(PROJECT_DIR, 'ontology')]
os.makedirs(os.path.join(PROJECT_DIR, 'evaluation'), exist_ok=True)
print('Project folder:', PROJECT_DIR)
""")
code(r"""
import re, json, time, statistics
import pandas as pd
from neo4j import GraphDatabase
from neo4j.graph import Node, Relationship, Path

try:
    from google.colab import userdata
    def secret(k, default=None):
        try: return userdata.get(k)
        except Exception: return os.environ.get(k, default)
except ImportError:
    def secret(k, default=None): return os.environ.get(k, default)

NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD = secret('NEO4J_URI'), secret('NEO4J_USER', 'neo4j'), secret('NEO4J_PASSWORD')
NEO4J_DB = secret('NEO4J_DATABASE', 'neo4j')

LLM_PROVIDER = 'gemini'            # 'gemini' or 'manual' (copy/paste into any chat UI)
MODEL = 'gemini-3.5-flash'         # put the Gemini model your account offers (same as in Assignment #4)

import logging; logging.getLogger('neo4j.notifications').setLevel(logging.ERROR)   # hide deprecation / 'label does not exist' warnings
driver = GraphDatabase.driver(NEO4J_URI.strip(), auth=(NEO4J_USER, NEO4J_PASSWORD))
driver.verify_connectivity()
print('Connected to Neo4j ✔')
""")

md(r"""
## 1. Build the knowledge graph (run once)
Runs, in order: `01_lpg_create.cypher` → ontology (`build_ontology.py` → `got_ontology.ttl` → **rdflib-neo4j**) → `02_instance_of.cypher` → domain/range check → `04_inference_rules.cypher` (R0–R9) → domain/range check again.
Expected: **92 nodes, 273 hand-written relationships**, **154 inferred relationships** (R6 16, R1 29, R2 19, R3 6, R4 25, R5 4, R7 15, R8 31, R9 9) and **0 domain/range violations**. `WIPE = True` deletes everything first.
""")
code(r"""
import build_kg
WIPE = True
build_kg.build_all(driver, NEO4J_URI.strip(), NEO4J_USER, NEO4J_PASSWORD, NEO4J_DB, wipe=WIPE)
""")
code(r"""
# Inferred relationships per rule (table for the report)
with driver.session(database=NEO4J_DB) as s:
    df_rules = pd.DataFrame(s.run('''MATCH ()-[r]->() WHERE r.inferred = true
                                     RETURN r.rule AS rule, type(r) AS relType, count(*) AS created
                                     ORDER BY rule''').data())
df_rules.loc[len(df_rules)] = ['TOTAL', '', df_rules.created.sum()]
df_rules
""")
code(r"""
# Chained rules, shown on one example each
def q(cypher, **p):
    with driver.session(database=NEO4J_DB) as s:
        return pd.DataFrame(s.run(cypher, **p).data())
display(q('''MATCH (u)-[r:UNCLE_OR_AUNT_OF]->(c:Character {name:'Joffrey Baratheon'})
             MATCH (u)-[s:SIBLING_OF]-(p:Character)-[:PARENT_OF]->(c)
             RETURN u.name AS uncle_or_aunt, p.name AS via_parent, s.rule AS sibling_edge_from, r.rule AS rule'''))
display(q('''MATCH (h1:House {name:'House Lannister'})-[r:FOUGHT_AGAINST]-(h2:House)
             RETURN h2.name AS house, r.evidence AS from_enemy_edges, r.rule AS rule'''))
display(q('''MATCH (n:Character)-[r:INSTANCE_OF]->(c:Class) WHERE n.name = 'Walder Frey'
             RETURN n.name, c.name AS class, r.inferred AS inferred, r.rule AS rule'''))
""")

md(r"""
## 2. Wikidata enrichment (run once, after section 1)
a. **Entity linking** – Wikidata Search API with every node name (and alias); disambiguation keeps only candidates from the Game of Thrones / *A Song of Ice and Fire* universe and rejects episodes, books, seasons, songs. b. **Retrieval** – SPARQL: description, instance-of, gender, family, first appearance, cause of death, located in; performer (actor) with birth date and citizenship; kinship (father, mother, sibling, spouse) between linked nodes. c. **Integration** – `wikidata_id` + `wd_*` properties on the nodes, new `:Actor` nodes, `PLAYED_BY` and missing kinship relationships with `source:'wikidata'`. Existing kinship edges that Wikidata confirms get `wikidata_confirmed: true`.
""")
code(r"""
import wikidata_enrichment as wd
# Optional: wd.MANUAL_QIDS['Some node'] = 'Q...'   # override a wrong automatic choice
WD_OUT = os.path.join(PROJECT_DIR, 'wikidata', 'output')
link_rows, wd_stats = wd.enrich(driver, WD_OUT, database=NEO4J_DB)
df_link = pd.DataFrame(link_rows)
print(f"Linked {df_link.qid.notna().sum()} of {len(df_link)} nodes")
df_link[['node', 'type', 'qid', 'wikidata_label', 'candidates', 'decision']]
""")
code(r"""
# Ambiguous cases for the report: nodes with several candidates and what was rejected
df_link[df_link.candidates > 1][['node', 'qid', 'wikidata_description', 'other_candidates']].head(25)
""")
code(r"""
# Domain/range check again (PLAYED_BY -> Actor, kinship from Wikidata) + counts
build_kg.run_file(driver, os.path.join(PROJECT_DIR, 'cypher', '03_domain_range_check.cypher'), NEO4J_DB)
print(build_kg.counts(driver, NEO4J_DB))
display(q('''MATCH (c:Character)-[r]->(x) WHERE r.source = 'wikidata'
             RETURN type(r) AS rel, count(*) AS n ORDER BY n DESC'''))
display(q('''MATCH (c:Character {name:'Tyrion Lannister'})-[:PLAYED_BY]->(a:Actor)
             RETURN c.wikidata_id, c.wd_description, c.wd_gender, a.name AS actor, a.birth_date, a.country_of_citizenship'''))
""")

code(r"""
# Export the complete graph (LPG + ontology + INSTANCE_OF + inferred + Wikidata) as Cypher with APOC
with driver.session(database=NEO4J_DB) as s:
    rec = s.run("CALL apoc.export.cypher.all(null, {stream:true, format:'cypher-shell', useOptimizations:{type:'UNWIND_BATCH', unwindBatchSize:50}}) "
                "YIELD cypherStatements RETURN cypherStatements").single()
path = os.path.join(PROJECT_DIR, 'cypher', 'full_export_apoc.cypher')
open(path, 'w', encoding='utf-8').write(rec['cypherStatements'])
print('saved', path, len(rec['cypherStatements']) // 1024, 'KB')
""")
md("## 3. GraphRAG chatbot\n### 3.1 LLM wrapper (records prompt tokens and latency of every call)")
code(r"""
from google import genai
from google.genai import types
_client = None
LAST_USAGE = {}
MIN_SECONDS_BETWEEN_CALLS = 6.5        # stay under the free-tier requests-per-minute limit (lower it on a paid key)
_last_call = [0.0]

def call_llm(prompt: str, system: str = '') -> str:
    global _client
    if LLM_PROVIDER == 'manual':
        print('=' * 30, 'PROMPT – copy into your LLM chat', '=' * 30)
        print((system + '\n\n' if system else '') + prompt)
        print('Paste the reply, then type END on its own line:')
        lines = []
        while (line := input()) != 'END': lines.append(line)
        LAST_USAGE.clear(); LAST_USAGE.update(prompt_tokens=len(system + prompt) // 4, output_tokens=None, seconds=None)
        return '\n'.join(lines)
    if _client is None:
        _client = genai.Client(api_key=secret('GEMINI_API_KEY'))
    for attempt in range(6):
        wait = MIN_SECONDS_BETWEEN_CALLS - (time.time() - _last_call[0])
        if wait > 0: time.sleep(wait)
        t0 = time.perf_counter()
        try:
            resp = _client.models.generate_content(
                model=MODEL, contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system or None, temperature=0))
            _last_call[0] = time.time()
            um = resp.usage_metadata
            LAST_USAGE.clear()
            LAST_USAGE.update(prompt_tokens=um.prompt_token_count, output_tokens=um.candidates_token_count,
                              seconds=round(time.perf_counter() - t0, 3))
            return resp.text or ''
        except Exception as e:
            _last_call[0] = time.time()
            if any(x in str(e) for x in ('429', 'RESOURCE_EXHAUSTED', '503', 'UNAVAILABLE')):
                print(f'  rate limited / busy – retry in {20 * (attempt + 1)} s'); time.sleep(20 * (attempt + 1)); continue
            raise
    raise RuntimeError('LLM unavailable after retries')

def count_tokens(text: str) -> int:
    if LLM_PROVIDER != 'gemini':
        return len(text) // 4
    global _client
    if _client is None:
        _client = genai.Client(api_key=secret('GEMINI_API_KEY'))
    return _client.models.count_tokens(model=MODEL, contents=text).total_tokens
""")

md(r"""
### 3.2 Graph schema: full vs pruned
The **full schema** is read live from Neo4j (every label with all its properties, every relationship pattern, all semantic notes). The **pruned schema** keeps only what a question needs:
1. *entity detection* – node names (full names, aliases, or a word that belongs to exactly one name, e.g. "Robb", "Blackwater") found in the question → their labels;
2. *keyword → relationship types* (e.g. "betray" → BETRAYED, SERVES; "uncle" → UNCLE_OR_AUNT_OF);
3. only those relationship patterns, their end labels, their semantic notes, and the Wikidata `wd_*` properties only when the question is about Wikidata/actors;
4. path / "relationship between" questions get only the labels + a one-line list of relationship type names (the query does not need the patterns);
5. if nothing is detected → fall back to the full schema.
""")
code(r"""
BASE_LABELS = ['Character', 'House', 'Location', 'Event', 'Actor']
def base_label(labels):
    return next((l for l in BASE_LABELS if l in labels), labels[0])

def read_schema():
    with driver.session(database=NEO4J_DB) as s:
        node_rows = s.run('MATCH (n) WHERE NOT n:Resource RETURN labels(n) AS labels, keys(n) AS ks').data()
        rel_rows = s.run('''MATCH (a)-[r]->(b) WHERE NOT a:Resource AND NOT b:Resource
                            RETURN labels(a) AS la, type(r) AS t, labels(b) AS lb, keys(r) AS ks''').data()
        names = s.run('''MATCH (n) WHERE NOT n:Resource AND n.name IS NOT NULL
                         RETURN n.name AS name, n.alias AS alias, labels(n) AS labels''').data()
    node_props, rel_schema = {}, {}
    for r in node_rows:
        for l in r['labels']:
            node_props.setdefault(l, set()).update(r['ks'])
    for r in rel_rows:
        key = (base_label(r['la']), r['t'], base_label(r['lb']))
        rel_schema.setdefault(key, set()).update(r['ks'])
    return node_props, rel_schema, names

NODE_PROPS, REL_SCHEMA, NAMES = read_schema()
SUBLABELS = {'King': 'Character', 'Castle': 'Location', 'Battle': 'Event', 'Siege': 'Event', 'Wedding': 'Event'}

# (relationship types the note is about, text); '*' = always included
NOTES = [
 ({'*'}, "A King node has labels :Character:King. Battles are :Event:Battle (a siege is :Event:Battle:Siege; the Red and Purple Weddings are :Event:Wedding). Castles are :Location:Castle."),
 ({'*'}, "The five kings (:King): Joffrey Baratheon, Robb Stark, Stannis Baratheon, Renly Baratheon, Balon Greyjoy."),
 ({'*'}, "Use exact full names: 'Tywin Lannister', 'House Stark', 'Battle of the Blackwater', 'Red Wedding', \"King's Landing\"."),
 ({'*'}, "Every relationship has `inferred` (true = created by an inference rule named in `rule`) and `source` ('manual' = hand-built, 'inference' = inference rule, 'wikidata' = imported from Wikidata)."),
 ({'*'}, "Symmetric relationships ENEMY_OF, SIBLING_OF, MARRIED_TO, ALLIED_WITH, FOUGHT_AGAINST: ALWAYS match them WITHOUT direction, e.g. (a)-[r:ENEMY_OF]-(b)."),
 ({'*'}, "Nodes labelled :Resource / :Class / :Property are the ontology: use them only for class questions via INSTANCE_OF, and exclude them from paths."),
 ({'FOUGHT_IN'}, "FOUGHT_IN has `side` = the camp: 'Stark', 'Lannister', 'Stannis', 'Greyjoy', 'Bolton', 'Tully'. Tyrell and Frey fighters fought on the 'Lannister' side."),
 ({'ENEMY_OF'}, "ENEMY_OF (inferred, R2): characters on opposite sides of the same battle; property `battles`."),
 ({'SIBLING_OF'}, "SIBLING_OF is stated explicitly or inferred by R4 (common parent, property `commonParents`)."),
 ({'BETRAYED'}, "BETRAYED (inferred, R5) is directed: (traitor)-[:BETRAYED]->(king); property `evidence` says how."),
 ({'ANCESTOR_OF'}, "ANCESTOR_OF (inferred, R7): (ancestor)-[:ANCESTOR_OF]->(descendant) over 2+ generations of PARENT_OF; `generations` = 2 means grandparent."),
 ({'UNCLE_OR_AUNT_OF'}, "UNCLE_OR_AUNT_OF (inferred, R8): (uncle_or_aunt)-[:UNCLE_OR_AUNT_OF]->(nephew_or_niece); `via` = the parent who is their sibling."),
 ({'FOUGHT_AGAINST'}, "FOUGHT_AGAINST (inferred, R9): between two :House nodes whose members were enemies in battle; properties `evidence`, `battles`."),
 ({'PARENT_OF'}, "PARENT_OF is (parent)-[:PARENT_OF]->(child). For Joffrey, Tommen and Myrcella: Robert is the legal father, Jaime the biological father (property `note`)."),
 ({'HEAD_OF', 'INSTANCE_OF'}, "Lords: (n)-[:INSTANCE_OF]->(:Class {name:'Lord'}) (inferred by R6 from HEAD_OF). Class names: Character, King, Lord, House, Location, Castle, Event, Battle, Siege, Wedding, Actor."),
 ({'SUCCEEDED'}, "SUCCEEDED is (successor)-[:SUCCEEDED]->(predecessor), property `title`."),
 ({'KILLED', 'VICTIM_OF', 'ORCHESTRATED'}, "KILLED is (killer)-[:KILLED]->(victim) with `method`; VICTIM_OF and ORCHESTRATED go from a :Character to an :Event."),
 ({'SERVES'}, "SERVES is (servant)-[:SERVES {role}]->(king)."),
 ({'PLAYED_BY'}, "Wikidata: (:Character)-[:PLAYED_BY {source:'wikidata'}]->(:Actor {name, birth_date, country_of_citizenship}). Node properties starting with wd_ (wd_description, wd_gender, wd_instance_of, wd_family, wd_first_appearance, wd_cause_of_death) and wikidata_id also come from Wikidata."),
 ({'*'}, "Years are numbers in AC (Event.year); later events only have `episode`, e.g. 'S6E2'."),
]

def render_schema(labels=None, rel_types=None, with_wd=True, compact_rels=False):
    labs = sorted(NODE_PROPS) if labels is None else sorted(labels)
    lines = ['Node labels and properties:']
    for l in labs:
        if l in ('Resource', 'Class', 'Property'):
            continue
        props = sorted(p for p in NODE_PROPS.get(l, ()) if with_wd or not (p.startswith('wd_') or p.startswith('wikidata')))
        lines.append(f'  (:{l}) {props}')
    if compact_rels:
        lines.append('Relationship types: ' + ', '.join(sorted({t for _, t, _ in REL_SCHEMA})))
    else:
        lines.append('Relationship patterns (start)-[TYPE {properties}]->(end):')
        for (a, t, b), ks in sorted(REL_SCHEMA.items(), key=lambda x: x[0][1]):
            if rel_types is None or t in rel_types:
                lines.append(f'  (:{a})-[:{t} {sorted(ks)}]->(:{b})')
    sel = None if rel_types is None else set(rel_types)
    notes = [txt for tags, txt in NOTES if '*' in tags or sel is None or tags & sel]
    if not with_wd:
        notes = [n for n in notes if 'Wikidata:' not in n]
    lines.append('Semantic notes:')
    lines += ['- ' + n for n in notes]
    return '\n'.join(lines)

FULL_SCHEMA = render_schema()

REL_KEYWORDS = [
 (r'betray|traitor|treach', {'BETRAYED', 'SERVES'}),
 (r'enem|foe|fought against|fight against|clash', {'ENEMY_OF', 'FOUGHT_AGAINST'}),
 (r'uncle|aunt|nephew|niece', {'UNCLE_OR_AUNT_OF'}),
 (r'grand|ancestor|descend', {'ANCESTOR_OF', 'PARENT_OF'}),
 (r'father|mother|parent|child|son\b|daughter', {'PARENT_OF'}),
 (r'sibling|brother|sister', {'SIBLING_OF'}),
 (r'marri|wife|husband|spouse|wedding', {'MARRIED_TO'}),
 (r'kill|murder|death|died|slain|victim', {'KILLED', 'VICTIM_OF'}),
 (r'battle|fought|fight|side\b|siege', {'FOUGHT_IN', 'TOOK_PLACE_AT', 'PART_OF'}),
 (r'member|belong', {'MEMBER_OF'}),
 (r'\blord|head of', {'HEAD_OF', 'INSTANCE_OF'}),
 (r'serv|bannerman|hand of|master of', {'SERVES'}),
 (r'ally|allied|alliance', {'ALLIED_WITH'}),
 (r'sworn|vassal|liege', {'SWORN_TO'}),
 (r'\bseat|castle|rule[sd]? from|where', {'SEATED_AT', 'RULES_FROM', 'STAYED_AT', 'TOOK_PLACE_AT'}),
 (r'orchestrat|planned|ordered|behind', {'ORCHESTRATED'}),
 (r'captur|prisoner', {'CAPTURED'}),
 (r'seiz|took control', {'SEIZED'}),
 (r'succe|heir', {'SUCCEEDED'}),
 (r'wikidata|actor|actress|played|born|gender|first appear|cause of death', {'PLAYED_BY'}),
 (r'\bevent|part of|trigger', {'PART_OF', 'TRIGGERED'}),
 (r'king', {'RULES_FROM'}),
]
PATH_LIKE = r'connected|connection|path|link(ed)? '
# v2 fix (error analysis, R3): 'relationship between A and B' asks for ALL direct relationships,
# not for one shortest path, so it is no longer treated as a path question.
REL_BETWEEN = r'relationship between|relationships between|related|relation between'

# entity detection: full names, aliases and unique name words
_name_index, _word_count = {}, {}
for r in NAMES:
    for nm in [r['name'], r.get('alias')]:
        if nm:
            _name_index[nm.lower()] = (r['name'], r['labels'])
    for w in re.findall(r"[A-Z][\w']+", r['name']):
        _word_count.setdefault(w, set()).add(r['name'])
_unique_word = {w: list(ns)[0] for w, ns in _word_count.items() if len(ns) == 1 and len(w) > 3
                and w not in ('House', 'Battle', 'Siege', 'Death', 'Execution', 'Sack', 'Lord')}
_labels_by_name = {r['name']: r['labels'] for r in NAMES}

def find_entities(question):
    found, ql = {}, question.lower()
    for key, (nm, labs) in _name_index.items():
        if re.search(r'(?<!\w)' + re.escape(key) + r'(?!\w)', ql): found[nm] = labs
    for w in re.findall(r"[A-Z][\w']+", question):
        if w in _unique_word and _unique_word[w] not in found:
            found[_unique_word[w]] = _labels_by_name[_unique_word[w]]
    return found

def prune_schema(question):
    ql = question.lower()
    ents = find_entities(question)
    rels = set()
    for pat, types_ in REL_KEYWORDS:
        if re.search(pat, ql): rels |= types_
    with_wd = 'PLAYED_BY' in rels
    labels = {base_label(l) for l in ents.values()} | {l for labs in ents.values() for l in labs if l in SUBLABELS}
    if re.search(REL_BETWEEN, ql) and len(ents) >= 2:
        return render_schema(labels | set(BASE_LABELS) - {'Actor'}, rel_types=set(), with_wd=False, compact_rels=True), \
               {'mode': 'pruned-relationship', 'entities': list(ents), 'rels': 'all (names only)'}
    if re.search(PATH_LIKE, ql) and len(ents) >= 2:
        return render_schema(labels | set(BASE_LABELS) - {'Actor'}, rel_types=set(), with_wd=False, compact_rels=True), \
               {'mode': 'pruned-path', 'entities': list(ents), 'rels': 'all (names only)'}
    if not rels and not ents:
        return FULL_SCHEMA, {'mode': 'full-fallback', 'entities': [], 'rels': []}
    if not rels:   # entity question: its labels + compact list of relationship names
        return render_schema(labels, rel_types=set(), with_wd=with_wd, compact_rels=True), \
               {'mode': 'pruned-entity', 'entities': list(ents), 'rels': 'names only'}
    for (a, t, b) in REL_SCHEMA:
        if t in rels: labels |= {a, b}
    labels |= {sub_ for sub_, base in SUBLABELS.items() if base in labels and sub_ in NODE_PROPS}
    return render_schema(labels, rel_types=rels, with_wd=with_wd), \
           {'mode': 'pruned', 'entities': list(ents), 'rels': sorted(rels)}

print(f'FULL schema: {len(FULL_SCHEMA)} characters\n')
print(FULL_SCHEMA[:3000], '...')
""")
code(r"""
# what pruning gives for a few questions
for qq in ['Who betrayed Robb Stark, and how?', 'How is Greatjon Umber connected to Melisandre?',
           'According to Wikidata, which actor played Robb Stark, and when was he born?']:
    sch, info = prune_schema(qq)
    print('❓', qq, '\n', info, f'| {len(sch)} chars vs {len(FULL_SCHEMA)} full\n', sch, '\n', '-' * 80)
""")

md("### 3.3 Text2Cypher, execution, provenance, grounded answer")
code(r"""
TEXT2CYPHER_SYSTEM = ('You are an expert Neo4j Cypher developer. You translate questions about a '
                      'Game of Thrones knowledge graph into ONE read-only Cypher query.')

FEW_SHOTS = '''
Q: Who were Jaime Lannister's enemies?
Cypher:
MATCH (c:Character {name:'Jaime Lannister'})-[r:ENEMY_OF]-(e:Character)
RETURN e.name AS enemy, r.battles AS battles, r.inferred AS inferred, r.source AS source

Q: Which characters belong to House Stark?
Cypher:
MATCH (c:Character)-[r:MEMBER_OF]->(h:House {name:'House Stark'})
RETURN c.name AS character, r.inferred AS inferred, r.source AS source

Q: How is Theon Greyjoy connected to Tywin Lannister?
Cypher:
MATCH p = shortestPath((a:Character {name:'Theon Greyjoy'})-[*..8]-(b:Character {name:'Tywin Lannister'}))
WHERE all(n IN nodes(p) WHERE NOT n:Resource)
RETURN [r IN relationships(p) | startNode(r).name + ' -[' + type(r) + ']-> ' + endNode(r).name] AS steps,
       [r IN relationships(p) | type(r)] AS path_rels,
       [r IN relationships(p) | r.inferred] AS inferred, [r IN relationships(p) | r.source] AS source

Q: How many enemies does each house have?
Cypher:
MATCH (h:House)-[r:FOUGHT_AGAINST]-(e:House)
RETURN h.name AS house, count(e) AS enemies, collect(r.inferred) AS inferred, collect(r.source) AS source
ORDER BY enemies DESC

Q: What is the relationship between Tywin Lannister and Jaime Lannister?
Cypher:
MATCH (a:Character {name:'Tywin Lannister'})-[r]-(b:Character {name:'Jaime Lannister'})
RETURN type(r) AS relationship, startNode(r).name AS from, endNode(r).name AS to,
       properties(r) AS details, r.inferred AS inferred, r.source AS source

Q: Which actor played Tyrion Lannister?
Cypher:
MATCH (c:Character {name:'Tyrion Lannister'})-[r:PLAYED_BY]->(a:Actor)
RETURN a.name AS actor, a.birth_date AS birth_date, r.inferred AS inferred, r.source AS source
'''

RULES = '''Rules:
1. Output ONLY the Cypher query - no explanation, no markdown fences.
2. Read-only: never use CREATE, MERGE, DELETE, SET, REMOVE, DROP, LOAD CSV or CALL apoc.
3. Use only labels, relationship types and properties from the schema. Use exact full names.
4. For EVERY relationship you use, also return its `inferred` flag and its `source` (columns named inferred / source, or lists for paths).
5. Match symmetric relationships without direction.
6. For path questions ("how is A connected to B") use shortestPath with [*..8], exclude :Resource nodes and
   return the directed `steps` exactly as in the example (direction matters).
7. For "relationship between A and B" questions return ALL direct relationships between A and B in both
   directions with their properties (no shortestPath).
8. Add LIMIT 50 unless you aggregate.'''

def build_t2c_prompt(question, schema, error_feedback=''):
    p = f'Graph schema:\n{schema}\n\n{RULES}\n\nExamples:\n{FEW_SHOTS}\nQ: {question}\nCypher:'
    if error_feedback:
        p += f'\n\n(Your previous query failed. Fix it.)\n{error_feedback}'
    return p

def text2cypher(question, schema, error_feedback=''):
    raw = call_llm(build_t2c_prompt(question, schema, error_feedback), TEXT2CYPHER_SYSTEM)
    return re.sub(r'^```(?:cypher)?|```$', '', raw.strip(), flags=re.I | re.M).strip()

WRITE_PATTERN = re.compile(r'\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\s+CSV|FOREACH)\b|apoc\.', re.I)
is_read_only = lambda c: not WRITE_PATTERN.search(c)

def to_jsonable(v):
    if isinstance(v, Node):         return {'labels': sorted(v.labels), **{k: to_jsonable(x) for k, x in dict(v).items()}}
    if isinstance(v, Relationship): return {'type': v.type, **{k: to_jsonable(x) for k, x in dict(v).items()}}
    if isinstance(v, Path):         return {'nodes': [to_jsonable(n) for n in v.nodes], 'rels': [to_jsonable(r) for r in v.relationships]}
    if isinstance(v, list):         return [to_jsonable(x) for x in v]
    if isinstance(v, dict):         return {k: to_jsonable(x) for k, x in v.items()}
    if hasattr(v, 'iso_format'):    return v.iso_format()          # neo4j Date
    return v

def run_cypher(cypher):
    with driver.session(database=NEO4J_DB) as s:
        return [{k: to_jsonable(v) for k, v in rec.items()} for rec in s.run(cypher)]

# ---- provenance: explicit (hand-built), inferred (rules) and wikidata (external) ----
def detect_provenance(rows):
    from_source, from_flag, wd_props = set(), set(), False
    def walk(o):
        nonlocal wd_props
        if isinstance(o, dict):
            if o.get('source') == 'wikidata' and 'type' not in o and 'labels' in o:   # an :Actor node
                wd_props = True
            for k, v in o.items():
                kl = k.lower()
                if kl.startswith('wd_') or kl in ('wikidata_id', 'birth_date', 'country_of_citizenship'):
                    if v not in (None, [], ''): wd_props = True
                if 'inferred' in kl:
                    for b in (v if isinstance(v, list) else [v]):
                        if b is True: from_flag.add('inferred')
                        elif b is False: from_flag.add('explicit')
                elif 'source' in kl:
                    for s_ in (v if isinstance(v, list) else [v]):
                        from_source.add({'manual': 'explicit', 'inference': 'inferred', 'wikidata': 'wikidata'}.get(s_, ''))
                elif isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(rows)
    found = (from_source - {''}) or from_flag
    if wd_props: found = set(found) | {'wikidata'}
    return found

# v3: fallback when the query did not return inferred/source (aggregations, node-only queries):
# decide from the relationship types used in the Cypher query.
INFERENCE_ONLY = {'ENEMY_OF', 'BETRAYED', 'ANCESTOR_OF', 'UNCLE_OR_AUNT_OF', 'FOUGHT_AGAINST'}
MIXED_TYPES = {'SIBLING_OF', 'ALLIED_WITH', 'INSTANCE_OF'}          # explicit and inferred edges exist
WIKIDATA_ONLY = {'PLAYED_BY'}
def provenance_from_cypher(cypher):
    types = set()
    for inside in re.findall(r'\[([^\]]*)\]', cypher or ''):
        for m in re.findall(r':\s*([A-Z_|]+)', inside):
            types |= {t for t in m.split('|') if t}
    if not types:
        return {'explicit'}                       # only node properties of the hand-built graph
    out = set()
    for t in types:
        if t in INFERENCE_ONLY: out.add('inferred')
        elif t in WIKIDATA_ONLY: out.add('wikidata')
        elif t in MIXED_TYPES: out |= {'explicit', 'inferred'}
        else: out.add('explicit')
    return out

PROV_TEXT = {'explicit': 'explicit relationships of our hand-built graph',
             'inferred': "relationships produced by the graph's inference rules",
             'wikidata': 'information retrieved from Wikidata (external knowledge base)'}
def prov_label(found):
    return '+'.join(sorted(found)) if found else 'unknown'
def prov_sentence(found):
    if not found:
        return 'No matching data was found in the knowledge graph.'
    parts = [PROV_TEXT[k] for k in ('explicit', 'inferred', 'wikidata') if k in found]
    return 'Source: this answer comes from ' + ', and '.join(parts) + '.'

ANSWER_SYSTEM = 'You answer questions about Game of Thrones using ONLY the database result you are given. Never use outside knowledge.'

def grounded_answer(question, cypher, rows, found):
    prompt = f'''Question: {question}
Cypher query that was run: {cypher}
Database result (JSON): {json.dumps(rows, ensure_ascii=False, default=str)[:7000]}

Write a short, clear answer in English based ONLY on the result (mention the names and numbers it contains).
If the result contains `steps`, describe each step exactly in the direction written there ("A -[REL]-> B" means A REL B)
and say how many hops the path has. Never reverse a step.
If the result is empty, say that the knowledge graph does not contain the answer.
Finish with exactly this sentence: "{prov_sentence(found)}"'''
    return call_llm(prompt, ANSWER_SYSTEM).strip()

def ask(question, schema_mode='pruned', max_retries=2, verbose=True):
    schema, pinfo = (FULL_SCHEMA, {'mode': 'full'}) if schema_mode == 'full' else prune_schema(question)
    log = {'question': question, 'schema_mode': pinfo['mode'], 'attempts': [], 't2c_prompt_tokens': [], 't2c_seconds': []}
    error, rows, cypher = '', None, None
    for attempt in range(max_retries + 1):
        cypher = text2cypher(question, schema, error)
        log['attempts'].append(cypher)
        log['t2c_prompt_tokens'].append(LAST_USAGE.get('prompt_tokens')); log['t2c_seconds'].append(LAST_USAGE.get('seconds'))
        if not is_read_only(cypher):
            error = 'The query contained a write clause. Only read queries are allowed.'; continue
        try:
            t0 = time.perf_counter(); rows = run_cypher(cypher); log['neo4j_ms'] = round(1000 * (time.perf_counter() - t0), 1)
            break
        except Exception as e:
            error = f'Query:\n{cypher}\nNeo4j error:\n{e}'
    if rows is None:
        log.update(cypher=cypher, rows=None, provenance='n/a', answer='Could not generate a valid query.')
        return log
    found = detect_provenance(rows)
    if not found and rows:                      # v3 fallback
        found = provenance_from_cypher(cypher)
    answer = grounded_answer(question, cypher, rows, found)
    if prov_sentence(found) not in answer:
        answer += '\n' + prov_sentence(found)
    log.update(cypher=cypher, rows=rows, provenance=prov_label(found), answer=answer)
    if verbose:
        print('❓', question, f"   [schema: {pinfo['mode']}, prompt tokens: {log['t2c_prompt_tokens'][-1]}]")
        if len(log['attempts']) > 1:
            print(f"⚠ needed {len(log['attempts'])} attempts; first query was:\n{log['attempts'][0]}\n")
        print('🔎 Cypher:\n' + cypher)
        print('📦 Raw result:', json.dumps(rows, ensure_ascii=False, indent=1, default=str)[:1500])
        print('💬 Answer:\n' + answer)
        print('-' * 90)
    return log
""")
code(r"""
_ = ask('Who betrayed Robb Stark, and how?')
""")

md(r"""
## 4. Quantitative evaluation
15 questions (3 per type), each with a **gold answer written by the group** (`evaluation/test_set.json`; checked against the graph with `tools/kgmodel.py`).
**Automatic scoring:** an answer is correct when it contains every key item of the gold answer (`must_include`); for path-finding, when the returned path has the gold number of hops (the shortest path, several equally short paths are all correct).
Review the `auto_correct` column by hand and fix it in `manual_correct` if needed: the accuracy is computed from `manual_correct`.
""")
code(r"""
TEST_SET = json.load(open(os.path.join(PROJECT_DIR, 'evaluation', 'test_set.json'), encoding='utf-8'))

def path_hops(rows):
    best = None
    def walk(o):
        nonlocal best
        if isinstance(o, dict):
            for k, v in o.items():
                kl = k.lower()
                h = None
                if isinstance(v, list) and v and ('rel' in kl or 'type' in kl or 'step' in kl) and all(isinstance(x, (str, dict)) for x in v):
                    h = len(v)
                elif isinstance(v, list) and v and 'node' in kl:
                    h = len(v) - 1
                elif isinstance(v, dict) and 'rels' in v and 'nodes' in v:
                    h = len(v['rels'])
                elif kl in ('hops', 'length', 'path_length', 'pathlength') and isinstance(v, int):
                    h = v
                if h is not None:
                    best = h if best is None else min(best, h)
                elif isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(rows or [])
    return best

def auto_score(item, log):
    ans = (log.get('answer') or '').lower()
    if log.get('rows') is None:
        return False, 'no valid Cypher'
    if item['type'] == 'Path-finding':
        h = path_hops(log['rows'])
        return h == item['gold_hops'], f"hops={h} (gold {item['gold_hops']})"
    missing = [m for m in item['must_include'] if m.lower() not in ans]
    return not missing, ('missing: ' + ', '.join(missing)) if missing else 'all key items present'

def error_cause(log, ok):
    if ok: return ''
    if log.get('rows') is None: return 'Incorrect Cypher (syntax / write clause, all retries failed)'
    if log['rows'] == []: return 'Empty result: wrong names, direction or missing schema information'
    return 'Wrong or incomplete answer: check the Cypher against the gold answer (wrong query or LLM hallucination)'

def run_eval(schema_mode):
    out = []
    for item in TEST_SET:
        log = ask(item['question'], schema_mode=schema_mode, verbose=False)
        ok, why = auto_score(item, log)
        out.append({'id': item['id'], 'type': item['type'], 'question': item['question'], 'gold': item['gold'],
                    'cypher': log.get('cypher'), 'raw_result': json.dumps(log.get('rows'), ensure_ascii=False, default=str)[:600],
                    'answer': log.get('answer'), 'provenance': log.get('provenance'),
                    'expected_provenance': item['expected_provenance'],
                    'auto_correct': ok, 'manual_correct': ok, 'check': why, 'error_cause': error_cause(log, ok),
                    'attempts': len(log['attempts']), 'schema_mode': log['schema_mode'],
                    't2c_prompt_tokens': log['t2c_prompt_tokens'][-1], 't2c_seconds': log['t2c_seconds'][-1],
                    'neo4j_ms': log.get('neo4j_ms')})
        print(f"{item['id']:<3} {'✔' if ok else '✘'} {log['schema_mode']:<14} {why}")
    return pd.DataFrame(out)

print('=== pruned schema (our final system) ===')
df_pruned = run_eval('pruned')
""")
code(r"""
# >>> Review here: set manual_correct by hand where the automatic check is wrong, e.g.
# df_pruned.loc[df_pruned.id == 'R3', 'manual_correct'] = True
def accuracy_table(df):
    t = df.groupby('type').agg(questions=('id', 'count'), correct=('manual_correct', 'sum'))
    t.loc['TOTAL'] = [t.questions.sum(), t.correct.sum()]
    t['accuracy'] = (t.correct / t.questions).map('{:.0%}'.format)
    return t

acc = accuracy_table(df_pruned)
display(acc)
print(f"Accuracy = {int(df_pruned.manual_correct.sum())}/{len(df_pruned)} = {df_pruned.manual_correct.mean():.1%}")
display(df_pruned[~df_pruned.manual_correct][['id', 'question', 'cypher', 'check', 'error_cause']])

EVAL = os.path.join(PROJECT_DIR, 'evaluation')
df_pruned.to_csv(os.path.join(EVAL, 'results_pruned.csv'), index=False)
with open(os.path.join(EVAL, 'evaluation_results.md'), 'w', encoding='utf-8') as f:
    f.write('## Accuracy\n\n' + acc.to_markdown() + '\n\n## All questions\n\n')
    f.write(df_pruned[['id', 'type', 'question', 'gold', 'cypher', 'answer', 'provenance', 'manual_correct', 'error_cause']].to_markdown(index=False))
print('saved evaluation/results_pruned.csv and evaluation/evaluation_results.md')
""")

md(r"""
## 5. Performance optimization
### 5.1 Indexing – EXPLAIN / PROFILE before and after
Seven representative chatbot queries are profiled **without** our indexes and **with** the range indexes of `cypher/05_indexes.cypher`. We record the plan's start operator (EXPLAIN), total **db hits** (PROFILE) and the server time (average of 30 runs, after 5 warm-up runs).
""")
code(r"""
PERF_QUERIES = {
 'Entity lookup':   "MATCH (c:Character {name:'Walder Frey'}) RETURN c.name, c.title",
 'Relationship':    "MATCH (t:Character)-[r:BETRAYED]->(k:Character {name:'Robb Stark'}) RETURN t.name, r.evidence",
 'Listing':         "MATCH (c:Character)-[f:FOUGHT_IN]->(b:Battle {name:'Battle of the Blackwater'}) WHERE f.side = 'Lannister' RETURN c.name",
 'Path (5 hops)':   "MATCH p = shortestPath((a:Character {name:'Greatjon Umber'})-[*..8]-(b:Character {name:'Melisandre'})) WHERE all(n IN nodes(p) WHERE NOT n:Resource) RETURN length(p)",
 'Comparison':      "MATCH (k:Character)-[:KILLED]->(v) WHERE k.name IN ['Arya Stark','Ramsay Bolton'] RETURN k.name, count(v) AS kills",
 'Events by year':  "MATCH (e:Event) WHERE e.year = 299 RETURN e.name",
 'Class instances': "MATCH (n)-[:INSTANCE_OF]->(c:Class {name:'Lord'}) RETURN n.name",
}
INDEX_NAMES = ['character_name', 'house_name', 'location_name', 'event_name', 'class_name', 'event_year', 'actor_name', 'rel_fought_side']

def plan_ops(plan):
    ops = []
    def walk(p):
        ops.append(p.get('operatorType', p.get('operator_type', '?')).split('@')[0])
        for c in p.get('children', []): walk(c)
    walk(plan); return ops

def total_db_hits(prof):
    h = prof.get('dbHits', prof.get('args', {}).get('DbHits', 0)) or 0
    return h + sum(total_db_hits(c) for c in prof.get('children', []))

def measure(cypher, runs=30, warmup=5):
    with driver.session(database=NEO4J_DB) as s:
        plan = s.run('EXPLAIN ' + cypher).consume().plan
        prof = s.run('PROFILE ' + cypher).consume().profile
        for _ in range(warmup): s.run(cypher).consume()
        times = []
        for _ in range(runs):
            summ = s.run(cypher).consume()
            times.append(summ.result_available_after + summ.result_consumed_after)
    leaf_ops = [o for o in plan_ops(plan) if 'Scan' in o or 'Seek' in o]
    return {'start_operators': ', '.join(dict.fromkeys(leaf_ops)), 'db_hits': total_db_hits(prof),
            'avg_ms': round(statistics.mean(times), 3), 'median_ms': statistics.median(times)}

def drop_indexes():
    with driver.session(database=NEO4J_DB) as s:
        for n in INDEX_NAMES: s.run(f'DROP INDEX {n} IF EXISTS')

def create_indexes():
    build_kg.run_file(driver, os.path.join(PROJECT_DIR, 'cypher', '05_indexes.cypher'), NEO4J_DB, verbose=False)
    with driver.session(database=NEO4J_DB) as s:
        s.run('CALL db.awaitIndexes(300)')

drop_indexes()
before = {k: measure(v) for k, v in PERF_QUERIES.items()}
create_indexes()
after = {k: measure(v) for k, v in PERF_QUERIES.items()}

rows = []
for k in PERF_QUERIES:
    b, a = before[k], after[k]
    rows.append({'query': k, 'plan before': b['start_operators'], 'plan after': a['start_operators'],
                 'db hits before': b['db_hits'], 'db hits after': a['db_hits'],
                 'db hits saved': f"{1 - a['db_hits'] / b['db_hits']:.0%}" if b['db_hits'] else '-',
                 'avg ms before': b['avg_ms'], 'avg ms after': a['avg_ms']})
df_idx = pd.DataFrame(rows)
df_idx.loc[len(df_idx)] = ['TOTAL', '', '', df_idx['db hits before'].sum(), df_idx['db hits after'].sum(),
                           f"{1 - df_idx['db hits after'].sum() / df_idx['db hits before'].sum():.0%}",
                           round(df_idx['avg ms before'].sum(), 3), round(df_idx['avg ms after'].sum(), 3)]
df_idx.to_csv(os.path.join(EVAL, 'performance_indexing.csv'), index=False)
df_idx
""")
code(r"""
# Plans for the report (one query, before vs after)
print('BEFORE:', before['Entity lookup']); print('AFTER :', after['Entity lookup'])
display(q('SHOW INDEXES YIELD name, type, labelsOrTypes, properties, state'))
""")

md(r"""
### 5.2 Schema pruning – full schema vs only the relevant schema
The same 15 questions are answered again with the **full** schema in the Text2Cypher prompt. We compare the Text2Cypher prompt tokens (reported by Gemini), the Text2Cypher latency, and the accuracy. (This makes another ~30 LLM calls.)
""")
code(r"""
print('=== full schema ===')
df_full = run_eval('full')
df_full.to_csv(os.path.join(EVAL, 'results_full.csv'), index=False)
""")
code(r"""
# >>> apply the same manual corrections to df_full if needed, e.g. df_full.loc[df_full.id == 'R3', 'manual_correct'] = True
full_schema_tokens = count_tokens(FULL_SCHEMA)
pruned_schema_tokens = [count_tokens(prune_schema(it['question'])[0]) for it in TEST_SET]

cmp = pd.DataFrame({
  'metric': ['schema tokens (avg per question)', 'Text2Cypher prompt tokens (avg)', 'Text2Cypher latency s (avg)',
             'Text2Cypher latency s (median)', 'accuracy', 'queries needing a retry'],
  'full schema': [full_schema_tokens, round(df_full.t2c_prompt_tokens.mean(), 1), round(df_full.t2c_seconds.mean(), 2),
                  round(df_full.t2c_seconds.median(), 2), f"{df_full.manual_correct.mean():.0%}", int((df_full.attempts > 1).sum())],
  'pruned schema': [round(statistics.mean(pruned_schema_tokens), 1), round(df_pruned.t2c_prompt_tokens.mean(), 1),
                    round(df_pruned.t2c_seconds.mean(), 2), round(df_pruned.t2c_seconds.median(), 2),
                    f"{df_pruned.manual_correct.mean():.0%}", int((df_pruned.attempts > 1).sum())],
})
saving = 1 - df_pruned.t2c_prompt_tokens.mean() / df_full.t2c_prompt_tokens.mean()
print(f'Prompt tokens saved by pruning: {saving:.0%}')
cmp.to_csv(os.path.join(EVAL, 'performance_schema_pruning.csv'), index=False)

per_q = pd.DataFrame({'id': df_full.id, 'type': df_full.type, 'pruning mode': df_pruned.schema_mode,
                      'tokens full': df_full.t2c_prompt_tokens, 'tokens pruned': df_pruned.t2c_prompt_tokens,
                      'sec full': df_full.t2c_seconds, 'sec pruned': df_pruned.t2c_seconds,
                      'correct full': df_full.manual_correct, 'correct pruned': df_pruned.manual_correct})
per_q.to_csv(os.path.join(EVAL, 'performance_schema_pruning_per_question.csv'), index=False)
display(cmp); display(per_q)
with open(os.path.join(EVAL, 'performance_report.md'), 'w', encoding='utf-8') as f:
    f.write('## Indexing\n\n' + df_idx.to_markdown(index=False) + '\n\n## Schema pruning\n\n' + cmp.to_markdown(index=False)
            + '\n\n' + per_q.to_markdown(index=False))
print('saved evaluation/performance_*.csv and performance_report.md')
""")

md("## 6. Demo for the presentation\n### 6.1 LPG → KG, before / after")
code(r"""
q_before = '''MATCH (t)-[r:BETRAYED|UNCLE_OR_AUNT_OF|FOUGHT_AGAINST]-() WHERE r.inferred = false RETURN count(r) AS edges'''
q_after  = '''MATCH (t)-[r:BETRAYED|UNCLE_OR_AUNT_OF|FOUGHT_AGAINST]-() WHERE r.inferred = true RETURN type(r) AS rel, count(r)/2 AS edges'''
print('BEFORE (LPG, only hand-written edges):'); display(q(q_before))
print('AFTER (KG, with inference):'); display(q(q_after))
""")
md("### 6.2 One question per provenance type")
code(r"""
for qq in ['Which characters fought on the Lannister side at the Battle of the Blackwater?',   # explicit
           "Who are Joffrey Baratheon's uncles and aunts?",                                     # inferred (chained)
           'Which actor played Cersei Lannister, and when was the actor born?']:                # Wikidata only
    ask(qq)
""")
md("### 6.3 Interactive mode")
code(r"""
while True:
    qq = input('Ask about the War of the Five Kings (empty to quit): ').strip()
    if not qq: break
    ask(qq)
""")

nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "language_info": {"name": "python"}},
      "cells": []}
for i, (t, src) in enumerate(cells):
    c = {"cell_type": t, "metadata": {}, "source": src.splitlines(keepends=True), "id": f"c{i:02d}"}
    if t == "code":
        c.update(outputs=[], execution_count=None)
    nb["cells"].append(c)
out = os.path.join(ROOT, "chatbot", "FinalProject_GraphRAG.ipynb")
json.dump(nb, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("wrote", out, len(cells), "cells")

# Evaluation of GPT-6 Luna Flex

[Questions and reference queries](../data/testset.json) · [Questions, gold answers and displayed answers](answers.csv) · [Raw Flex records](flex/) · [Timing and usage](performance.md)

Each of 15 questions ran in English, Turkish and French with two schema modes. The runs share one graph. Each combination ran once. The languages ran in parallel. We alternated the first mode between questions. Each row in answers.csv has a key with language, schema and question ID. The field auto_correct is the automatic screen. The reported rate uses this field.

**Project reviewers**  
Kylian Gousselot, Eşref Eren Bulut and Nahit Eren Bulut.

| Language | Full | Pruned | Total | Accuracy |
|---|---:|---:|---:|---:|
| English | 15/15 | 15/15 | 30/30 | 100% |
| Turkish | 13/15 | 15/15 | 28/30 | 93.33% |
| French | 15/15 | 15/15 | 30/30 | 100% |
| All | 43/45 | 45/45 | 88/90 | 97.78% |

| Type and IDs | Full | Pruned | Both |
|---|---:|---:|---:|
| Entity information E1–E3 | 8/9 | 9/9 | 17/18 |
| Relationships R1–R3 | 8/9 | 9/9 | 17/18 |
| Paths P1–P3 (5, 5 and 4 hops) | 9/9 | 9/9 | 18/18 |
| Lists L1–L3 | 9/9 | 9/9 | 18/18 |
| Comparisons C1–C3 | 9/9 | 9/9 | 18/18 |

## Two warnings and one ambiguous answer

The automatic screen checks the returned source label, expected terms, explicit Wikidata credit where applicable and path order and length. Accuracy equals accepted answers divided by all answers. The check flagged R1 and E2. E1 shows a limitation of word matching. The following three answers all used the Turkish full schema.

- **R1, incomplete answer.** The generated path used two explicit parent links and an inferred sibling link. Its mixed source label differed from the reference's direct inferred cousin link. The checker rejected the label. The mixed label fits that longer route, but the answer stopped after identifying the mothers as sisters. It omitted the word “cousins” and left the question incomplete. A better check would allow a valid alternate path and still require the conclusion.
- **E2, false rejection.** Both subjects were present. The Turkish plural “İksirler” did not match the expected singular form for Potions. Normalize subject names before comparing them.
- **E1, unclear event despite a pass.** The expected house and year appeared. The sentence linked 1992 to Ravenclaw without clearly saying that Luna started at Hogwarts in 1992. The automatic screen accepted both terms. Require the event as well as the year.

The family and school-year captions added after the experiment use returned evidence. They did not change the recorded scores. New questions and repeated trials would help us check how well these findings generalize.

## Evidence and scope

The 15 reference queries check local data, paths and sources without GPT. E3 depends entirely on the external PORTRAYED_BY link. The raw records under flex/en, flex/tr and flex/fr retain calls, Cypher, rows, displayed and raw answers. The one repair was English R1 in pruned mode.

The older English trial in standard/ used earlier code. Its pruned R1 showed only the cousin path and lost the explanation. Those 30 answers appear as old-* in flex/answers.csv for comparison. They are excluded from the 90-row answers.csv and both tables above. The baseline folder contains one historical query fixture used by regression tests.

# Scaled KVKK Knowledge Graph — Entity & Relationship Schema (Final Project)

## Scaling Comparison: Assignment #4 → Final Project

| Layer / Metric | Assignment #4 | Final Project (Full-Scale) | Growth Factor |
| :--- | :---: | :---: | :---: |
| Domain Nodes (LPG) | 62 | **105** | 1.69× *(4.2× 1-person min, 1.75× 3-person min)* |
| External KB Nodes (`:ExternalEntity`, Wikidata) | 0 | **14** *(15 domain nodes linked to QIDs)* | New Layer |
| RDFS Ontology Nodes (`:Class` + `:Property`) | 58 *(31 + 27)* | **82** *(40 Classes + 42 Properties)* | 1.41× |
| Total Graph Nodes | 120 | **201** | 1.68× |
| Explicit Hand-Built Relationships | 107 | **216** | 2.02× |
| Chained Inference Rules (`inferred: true`) | 6 rules (43 edges) | **8 rules across 3 chained stages (145 edges)** | 3.37× edges |
| Wikidata Relationships (`source: "wikidata"`) | 0 | **19** | New Layer |
| RDFS Triples (`.ttl` via `rdflib-neo4j`) | 261 | **376** | 1.44× |
| Neo4j Range Indexes (`CREATE RANGE INDEX`) | 0 | **22** *(all ONLINE)* | New Layer |
| Dynamic Schema Pruning Modules | 0 (monolithic) | **9 modular slices** | New Layer |

---

## 1. Domain & External Node Inventory (119 Non-Resource Nodes)

- **Normative Documents (12):** `:Constitution` (1), `:Statute` (2), `:AmendmentLaw` (1), `:Regulation` (3), `:Communique` (2), `:InternationalInstrument` (3 — GDPR, CoE 108, 95/46/EC).
- **Legal Articles (36):** Anayasa m. 20, 124; KVKK m. 1–19, 21, 22, 28; TCK m. 135–140; Aydınlatma Tebliği m. 4; Başvuru Tebliği m. 5; VERBİS Yön. m. 5; Silme Yön. m. 7; Yurt Dışı Aktarım Yön. m. 10; GDPR m. 46.
- **KVKK Board Principle Decisions (5):** `:BoardDecision` (`dec_2018_10`, `dec_2019_10`, `dec_2018_119`, `dec_2020_167`, `dec_2024_959`).
- **Legal Actors & Institutions (10):** `:DataController` (1), `:DataProcessor` (1), `:DataSubject` (1), `:SupervisoryAuthority` (1), `:LegislativeBody` (1 — TBMM), `:JudicialBody` (3 — AYM, Ceza Mahkemeleri, İdare Mahkemeleri), `:Ministry` (1 — Adalet Bakanlığı), `:InternationalOrganization` (1 — Avrupa Konseyi).
- **Data Categories (8):** `:PersonalData` (4: Kimlik, İletişim, Finans, Konum/IP) + `:SpecialCategoryData` (4: Biyometrik, Sağlık, Genetik, Ceza Mahkumiyeti).
- **Legal Bases (6):** `:ConsentBasedBasis` (1), `:StatutoryExemptionBasis` (4), `:CrossBorderMechanism` (1).
- **Obligations (8):** `:PreventiveObligation` (4) + `:RemedialObligation` (4).
- **Data Subject Rights (5):** `:DataSubjectRight` (m. 11/a–c, d–e, ç–f, g–ğ, m. 13–14).
- **Sanctions (7):** `:AdministrativeFine` (3), `:CriminalPenalty` (3), `:SecurityMeasure` (1 — TCK m. 140/60).
- **Processing Activities (8):** 6 non-compliant scenarios (`E-Ticaret`, `Parmak İzi`, `Hastane`, `Genetik Lab`, `Fintek e-KYC`, `İşe Alım Adli Sicil`) + **2 fully compliant zero-risk control groups** (`İK Bordro` private sector + `Belediye Çağrı Merkezi` public sector).
- **Wikidata External Reference Entities (14):** `:ExternalEntity` (`Turkey Q43`, `European Union Q458`, `European Economic Area Q8932`, `Turkish Constitution of 1961 Q847801`, `Ankara Q3640`, `Çankaya Q1020646`, `Palace of Europe Q465591`, etc.).

---

## 2. Three Provenance Tiers of Relationships

1. **Explicit Hand-Built Edges (216):** `PART_OF` (36), `REFERS_TO` (35), `FULFILLS` (22), `PROCESSES` (16), `ISSUED_BY` (11), `BASED_ON` (10), `RELIES_ON` (9), `ENFORCED_BY` (9), `DEFINES_OBLIGATION` (8), `ESTABLISHES_BASIS` (7), `TRIGGERS_SANCTION` (7), `INTERPRETS` (6), `GRANTS_RIGHT` (6), `HAS_RIGHT` (5), `ADJUDICATES` (5), `AMENDS` (4), `HARMONIZED_WITH` (4), `GROUNDED_IN` (3), `ENACTED_BY` (3), `IMPOSES` (3), `AFFILIATED_WITH` (2), `APPLIES_TO` (1), `COMPLAINS_TO` (1), `ACTS_ON_BEHALF_OF` (1), `REVIEWS_APPEALS_AGAINST` (1).
2. **Chained & Transitive Inferred Edges (`inferred: true`, 145 across 8 rules):**
   - *Stage 1:* `MUST_COMPLY_WITH` (45), `IMPACTS_IF_AMENDED` (19, 2–5 hops), `DERIVES_AUTHORITY_FROM` (10), `JOINTLY_LIABLE_FOR` (1).
   - *Stage 2 (chained on Stage 1):* `BOUND_BY_PRECEDENT` (29), `EXPOSED_TO_SANCTION` (19).
   - *Stage 3 (chained on Stage 2):* `SUBJECT_TO_ENFORCEMENT_BY` (17), `AGGRAVATED_PENALTY_APPLIES` (5).
3. **External Wikidata Edges (`source: "wikidata"`, 19):** `WD_APPLIES_TO_JURISDICTION` (10), `WD_HEADQUARTERED_IN` (4), `WD_PART_OF` (4), `WD_REPLACES` (1).

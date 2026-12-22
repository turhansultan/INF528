# Quantitative Evaluation Results — 15-Question Gold-Standard Suite (Task 4)

- **Model:** `gemini-4-hydrogen` | **Database:** `kvkkfinal`
- **Pruned Schema (Production) Accuracy:** **14 / 15 (93.3%)** *(Partial: 1, Incorrect: 0)*
- **Full Schema (Baseline) Accuracy:** **14 / 15 (93.3%)** *(Partial: 1, Incorrect: 0)*

## Accuracy by Question Type

| Question Type | Total | Full Schema Accuracy | Pruned Schema Accuracy |
| :--- | :---: | :---: | :---: |
| Entity information | 3 | 3/3 (100.0%) | 3/3 (100.0%) |
| Relationship | 3 | 3/3 (100.0%) | 3/3 (100.0%) |
| Path-finding | 3 | 3/3 (100.0%) | 3/3 (100.0%) |
| Listing | 3 | 2/3 (66.7%) | 2/3 (66.7%) |
| Comparison | 3 | 3/3 (100.0%) | 3/3 (100.0%) |

## Full 15-Question Accuracy Table

| ID | Question Type | Expected Prov. | Detected Prov. (Pruned) | Rows | Full Verdict | Pruned Verdict | Retried? |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| Q01 | Entity information | EXPLICIT | EXPLICIT | 6 | CORRECT | CORRECT | No |
| Q02 | Entity information | EXPLICIT | EXPLICIT | 6 | CORRECT | CORRECT | No |
| Q03 | Entity information | WIKIDATA | EXPLICIT + WIKIDATA (source: "wikidata") | 4 | CORRECT | CORRECT | No |
| Q04 | Relationship | EXPLICIT + INFERRED | EXPLICIT + INFERRED (inferred: true) | 10 | CORRECT | CORRECT | No |
| Q05 | Relationship | INFERRED | EXPLICIT + INFERRED (inferred: true) | 6 | CORRECT | CORRECT | No |
| Q06 | Relationship | EXPLICIT + WIKIDATA | EXPLICIT + WIKIDATA (source: "wikidata") | 5 | CORRECT | CORRECT | No |
| Q07 | Path-finding | EXPLICIT + INFERRED | EXPLICIT + INFERRED (inferred: true) | 9 | CORRECT | CORRECT | No |
| Q08 | Path-finding | EXPLICIT | EXPLICIT | 2 | CORRECT | CORRECT | No |
| Q09 | Path-finding | EXPLICIT | EXPLICIT + INFERRED (inferred: true) | 6 | CORRECT | CORRECT | No |
| Q10 | Listing | EXPLICIT + INFERRED | EXPLICIT + INFERRED (inferred: true) | 10 | CORRECT | CORRECT | No |
| Q11 | Listing | EXPLICIT + INFERRED | EXPLICIT + INFERRED (inferred: true) | 8 | PARTIAL | PARTIAL | No |
| Q12 | Listing | EXPLICIT | EXPLICIT | 7 | CORRECT | CORRECT | No |
| Q13 | Comparison | EXPLICIT + INFERRED | EXPLICIT + INFERRED (inferred: true) | 8 | CORRECT | CORRECT | No |
| Q14 | Comparison | EXPLICIT | EXPLICIT | 7 | CORRECT | CORRECT | No |
| Q15 | Comparison | EXPLICIT + WIKIDATA | EXPLICIT + WIKIDATA (source: "wikidata") | 13 | CORRECT | CORRECT | No |

## Error & Self-Healing Analysis

- **`Q11` (Listing — Full Schema)** — Verdict: **PARTIAL** (`MISSING_FACT`): The answer accurately lists the impacted KVKK articles (m. 2, 6, 8, 9, 18) and Yurt Dışı Aktarım Yönetmeliği m. 10 with their hop distances and correctly identifies both explicit and inferred provenance. However, due to filtering documents strictly to Statute and Regulation in the Cypher query, it misses Aydınlatma Tebliği m. 4 from the gold standard and required facts checklist.
- **`Q11` (Listing — Pruned Schema)** — Verdict: **PARTIAL** (`MISSING_FACT`): The answer accurately retrieves 8 rows covering KVKK m. 2, 6, 8, 9, 18 and Yurt Dışı Aktarım Yönetmeliği m. 10 with exact hop distances and EXPLICIT + INFERRED provenance. However, due to filtering for only :Statute or :Regulation in the Cypher query, it omits Aydınlatma Tebliği m. 4, which is a required fact in the gold standard.
- **`Q13` (Comparison — Full Schema)** — Verdict: **CORRECT** (`NONE`): The Cypher query returned all 8 processes, and the answer accurately compares every process on obligation count, fulfilled controls, sanction risks, and aggravated penalties while correctly identifying the two zero-risk control groups (Belediye and İK Bordro), all required facts, and both explicit and inferred provenance.
  - *Self-healing retry triggered:* First-attempt error/empty issue: `{neo4j_code: Neo.ClientError.Statement.SyntaxError} {message: Aggregation column contains implicit grouping expressions. For example, in 'RETURN n.a, n.a + n.b + count(*)' the aggregation expression 'n.a + n.b + count(*)' includes the implicit grouping key 'n.b'. It may be possible to rewrite the query by extracting these grouping/aggregation expressions into a preceding WITH clause. Illegal expression(s): YukumlulukProvenance, KontrolProvenance, YaptirimProvenance (line 26, column 8 (offset: 1516))
"       YukumlulukProvenance + KontrolProvenance + YaptirimProvenance +"
        ^} {gql_status: 42001} {gql_status_description: error: syntax error or access rule violation - invalid syntax}`.

## Detailed Question-by-Question Gold Standard vs. Chatbot Answers

### Q01 — Entity information (`EXPLICIT` | Verdict: `CORRECT`)
**Question:** KVKK Madde 19, 21 ve 22'ye göre Kişisel Verileri Koruma Kurumu'nun kurumsal statüsü nedir, hangi bakanlıkla ilişkilidir, Kurul kaç üyeden oluşur ve üyeleri kimler seçer?

**Gold-Standard Answer:** KVKK m. 19 uyarınca Kişisel Verileri Koruma Kurumu kamu tüzel kişiliğini haiz, idari ve mali özerkliğe sahip bir kurumdur; merkezi Ankara'dadır ve T.C. Adalet Bakanlığı ile ilişkilidir. KVKK m. 21 uyarınca Kurul 9 üyeden oluşur (5 üye TBMM, 4 üye Cumhurbaşkanı tarafından 4 yıllığına seçilir). KVKK m. 22 uyarınca Kurul düzenleyici işlemler yapma, özel nitelikli veri önlemlerini belirleme, VERBİS'i tutma ve idari para cezası verme yetkisine sahiptir. (Açık mevzuat / explicit).

**Chatbot Answer (Pruned Schema):**
6698 sayılı Kişisel Verilerin Korunması Kanunu'nun (KVKK) 19, 21 ve 22. maddeleri uyarınca Kişisel Verileri Koruma Kurumu ve Kurulu'nun kurumsal yapısı, üyelik oluşumu ve görev-yetkileri şu şekildedir:

1. **Kurumun Kurumsal Statüsü ve İlişkili Olduğu Bakanlık (KVKK m. 19):**
   - **Statüsü:** Kişisel Verileri Koruma Kurumu, kamu tüzel kişiliğini haiz, idari ve mali özerkliğe sahip bir kurumdur (KVKK m. 19/1). Merkezi Ankara'dadır (KVKK m. 19/2).
   - **İlişkili Bakanlık:** Kurum, **T.C. Adalet Bakanlığı** ile ilişkilidir (KVKK m. 19/2).

2. **Kurulun Üye Sayısı, Seçimi ve Görev Süresi (KVKK m. 21):**
   - **Üye Sayısı:** Kişisel Verileri Koruma Kurulu toplam **9 üyeden** oluşmaktadır (KVKK m. 21/1-2).
   - **Üyeleri Seçen Makamlar:** Bu 9 üyenin **5'i Türkiye Büyük Millet Meclisi (TBMM)** tarafından, **4'ü ise Cumhurbaşkanı** tarafından seçilir (KVKK m. 21/1-2).
   - **Görev Süresi:** Kurul üyelerinin görev süresi 4 yıldır (KVKK m. 21/1-2).

3. **Kurulun Görev ve Yetkileri Kapsamında Kurumsal Rolü (KVKK m. 22 ve Anayasa m. 124):**
   - Kurul; düzenleyici işlemleri (yönetmelik, tebliğ, ilke kararı) çıkarmak, yeterlilik kararı vermek, özel nitelikli kişisel veriler için yeterli önlemleri belirlemek, Veri Sorumluları Sicili'ni (VERBİS) tutmak, şikayetleri incelemek, ihlal bildirimlerini değerlendirmek ve idari yaptırımlara (idari para cezalarına) karar vermekle görevli düzenleyici ve denetleyici otoritedir (KVKK m. 22/1-ç, d, e).
   - Kurumun kamu tüzel kişiliği statüsü gereği kanunun uygulanmasını göstermek üzere çıkardığı yönetmelikler, Anayasa m. 124/1 kapsamındaki düzenleyici işlem yetkisine de dayanmaktadır.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Bu yanıt, doğrudan 6698 sayılı KVKK'nın 19, 21 ve 22. maddeleri ile Anayasa m. 124'e ilişkin açık mevzuat ve yönetişim kayıtlarına dayanmaktadır.

**Generated Cypher:**
```cypher
MATCH (a:Article)-[r]-(target)
WHERE a.id IN ['art_kvkk_19', 'art_kvkk_21', 'art_kvkk_22']
  AND type(r) IN ['PART_OF', 'REFERS_TO', 'AMENDS']
RETURN
  a.id AS EntityId,
  a.name AS EntityName,
  a.articleNo AS ArticleNo,
  a.topic AS Topic,
  a.summary AS Summary,
  a.clauses AS Clauses,
  null AS RoleDescription,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source,
  null AS LegalBasis,
  null AS AffiliationRelation,
  target.id AS TargetId,
  target.name AS TargetName
UNION ALL
MATCH (k:SupervisoryAuthority {id: 'actor_kurul'})-[r:AFFILIATED_WITH]-(target)
RETURN
  k.id AS EntityId,
  k.name AS EntityName,
  null AS ArticleNo,
  null AS Topic,
  null AS Summary,
  null AS Clauses,
  k.roleDescription AS RoleDescription,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source,
  r.legalBasis AS LegalBasis,
  r.relation AS AffiliationRelation,
  target.id AS TargetId,
  target.name AS TargetName
```

**Grader Rationale:** The chatbot executed a valid Cypher query returning 6 rows, accurately covered all required facts regarding KVKK Articles 19, 21, and 22 (status, Ministry of Justice affiliation, 9 members, 5 by TBMM, 4 by the President, duties), and correctly identified the provenance as explicit.

---

### Q02 — Entity information (`EXPLICIT` | Verdict: `CORRECT`)
**Question:** TCK Madde 139 ve Madde 140'a göre kişisel verilere karşı işlenen suçlar şikayete tabi midir ve bu suçlar bir şirket (tüzel kişi) yararına işlenirse şirket hakkında ne uygulanır?

**Gold-Standard Answer:** TCK m. 139 uyarınca TCK m. 135, 136 ve 138'deki kişisel veri suçları şikayete bağlı değildir; Cumhuriyet savcılığınca resen soruşturulur. TCK m. 140 ve m. 20 uyarınca tüzel kişilere hapis cezası verilemez; sorumlu gerçek kişiler yargılanır, tüzel kişi hakkında ise TCK m. 60 kapsamındaki güvenlik tedbirleri (iznin iptali, müsadere) uygulanır. (Açık mevzuat / explicit).

**Chatbot Answer (Pruned Schema):**
5237 sayılı Türk Ceza Kanunu (TCK) ve 6698 sayılı Kişisel Verilerin Korunması Kanunu'nun (KVKK) 17. maddesi çerçevesinde sorularınızın yanıtı şu şekildedir:

### 1. Kişisel Verilere Karşı İşlenen Suçlar Şikayete Tabi midir? (TCK m. 139)
**Hayır, şikayete tabi değildir.**
* **TCK m. 139/1** uyarınca; kişisel verilerin hukuka aykırı olarak kaydedilmesi (**TCK m. 135**; 1–3 yıl hapis, özel nitelikli verilerde %50 artırım), verileri hukuka aykırı olarak verme veya ele geçirme (**TCK m. 136**; 2–4 yıl hapis) ve kanuni süreler geçmesine rağmen verileri yok etmeme (**TCK m. 138**; 1–2 yıl hapis) suçlarının soruşturulması ve kovuşturulması **şikayete bağlı değildir**.
* Bu suçlar savcılıkça **resen** soruşturulur ve kovuşturulur.
* Ayrıca **KVKK m. 17/1** uyarınca kişisel verilere ilişkin suçlar bakımından TCK m. 135–140 hükümleri uygulanır ve yargılama yetkisi ceza mahkemelerine aittir (Kişisel Verileri Koruma Kurulu hapis cezası veremez).

### 2. Suçların Bir Şirket (Tüzel Kişi) Yararına İşlenmesi Halinde Ne Uygulanır? (TCK m. 140)
**Şirket tüzel kişiliğine hapis cezası verilemez; tüzel kişilere özgü güvenlik tedbirleri uygulanır.**
* **Ceza Sorumluluğunun Şahsiliği (TCK m. 20 ve TCK m. 140/1):** Ceza sorumluluğu şahsi olduğundan, şirket (tüzel kişi) hakkında hapis cezasına hükmolunmaz. Hapis cezası bakımından suçu işleyen **sorumlu gerçek kişiler** yargılanır ve cezalandırılır.
* **Tüzel Kişilere Özgü Güvenlik Tedbirleri (TCK m. 140/1 ve TCK m. 60):** TCK m. 135–138 kapsamındaki suçların bir tüzel kişi yararına işlenmesi halinde, tüzel kişi hakkında **TCK m. 60** kapsamında **iznin iptali** ve **müsadere** gibi tüzel kişilere özgü güvenlik tedbirlerine **Türk Ceza Mahkemeleri** tarafından hükmolunur.

**Veri Kaynağı / Dayanak Niteliği:**
* **Açık Mevzuat Verisi (Explicit):** Bu yanıt, doğrudan kanun maddeleri, yaptırım tanımları ve yargı mercii ilişkilerinden oluşan açık mevzuat verilerine dayanmaktadır.

**Generated Cypher:**
```cypher
MATCH (a:Article)
WHERE a.id IN ['art_tck_139', 'art_tck_140']
OPTIONAL MATCH (a)-[r:TRIGGERS_SANCTION|REFERS_TO|PART_OF]->(target)
OPTIONAL MATCH (jb:JudicialBody)-[r2:ADJUDICATES]->(target)
RETURN a.id AS articleId,
       a.articleNo AS articleNo,
       a.name AS articleName,
       a.topic AS topic,
       a.summary AS summary,
       a.clauses AS clauses,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source,
       labels(target) AS targetLabels,
       target.id AS targetId,
       target.name AS targetName,
       target.note AS targetNote,
       target.summary AS targetSummary,
       jb.name AS judicialBody,
       type(r2) AS adjudicationRelType,
       coalesce(r2.inferred, false) AS adjudicationIsInferred,
       coalesce(r2.source, 'local') AS adjudicationSource
ORDER BY a.articleNo, target.id
```

**Grader Rationale:** The Cypher query returned 6 rows with EXPLICIT provenance, and the answer accurately covers all required facts regarding TCK m. 139 (non-complaint/resen investigation for m. 135, 136, 138), TCK m. 140 and m. 20 (prosecution of natural persons and TCK m. 60 security measures for legal entities), and explicitly states the explicit legislative provenance.

---

### Q03 — Entity information (`EXPLICIT + WIKIDATA (source: "wikidata")` | Verdict: `CORRECT`)
**Question:** Wikidata verilerine göre 1982 T.C. Anayasası hangi anayasanın yerine geçmiştir ve yürürlük/kuruluş tarihi nedir; ayrıca 6698 sayılı KVKK ve AB GDPR'ın tam yayım/yürürlük tarihleri ile yetki alanları nelerdir?

**Gold-Standard Answer:** Wikidata harici bilgi tabanından alınan verilere göre: T.C. Anayasası (Q646519) 1982-11-07 kuruluş/kabul tarihlidir, Türkiye (Q43) yetki alanına aittir ve 1961 Anayasası'nın (Turkish Constitution of 1961, Q847801) yerine geçmiştir (WD_REPLACES, P1365). 6698 sayılı KVKK (Q12808674) 2016-04-07 tarihinde yayımlanmıştır ve Türkiye (Q43) yetki alanındadır. AB GDPR (Q1172506) 2016-05-04 yayım ve 2018-05-25 yürürlük tarihine sahip olup Avrupa Ekonomik Alanı (European Economic Area, Q8932) yetki alanına uygulanır. (Kaynak: Wikidata).

**Chatbot Answer (Pruned Schema):**
**Wikidata** harici bilgi tabanından alınan verilere göre, sorunuz kapsamındaki temel hukuki düzenlemelere ilişkin kuruluş, yayım/yürürlük tarihleri ve yetki alanı bilgileri aşağıda sunulmaktadır:

1. **Türkiye Cumhuriyeti Anayasası (Wikidata: `Q646519` — *Constitution of Turkey*):**
   - **Yerine Geçtiği Anayasa:** **Wikidata** verilerine göre (P1365 özelliği) 1982 T.C. Anayasası, **1961-1982 TC Anayasası**'nın (*Turkish Constitution of 1961*, `Q847801`) yerine geçmiştir.
   - **Kuruluş / Kabul Tarihi ve Yürürlük Bilgisi:** **Wikidata** kaydında Anayasa'nın kuruluş/oluşturulma tarihi **07.11.1982** (`1982-11-07`) olarak yer almaktadır; bununla birlikte **Wikidata** veri tabanında bu kayda ilişkin ayrı bir yayım tarihi veya yürürlük tarihi alanı bulunmamaktadır.
   - **Yetki Alanı:** **Türkiye** (`Q43`).

2. **6698 Sayılı Kişisel Verilerin Korunması Kanunu (Wikidata: `Q12808674` — *Law on the Protection of Personal Data*):**
   - **Yayım ve Yürürlük Tarihi:** **Wikidata** verilerine göre 6698 sayılı KVKK'nın yayım tarihi **07.04.2016** (`2016-04-07`) olarak kayıtlıdır. **Wikidata** kaydında Kanun'a ilişkin ayrıca doldurulmuş bir yürürlük tarihi verisi yer almamaktadır.
   - **Yetki Alanı:** **Türkiye** (`Q43`).

3. **Avrupa Birliği Genel Veri Koruma Tüzüğü — GDPR ((AB) 2016/679) (Wikidata: `Q1172506` — *General Data Protection Regulation*):**
   - **Yayım Tarihi:** **Wikidata** verilerine göre **04.05.2016** (`2016-05-04`).
   - **Yürürlük / Uygulama Tarihi:** **Wikidata** verilerine göre **25.05.2018** (`2018-05-25`).
   - **Yetki Alanı:** **Avrupa Ekonomik Alanı** (*European Economic Area*, `Q8932`).

*(Not: Yerel mevzuat kayıtlarında bu üç metin Türkiye Cumhuriyeti Anayasası m. 20 ve m. 124, 6698 sayılı KVKK'nın ilgili maddeleri ve GDPR m. 46 ile bağlantılı temel normatif belgeler olarak tanımlanmıştır.)*

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Türkiye Cumhuriyeti Anayasası, 6698 sayılı KVKK ve AB GDPR'a ilişkin yerel belge kayıtları ve hidrate edilen madde hükümleri.
- **Wikidata Harici Bilgi Tabanı (`source: "wikidata"`):** Anayasa'nın yerine geçtiği 1961 Anayasası (`Q847801`), kuruluş tarihi (`1982-11-07`), KVKK ve GDPR'ın yayım/yürürlük tarihleri (`2016-04-07`, `2016-05-04`, `2018-05-25`), QID tanımlayıcıları ve yetki alanları (`Q43`, `Q8932`) doğrudan **Wikidata** harici bilgi tabanından elde edilmiştir.

**Generated Cypher:**
```cypher
MATCH (n)
WHERE n.id IN ['doc_anayasa', 'doc_kvkk', 'doc_gdpr']
OPTIONAL MATCH (n)-[r:WD_REPLACES|WD_APPLIES_TO_JURISDICTION]->(target)
RETURN
  n.id AS nodeId,
  n.name AS documentName,
  n.wikidata_id AS wikidataId,
  n.wd_label_en AS wdLabelEn,
  n.wd_inception AS wdInception,
  n.wd_publication_date AS wdPublicationDate,
  n.wd_effective_date AS wdEffectiveDate,
  n.wd_official_website AS wdOfficialWebsite,
  n.wd_short_names AS wdShortNames,
  n.wd_instance_of AS wdInstanceOf,
  n.wd_source AS wdSource,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source,
  r.wikidataProperty AS wikidataProperty,
  target.id AS targetId,
  target.name AS targetName,
  target.name_en AS targetNameEn,
  target.wikidata_id AS targetWikidataId
ORDER BY n.id, RelType
```

**Grader Rationale:** Cevap altın standarttaki tüm olgusal unsurları (1961 Anayasası, 1982-11-07, 2016-04-07, 2016-05-04, 2018-05-25, QID'ler ve yetki alanları) eksiksiz biçimde içermekte ve verilerin Wikidata harici bilgi tabanından alındığını açıkça belirtmektedir.

---

### Q04 — Relationship (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı süreci hangi özel nitelikli verileri işlemektedir; çıkarım kurallarına göre hangi yaptırım risklerine, artırımlı TCK m. 135/2 hapis cezasına ve hangi yetkili yaptırım mercilerine tabidir?

**Gold-Standard Answer:** Süreç genetik veri ve sağlık verisi (SpecialCategoryData) işlemektedir ve yurt dışına aktarım yapmaktadır. Yalnızca aydınlatmayı yerine getirdiği için çıkarım kuralları (MUST_COMPLY_WITH -> EXPOSED_TO_SANCTION -> AGGRAVATED_PENALTY_APPLIES & SUBJECT_TO_ENFORCEMENT_BY) uyarınca: KVKK m. 18/1-b,c,ç (15.000–1.000.000 TL) ve m. 18/1-d Standart Sözleşme bildirimi (50.000–1.000.000 TL) idari para cezaları, TCK m. 135 (özel nitelikli veri nedeniyle TCK m. 135/2 %50 artırımla 1,5–4,5 yıl hapis) ve TCK m. 138 (1–2 yıl hapis) risklerine maruzdur. Yetkili merciler KVKK Kurulu (idari para cezaları) ve Türk Ceza Mahkemeleridir (hapis cezaları). (Explicit + Inferred).

**Chatbot Answer (Pruned Schema):**
**1. İşlenen Özel Nitelikli Kişisel Veriler**
Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı süreci, doğrudan iki tür özel nitelikli kişisel veri işlemektedir:
- **Genetik Veri** (DNA Profili, Kalıtsal Tarama)
- **Sağlık Verisi** (Tıbbi Teşhis, Reçete, Hasta Kaydı)

6698 sayılı KVKK m. 6/1 uyarınca özel nitelikli sayılan bu verilerin işlenmesi; 2024 (7499 sayılı Kanun) değişikliği sonrası m. 6/3’te öngörülen sınırlı işleme şartlarına, m. 6/4’e ve Kurul Kararı 2018/10 ile belirlenen yeterli ek güvenlik önlemlerine tabidir.

**2. Çıkarım Kurallarına Göre Tabi Olunan Yaptırım Riskleri**
Süreçteki eksik uyum yükümlülükleri üzerinden yapılan hukuki çıkarıma göre laboratuvar aşağıdaki idari ve cezai yaptırım risklerine maruz kalmaktadır:

- **İdari Para Cezası – Veri Güvenliği, Kurul Kararı ve VERBİS İhlali (KVKK m. 18/1-b, c, ç):** Kanuni taban aralığı **15.000 TL – 1.000.000 TL** olup alt bentler itibarıyla m. 18/1-b (veri güvenliği) için **15.000–1.000.000 TL**, m. 18/1-ç (VERBİS) için **20.000–1.000.000 TL** ve m. 18/1-c (Kurul kararını yerine getirmeme) için **25.000–1.000.000 TL** taban tutarları uygulanır (her yıl yeniden değerlemeye tabidir). Bu yaptırım riskini tetikleyen eksik yükümlülükler şunlardır:
  * Veri Güvenliği ve 72 Saat İhlal Bildirimi Yükümlülüğü (KVKK m. 12, Kurul Kararı 2019/10)
  * İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü (KVKK m. 13)
  * Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü (KVKK m. 6/3–4, Kurul Kararı 2018/10)
  * VERBİS Kayıt Yükümlülüğü (KVKK m. 16/2)

- **İdari Para Cezası – Standart Sözleşme 5 İş Günü Bildirim İhlali (KVKK m. 18/1-d, 2024):** 7499 sayılı Kanun ile getirilen düzenleme uyarınca **50.000 TL – 1.000.000 TL** kanuni taban aralığında idari para cezası öngörülür ve hem veri sorumlusu hem de veri işleyene uygulanabilir. Bu yaptırım riski, **Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü** (KVKK m. 9/4–5, Yönetmelik m. 14/5, Kurul Kararı 2024/959) eksikliğinden kaynaklanmaktadır.

- **Hapis Cezası – Verileri Hukuka Aykırı Kaydetme (TCK m. 135):** Temel ceza **1 yıldan 3 yıla kadar hapis** cezasıdır. Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğünün ihlali bu suç riskini tetiklemektedir.

- **Hapis Cezası – Verileri Yok Etmeme (TCK m. 138):** KVKK m. 7 ve m. 17/2 atfıyla, Silme, Yok Etme veya Anonim Hale Getirme Yükümlülüğünün yerine getirilmemesi halinde **1 yıldan 2 yıla kadar hapis** cezası uygulanır (bu süreçte doğrudan artırım oranı %0 olarak hesaplanmıştır; sorumlu gerçek kişiler yargılanır).

**3. Artırımlı TCK m. 135/2 Hapis Cezası**
Süreçte işlenen **Sağlık Verisi** ve **Genetik Veri** nedeniyle özel nitelikli kişisel verilerin hukuka aykırı kaydedilmesi halinde, **TCK m. 135/2** uyarınca temel cezada **%50 (yarı oranında) artırım** uygulanır. Buna göre temel **1 – 3 yıl** olan hapis cezası aralığı **1,5 – 4,5 yıl hapis** cezasına yükselmektedir (TCK m. 137 nitelikli halleri ve TCK m. 139 gereği resen soruşturma hükümleri de saklıdır).

**4. Yetkili Yaptırım Mercileri**
- **Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK):** KVKK m. 18/1-b, c, ç kapsamındaki veri güvenliği, Kurul kararı ve VERBİS ihlalleri ile KVKK m. 18/1-d kapsamındaki Standart Sözleşme 5 iş günü bildirim ihlali idari para cezalarını uygulamaya yetkilidir.
- **İdare Mahkemeleri:** KVKK m. 18/3 (7499 s.K.) uyarınca Kurul tarafından verilen idari para cezalarına (özellikle KVKK m. 18/1-b, c, ç yaptırımlarına) karşı başvurulacak yargısal itiraz/dava merciidir.
- **Türk Ceza Mahkemeleri:** TCK m. 135 (verileri hukuka aykırı kaydetme) ve TCK m. 138 (verileri yok etmeme) suçlarına ilişkin hapis cezalarının yargılama ve hüküm merciidir.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Sürecin işlediği özel nitelikli kişisel veri kategorileri ve kanuni madde/karar hükümleri.
- **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Eksik uyum yükümlülüklerinden yaptırım risklerine, özel nitelikli veri türünden artırımlı TCK m. 135/2 ceza aralığına ve yaptırımlar üzerinden yetkili mercilere uzanan zincirleme hukuki çıkarımlar.

**Generated Cypher:**
```cypher
MATCH (pa:ProcessingActivity)-[r:PROCESSES|EXPOSED_TO_SANCTION|AGGRAVATED_PENALTY_APPLIES|SUBJECT_TO_ENFORCEMENT_BY]->(target)
WHERE (pa.id = 'act_genetik_lab' OR pa.name CONTAINS 'Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı')
  AND ((type(r) = 'PROCESSES' AND target:SpecialCategoryData)
       OR type(r) IN ['EXPOSED_TO_SANCTION', 'AGGRAVATED_PENALTY_APPLIES', 'SUBJECT_TO_ENFORCEMENT_BY'])
RETURN pa.id AS ActivityId,
       pa.name AS ActivityName,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source,
       labels(target) AS TargetLabels,
       target.id AS TargetId,
       target.name AS TargetName,
       target.sensitivity AS Sensitivity,
       target.minFineTRY AS MinFineTRY,
       target.maxFineTRY AS MaxFineTRY,
       target.minPrisonYears AS MinPrisonYears,
       target.maxPrisonYears AS MaxPrisonYears,
       target.aggravatedIncreasePercent AS AggravatedIncreasePercent,
       r.rule AS InferenceRule,
       r.dueToMissingObligations AS DueToMissingObligations,
       r.legalBasis AS LegalBasis,
       r.adjustedMinYears AS AdjustedMinYears,
       r.adjustedMaxYears AS AdjustedMaxYears,
       r.triggeredByData AS TriggeredByData,
       r.viaSanctions AS ViaSanctions
ORDER BY RelType, TargetId
```

**Grader Rationale:** The chatbot executed a valid Cypher query returning 10 rows and accurately covered all required legal facts, including special category data types (genetik ve sağlık), exact administrative fines (15.000–1.000.000 TL and 50.000–1.000.000 TL), aggravated TCK m. 135/2 prison terms (1,5–4,5 yıl), TCK m. 138, enforcement authorities (KVKK Kurulu, Türk Ceza Mahkemeleri), and both explicit and inferred provenance.

---

### Q05 — Relationship (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** Veri işleyenin veri güvenliği konusunda veri sorumlusu ile müşterek sorumluluğu hangi kuraldan doğar; ayrıca Fintek Uzaktan Kimlik Doğrulama (e-KYC) süreci çıkarım kurallarına göre hangi KVKK Kurul İlke Kararlarıyla bağlıdır?

**Gold-Standard Answer:** KVKK m. 12/2 uyarınca veri işleyen, veri sorumlusu adına hareket ettiği için teknik ve idari veri güvenliği tedbirlerinde veri sorumlusu ile müştereken sorumludur (JOINTLY_LIABLE_FOR, inferred: true; ancak 72 saatlik ihlal bildirimi m. 12/5 gereği veri sorumlusuna aittir). Fintek e-KYC süreci biyometrik veri işleyip yurt dışı aktarım yaptığı için zincirleme BOUND_BY_PRECEDENT (inferred: true) kuralıyla Kurul Kararları 2018/10, 2019/10, 2018/119, 2020/167 ve 2024/959 ile bağlıdır.

**Chatbot Answer (Pruned Schema):**
### 1. Veri İşleyenin Veri Güvenliği Konusunda Müşterek Sorumluluğu

Veri işleyenin veri sorumlusu ile veri güvenliği konusundaki müşterek sorumluluğu, **KVKK Madde 12/2** hükmüne dayanan **müşterek sorumluluk kuralından** (`KVKK_12_2_Joint_Liability_Rule`) doğar. Buna göre:
- **Yasal Dayanak ve Kapsam:** KVKK m. 12/2 uyarınca veri sorumlusu, kişisel verilerin kendi adına başka bir gerçek veya tüzel kişi (**Veri İşleyen**) tarafından işlenmesi halinde, KVKK m. 12/1'de öngörülen hukuka aykırı işlemeyi ve erişimi önleme ile verilerin muhafazasını sağlamaya yönelik her türlü teknik ve idari tedbirin alınması hususunda veri işleyenle **müştereken sorumludur**.
- **İhlal Bildirimi Ayrımı:** Müşterek sorumluluk, **Veri Güvenliği ve 72 Saat İhlal Bildirimi Yükümlülüğü** kapsamında değerlendirilmekle birlikte; KVKK m. 12/5 ve Kurul Kararı 2019/10 gereğince hukuka aykırı erişim veya veri sızıntısı halinde en kısa sürede (en geç 72 saat içinde) Kurula ve ilgili kişiye bildirim yapma görevi öncelikle veri sorumlusuna aittir.
- **Yaptırım:** KVKK m. 12 kapsamındaki veri güvenliği yükümlülüklerinin ihlali, KVKK m. 18/1-b uyarınca **15.000 TL – 1.000.000 TL** kanun taban aralığında (her yıl yeniden değerlemeye tabi) idari para cezasına tabidir.

---

### 2. Fintek Uzaktan Kimlik Doğrulama (e-KYC / Yüz Tanıma) Sürecinin Bağlı Olduğu Kurul Kararları

**Fintek Uzaktan Kimlik Doğrulama (e-KYC / Yüz Tanıma) Süreci**, zincirleme emsal bağlayıcılığı çıkarım kuralı (`Chained_Board_Precedent_Binding_Rule`) uyarınca tabi olduğu hukuki yükümlülükler ve ilgili KVKK maddeleri üzerinden aşağıdaki **5 KVKK Kurul Kararı ve İlke Kararı** ile bağlıdır:

1. **Kurul Kararı 2018/10 (Özel Nitelikli Veriler İçin Yeterli Önlemler – 2018):**
   - **Bağlantı Yolu:** *Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü* → **KVKK Madde 6** (özellikle m. 6/4).
   - **İçerik:** Biyometrik veriler gibi özel nitelikli kişisel veriler için ayrı politika oluşturulması, şifreleme, iki faktörlü doğrulama, yetki matrisi ve fiziksel güvenlik tedbirlerinin alınmasını zorunlu kılar.

2. **Kurul Kararı 2020/167 (Biyometrik Mesai Takibinde Ölçülülük İlkesi – 2020):**
   - **Bağlantı Yolu:** *Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü* → **KVKK Madde 6**.
   - **İçerik:** Alternatif yöntemler mevcutken parmak izi/yüz tanıma gibi biyometrik yöntemlerin kullanılmasını **KVKK m. 4**'teki ölçülülük ilkesine aykırı bulan emsal karardır.

3. **Kurul Kararı 2019/10 (72 Saat Veri İhlali Bildirim Usulü – 2019):**
   - **Bağlantı Yolu:** *Veri Güvenliği ve 72 Saat İhlal Bildirimi Yükümlülüğü* → **KVKK Madde 12**.
   - **İçerik:** Veri ihlalinin öğrenilmesinden itibaren gecikmeksizin ve en geç **72 saat** içinde Kurula bildirim yapılmasını zorunlu kılar.

4. **Kurul İlke Kararı 2018/119 (Yetkisiz Erişimi Önleme Tedbirleri – 2018):**
   - **Bağlantı Yolu:** *Veri Güvenliği ve 72 Saat İhlal Bildirimi Yükümlülüğü* → **KVKK Madde 12**.
   - **İçerik:** Çalışanların veya üçüncü kişilerin kişisel verilere yetkisiz erişimini önleyici teknik ve idari önlemlerin alınmasını zorunlu kılar.

5. **Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri – 2024):**
   - **Bağlantı Yolu:** *Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü* → **KVKK Madde 9**.
   - **İçerik:** 7499 sayılı 2024 Reform Kanunu sonrasında yurt dışı aktarımda kullanılacak Standart Sözleşme ve Bağlayıcı Şirket Kuralları (BCR) metinleri ile imzalanan Standart Sözleşmenin **5 iş günü** içinde Kuruma bildirim usulünü yayımlar (Yurt Dışı Aktarım Yönetmeliği m. 10, m. 14/5 ve KVKK m. 9/5). Bildirim yükümlülüğünün ihlali, KVKK m. 18/1-d uyarınca hem veri sorumlusu hem veri işleyen hakkında **50.000 TL – 1.000.000 TL** kanun taban aralığında idari para cezasına tabidir.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Doğrudan mevzuat hükümleri (KVKK m. 4, m. 6, m. 9, m. 12, m. 18; Yurt Dışı Aktarım Yönetmeliği m. 10 ve m. 14/5), Kurul kararlarının/ilke kararlarının resmi içerikleri ve yaptırım hükümleri.
- **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Veri işleyenin müşterek sorumluluğunu türeten `KVKK_12_2_Joint_Liability_Rule` kuralı ile e-KYC işleme faaliyetini yükümlülükler ve kanun maddeleri üzerinden 5 Kurul kararına bağlayan `Chained_Board_Precedent_Binding_Rule` zincirleme çıkarım kuralı.

**Generated Cypher:**
```cypher
MATCH (dp:DataProcessor)-[r:JOINTLY_LIABLE_FOR]->(ob:RemedialObligation)
WHERE ob.id = 'ob_veri_guvenligi' OR ob.name CONTAINS 'Güvenli'
OPTIONAL MATCH (dp)-[:ACTS_ON_BEHALF_OF]->(dc:DataController)
RETURN
  'Müşterek Sorumluluk' AS QueryPart,
  dp.name AS SourceEntity,
  dc.name AS RelatedController,
  ob.name AS TargetEntity,
  r.rule AS Rule,
  r.legalBasis AS LegalBasis,
  null AS ViaObligations,
  null AS ViaArticles,
  null AS DecisionNo,
  null AS DecisionYear,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source
UNION
MATCH (pa:ProcessingActivity)-[r:BOUND_BY_PRECEDENT]->(bd:BoardDecision)
WHERE pa.id = 'act_fintech_kyc' OR pa.name CONTAINS 'Fintek Uzaktan Kimlik Doğrulama'
RETURN
  'Kurul İlke Kararı Bağlılığı' AS QueryPart,
  pa.name AS SourceEntity,
  null AS RelatedController,
  bd.name AS TargetEntity,
  r.rule AS Rule,
  null AS LegalBasis,
  r.viaObligations AS ViaObligations,
  r.viaArticles AS ViaArticles,
  bd.decisionNo AS DecisionNo,
  bd.year AS DecisionYear,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source
```

**Grader Rationale:** The chatbot accurately covers KVKK m. 12/2 joint liability, the m. 12/5 breach-notification distinction, all five required Board Decisions (2018/10, 2018/119, 2019/10, 2020/167, 2024/959) via chained inference rules, and correctly identifies the inferred provenance from 6 returned Neo4j rows.

---

### Q06 — Relationship (`EXPLICIT + WIKIDATA (source: "wikidata")` | Verdict: `CORRECT`)
**Question:** Wikidata ve mevzuat bilgilerine göre TBMM, Anayasa Mahkemesi, T.C. Adalet Bakanlığı, KVKK Kurumu ve Avrupa Konseyi'nin kuruluş tarihleri, resmi web siteleri ve merkez konumları nelerdir?

**Gold-Standard Answer:** Wikidata verilerine göre: TBMM (Q274918) kuruluş 1920-04-23, web https://www.tbmm.gov.tr/; Anayasa Mahkemesi (Q2037815) kuruluş 1961-01-01, web https://www.anayasa.gov.tr/, merkez Çankaya; T.C. Adalet Bakanlığı (Q4294877) kuruluş 1920-01-01, web http://www.justice.gov.tr/, merkez Ankara; KVKK Kurumu (Q61072436) web https://www.kvkk.gov.tr/; Avrupa Konseyi (Q8908) kuruluş 1949-05-05, web https://www.coe.int, merkez Palace of Europe (Strasbourg). (Kaynak: Wikidata).

**Chatbot Answer (Pruned Schema):**
Wikidata harici bilgi tabanından alınan verilere ve açık mevzuat kayıtlarına göre soruda yer alan kurum ve kuruluşların görev tanımları, kuruluş tarihleri, resmi web siteleri ve merkez konumları aşağıda sunulmuştur:

1. **Türkiye Büyük Millet Meclisi (TBMM)**
   - **Mevzuat Kapsamındaki Rolü:** 6698 sayılı KVKK, 5237 sayılı TCK ve 7499 sayılı Reform Kanunu'nu yasalaştıran ve KVKK Kurulu'nun 5 üyesini seçen yasama organıdır.
   - **Kuruluş Tarihi (Wikidata):** 1920-04-23 (23 Nisan 1920)
   - **Resmi Web Sitesi (Wikidata):** https://www.tbmm.gov.tr/
   - **Merkez Konumu (Wikidata):** III. TBMM Binası (Wikidata: Q25907014)
   - **Diğer Wikidata Bilgileri:** Kısa adları `TBMM`, `GNAT`; kurum türü `unicameral legislature` (Wikidata: Q274918).

2. **Türkiye Cumhuriyeti Anayasa Mahkemesi**
   - **Mevzuat Kapsamındaki Rolü:** Anayasa m. 20 kişisel verilerin korunması hakkının anayasallık denetimini ve bireysel başvuruları inceleyen yüksek mahkemedir.
   - **Kuruluş Tarihi (Wikidata):** 1961-01-01 (1 Ocak 1961)
   - **Resmi Web Sitesi (Wikidata):** https://www.anayasa.gov.tr/
   - **Merkez Konumu (Wikidata):** Çankaya (Wikidata: Q1020646)
   - **Diğer Wikidata Bilgileri:** Kurum türü `constitutional court`, `supreme court` (Wikidata: Q2037815).

3. **T.C. Adalet Bakanlığı**
   - **Mevzuat Kapsamındaki Rolü:** KVKK m. 19/2 uyarınca Kişisel Verileri Koruma Kurumu'nun ilişkili olduğu bakanlıktır.
   - **Kuruluş Tarihi (Wikidata):** 1920-01-01 (1 Ocak 1920)
   - **Resmi Web Sitesi (Wikidata):** http://www.justice.gov.tr/
   - **Merkez Konumu (Wikidata):** Ankara (Wikidata: Q3640)
   - **Diğer Wikidata Bilgileri:** Kurum türü `justice ministry` (Wikidata: Q4294877).

4. **Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK)**
   - **Mevzuat Kapsamındaki Rolü:** İkincil mevzuatı ve ilke kararlarını çıkaran, şikayetleri inceleyen, ihlal bildirimlerini değerlendiren ve idari para cezası uygulayan düzenleyici ve denetleyici otoritedir (6698 sayılı Kanun m. 18/1-a, b, c, ç ve 7499 sayılı Reform Kanunu ile eklenen m. 18/1-d kapsamındaki idari para cezası yaptırımları dahil).
   - **Kuruluş Tarihi (Wikidata):** Wikidata kayıtlarında yer almamaktadır.
   - **Resmi Web Sitesi (Wikidata):** https://www.kvkk.gov.tr/
   - **Merkez Konumu (Wikidata):** Wikidata bağlantılı merkez konum kaydı bulunmamaktadır.
   - **Diğer Wikidata Bilgileri:** Kurum türü `data protection authority` (Wikidata: Q61072436).

5. **Avrupa Konseyi (Council of Europe)**
   - **Mevzuat Kapsamındaki Rolü:** Türkiye'nin taraf olduğu 108 Sayılı Veri Koruma Sözleşmesi'ni kabul eden uluslararası kuruluştur.
   - **Kuruluş Tarihi (Wikidata):** 1949-05-05 (5 Mayıs 1949)
   - **Resmi Web Sitesi (Wikidata):** https://www.coe.int
   - **Merkez Konumu (Wikidata):** Palace of Europe (Wikidata: Q465591)
   - **Diğer Wikidata Bilgileri:** Kısa adı `CoE`; kurum türü `organization`, `intergovernmental organization` (Wikidata: Q8908).

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Kurum ve kuruluşların 6698 sayılı KVKK (m. 18, m. 19/2), 5237 sayılı TCK, 7499 sayılı Reform Kanunu, Anayasa m. 20 ve 108 Sayılı Sözleşme kapsamındaki görev ve rol tanımları.
- **Wikidata Harici Bilgi Tabanı (`source: "wikidata"`):** Kurumlara ait kuruluş tarihleri, resmi web siteleri, kısa adlar, nitelik tanımları, Wikidata tanımlayıcıları (QID) ve merkez konum bilgileri.

**Generated Cypher:**
```cypher
MATCH (n:LegislativeBody|JudicialBody|Ministry|SupervisoryAuthority|InternationalOrganization)
WHERE n.id IN ['actor_tbmm', 'actor_aym', 'actor_adalet_bak', 'actor_kurul', 'actor_coe']
OPTIONAL MATCH (n)-[r:WD_HEADQUARTERED_IN]->(hq:ExternalEntity)
RETURN n.id AS id,
       n.name AS name,
       n.roleDescription AS roleDescription,
       n.wikidata_id AS wikidataId,
       n.wd_inception AS wd_inception,
       n.wd_official_website AS wd_official_website,
       n.wd_short_names AS wd_short_names,
       n.wd_instance_of AS wd_instance_of,
       hq.name AS headquarters,
       hq.wikidata_id AS headquartersWikidataId,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source
ORDER BY n.name, hq.name
```

**Grader Rationale:** The chatbot answer accurately covers all five institutions' Wikidata inception dates, official websites, QIDs, and headquarters locations from the 5 returned Neo4j rows, includes all required facts, and clearly states both explicit legislation and Wikidata provenance.

---

### Q07 — Path-finding (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı sürecinden T.C. Anayasası'na ulaşan 5 adımlı (5-hop) hukuki dayanak zincirini (süreç → yükümlülük ← madde → madde → kanun → anayasa) adım adım gösterebilir misin?

**Gold-Standard Answer:** 5 adımlı (5-hop) zincir örneği: Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı -[MUST_COMPLY_WITH (inferred)]-> Özel Nitelikli Veri / Yurt Dışı Aktarım Yükümlülüğü <-[DEFINES_OBLIGATION (explicit)]- KVKK Madde 6 veya 9 -[REFERS_TO (explicit)]-> KVKK Madde 5 -[PART_OF (explicit)]-> 6698 Sayılı KVKK -[GROUNDED_IN (explicit)]-> T.C. Anayasası (5 hop; hem çıkarımsal hem açık ilişkiler).

**Chatbot Answer (Pruned Schema):**
**Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı** veri işleme faaliyetinden **Türkiye Cumhuriyeti Anayasası**'na ulaşan **5 adımlı (5-hop)** toplam **9 adet** hukuki dayanak zinciri tespit edilmiştir. Bu zincirler; sürecin tabi olduğu yükümlülükleri, bu yükümlülükleri düzenleyen kanun maddelerini, maddeler arası atıf veya değişiklik etki bağlantılarını, ilgili kanunu ve anayasal dayanağı sırasıyla birbirine bağlamaktadır.

### 1. Aydınlatma Yükümlülüğü Üzerinden Ulaşan Zincirler (5 Adım)

**Zincir 1 (Tamamı Açık Mevzuat Verisi — 5 Adım):**
1. **1. Adım (Süreç → Yükümlülük):** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(yerine getirir — açık veri)* ➔ **Aydınlatma Yükümlülüğü**
2. **2. Adım (Yükümlülük ← Madde):** Aydınlatma Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 10**
3. **3. Adım (Madde → Madde):** KVKK Madde 10 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 11**
4. **4. Adım (Madde → Kanun):** KVKK Madde 11 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım (Kanun → Anayasa):** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

**Zincir 2 (Çıkarımsal Uyum Kuralı İçeren — 5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **Aydınlatma Yükümlülüğü**
2. **2. Adım:** Aydınlatma Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 10**
3. **3. Adım:** KVKK Madde 10 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 11**
4. **4. Adım:** KVKK Madde 11 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

---

### 2. İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü Üzerinden Ulaşan Zincirler (5 Adım)

**Zincir 3 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü**
2. **2. Adım:** İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 13**
3. **3. Adım:** KVKK Madde 13 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 11**
4. **4. Adım:** KVKK Madde 11 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

**Zincir 4 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü**
2. **2. Adım:** İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 13**
3. **3. Adım:** KVKK Madde 13 ➔ *(değişiklik halinde etkiler — çıkarımsal hukuki kural)* ➔ **KVKK Madde 15**
4. **4. Adım:** KVKK Madde 15 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

**Zincir 5 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü**
2. **2. Adım:** İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 13**
3. **3. Adım:** KVKK Madde 13 ➔ *(değişiklik halinde etkiler — çıkarımsal hukuki kural)* ➔ **KVKK Madde 18**
4. **4. Adım:** KVKK Madde 18 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

---

### 3. Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü Üzerinden Ulaşan Zincirler (5 Adım)

**Zincir 6 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü**
2. **2. Adım:** Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 6**
3. **3. Adım:** KVKK Madde 6 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 5**
4. **4. Adım:** KVKK Madde 5 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

**Zincir 7 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü**
2. **2. Adım:** Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 6**
3. **3. Adım:** KVKK Madde 6 ➔ *(değişiklik halinde etkiler — çıkarımsal hukuki kural)* ➔ **KVKK Madde 18**
4. **4. Adım:** KVKK Madde 18 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

---

### 4. Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü Üzerinden Ulaşan Zincirler (5 Adım)

**Zincir 8 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü**
2. **2. Adım:** Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 9**
3. **3. Adım:** KVKK Madde 9 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 5**
4. **4. Adım:** KVKK Madde 5 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

**Zincir 9 (5 Adım):**
1. **1. Adım:** Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı ➔ *(uymakla yükümlüdür — çıkarımsal hukuki kural)* ➔ **Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü**
2. **2. Adım:** Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü ⬅ *(düzenleyen hüküm — açık veri)* ⬅ **KVKK Madde 9**
3. **3. Adım:** KVKK Madde 9 ➔ *(atıf yapar — açık veri)* ➔ **KVKK Madde 6**
4. **4. Adım:** KVKK Madde 6 ➔ *(parçasıdır — açık veri)* ➔ **6698 Sayılı Kişisel Verilerin Korunması Kanunu**
5. **5. Adım:** 6698 Sayılı Kişisel Verilerin Korunması Kanunu ➔ *(anayasal dayanağı — açık veri)* ➔ **Türkiye Cumhuriyeti Anayasası**

---

### Zincirlerde Yer Alan Temel Normların Hukuki Özeti
- **Anayasa Madde 20/3:** Herkesin kendisiyle ilgili kişisel verilerin korunmasını isteme hakkını güvence altına alır; bilgilendirilme, erişim, düzeltme/silme ve amaca uygun kullanım denetiminin bu hakka dahil olduğunu ve esas ve usullerin kanunla düzenleneceğini hükme bağlar.
- **KVKK Madde 10 & Aydınlatma Tebliği Madde 4–5:** Veri elde edilirken veri sorumlusunun kimliği, işleme amacı, aktarım alıcıları/amacı, toplama yöntemi, hukuki sebep ve m. 11 haklarının açık ve sade dille, açık rızadan ayrı olarak bildirilmesini zorunlu kılar (ihlali **KVKK m. 18/1-a** uyarınca 5.000–100.000 TL kanun taban aralığında idari para cezasına tabidir).
- **KVKK Madde 11 & Madde 13 (Başvuru Tebliği Madde 5):** İlgili kişinin bilgi talep etme, yurt içi/yurt dışı aktarılan üçüncü kişileri öğrenme, düzeltme/silme ve itiraz haklarını (m. 11/1-a..ğ) ile bu hakların kullanımı için veri sorumlusuna zorunlu başvuruyu ve **en geç 30 gün** içinde ücretsiz yanıt yükümlülüğünü (m. 13/1–2) düzenler.
- **KVKK Madde 15 & Madde 18:** Kurul kararlarının tebliğden itibaren gecikmeksizin ve **en geç 30 gün** içinde yerine getirilmesini (m. 15/5; ihlali m. 18/1-c uyarınca 25.000–1.000.000 TL) ve idari para cezalarını (m. 18) öngörür.
- **KVKK Madde 9/5 & Yurt Dışı Aktarım Yönetmeliği Madde 10 ve 14/5:** Yeterlilik kararı bulunmadığında uygun güvencelerin (anlaşma, BCR, Standart Sözleşme, yazılı taahhütname) sağlanmasını ve imzalanan Standart Sözleşmenin **5 iş günü** içinde Kuruma bildirilmesini düzenler (bildirim ihlali **KVKK m. 18/1-d** uyarınca 50.000–1.000.000 TL idari para cezasına tabidir).

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Süreç–yükümlülük yerine getirme ilişkisi (`Aydınlatma Yükümlülüğü` kapsamındaki ilk zincir), yükümlülüklerin kanun maddelerince tanımlanması, maddeler arası açık atıflar, maddelerin 6698 sayılı Kanunun parçası olması ve Kanunun T.C. Anayasası'na dayanması verileri.
- **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Laboratuvar sürecinin ilgili yükümlülüklere uymakla yükümlü olması kuralı (Zincir 2–9'un 1. adımı) ile bir kanun maddesinde yapılacak değişikliğin ilişkili diğer maddeleri etkilemesi kuralı (Zincir 4, 5 ve 7'nin 3. adımı).

**Generated Cypher:**
```cypher
MATCH p = (act:ProcessingActivity)-[r1:MUST_COMPLY_WITH|FULFILLS]->(ob)<-[r2:DEFINES_OBLIGATION]-(a1:Article)-[r3:REFERS_TO|IMPACTS_IF_AMENDED]->(a2:Article)-[r4:PART_OF]->(s)-[r5:GROUNDED_IN]->(c:Constitution)
WHERE (act.id = 'act_genetik_lab' OR act.name CONTAINS 'Genetik Test')
  AND (c.id = 'doc_anayasa' OR c.name CONTAINS 'Anayasası')
  AND (ob:PreventiveObligation OR ob:RemedialObligation)
  AND (s:Statute OR s:AmendmentLaw)
  AND a1 <> a2
RETURN length(p) AS Hops,
       [n IN nodes(p) | n.name] AS PathNodes,
       [r IN relationships(p) | type(r)] AS PathRels,
       [r IN relationships(p) | CASE WHEN r.source = 'wikidata' THEN 'wikidata' WHEN coalesce(r.inferred, false) THEN 'inferred' ELSE 'explicit' END] AS PathProvenance,
       [r IN relationships(p) | {RelType: type(r), isInferred: coalesce(r.inferred, false), source: coalesce(r.source, 'local')}] AS RelDetails
```

**Grader Rationale:** The chatbot accurately returned all 9 five-hop legal basis chains from the genetic testing process to the Constitution, covering the gold-standard paths (via KVKK Articles 6 and 9 to Article 5) and all required facts while clearly distinguishing explicit and inferred provenance at each step.

---

### Q08 — Path-finding (`EXPLICIT` | Verdict: `CORRECT`)
**Question:** Kurul Kararı 2024/959'dan başlayıp KVKK Madde 9 ve Madde 5 üzerinden T.C. Anayasası'na uzanan 4 adımlı (4-hop) normatif dayanak yolunu adım adım çıkarabilir misin?

**Gold-Standard Answer:** 4 adımlı (4-hop) açık normatif yol: Kurul Kararı 2024/959 -[INTERPRETS]-> KVKK Madde 9 -[REFERS_TO]-> KVKK Madde 5 (veya Madde 6) -[PART_OF]-> 6698 Sayılı KVKK -[GROUNDED_IN]-> Türkiye Cumhuriyeti Anayasası (4 hop, tamamı açık mevzuat ilişkisi).

**Chatbot Answer (Pruned Schema):**
Kurul Kararı 2024/959'dan (Standart Sözleşme ve BCR Metinleri) başlayarak KVKK Madde 9 ve KVKK Madde 5 üzerinden Türkiye Cumhuriyeti Anayasası'na uzanan **4 adımlı (4-hop)** iki ayrı açık normatif dayanak zinciri bulunmaktadır:

### 1. Yol: Kanun Bütünü Üzerinden Anayasal Dayanak Zinciri (Toplam 4 Adım)
1. **1. Adım:** **Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri)**, yurt dışına veri aktarımına ilişkin **KVKK Madde 9** hükmünü yorumlar ve uygular.
2. **2. Adım:** **KVKK Madde 9**, veri işleme şartları bakımından **KVKK Madde 5** hükmüne atıfta bulunur.
3. **3. Adım:** **KVKK Madde 5**, **6698 Sayılı Kişisel Verilerin Korunması Kanunu**'nun bir parçasıdır.
4. **4. Adım:** **6698 Sayılı Kişisel Verilerin Korunması Kanunu**, normatif dayanağını doğrudan **Türkiye Cumhuriyeti Anayasası**'ndan alır.

### 2. Yol: Anayasa Madde 20 Özelinde Anayasal Dayanak Zinciri (Toplam 4 Adım)
1. **1. Adım:** **Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri)**, **KVKK Madde 9** hükmünü yorumlar ve uygular.
2. **2. Adım:** **KVKK Madde 9**, **KVKK Madde 5** hükmüne atıfta bulunur.
3. **3. Adım:** **KVKK Madde 5**, kişisel verilerin korunmasını isteme hakkını ve kanunilik ilkesini düzenleyen **Anayasa Madde 20** hükmüne atıfta bulunur.
4. **4. Adım:** **Anayasa Madde 20**, **Türkiye Cumhuriyeti Anayasası**'nın bir parçasıdır.

**İlgili Anayasal ve Mevzuat Hükümleri Özeti:**
- **Anayasa Madde 20/3:** Herkes kendisiyle ilgili kişisel verilerin korunmasını isteme hakkına sahiptir; bilgilendirilme, erişim, düzeltme/silme ve amaca uygun kullanım denetimi bu hakka dahildir. Kişisel veriler ancak kanunda öngörülen hallerde veya kişinin açık rızasıyla işlenebilir; esas ve usuller kanunla düzenlenir.
- **İlgili Düzenleyici Çerçeve (Yurt Dışı Aktarım Yönetmeliği Madde 10 & KVKK Madde 9/5, 9/11, 18/1-d):** Yurt Dışı Aktarım Yönetmeliği m. 3 uyarınca ikincil düzenleme de 6698 sayılı KVKK m. 9/11 ve m. 22/1-e ile Anayasa m. 20/3 ve m. 124'e dayanmakta olup; imzalanan Standart Sözleşmelerin 5 iş günü içinde Kuruma bildirilmemesi KVKK m. 18/1-d (50.000–1.000.000 TL) yaptırımına tabidir.

**Veri Kaynağı / Dayanak Niteliği:**
* **Açık Mevzuat Verisi (Explicit)**

**Generated Cypher:**
```cypher
MATCH p = (dec:BoardDecision {id: 'dec_2024_959'})-[r1]->(a9:Article {id: 'art_kvkk_9'})-[r2]-(a5:Article {id: 'art_kvkk_5'})-[r3]->(mid)-[r4]->(const:Constitution {id: 'doc_anayasa'})
WHERE NOT mid:Resource AND NOT mid IN [dec, a9, a5, const]
RETURN
  length(p) AS Hops,
  [n IN nodes(p) | n.name] AS PathNodes,
  [r IN relationships(p) | type(r)] AS PathRels,
  [r IN relationships(p) | CASE WHEN r.source = 'wikidata' THEN 'wikidata' WHEN coalesce(r.inferred, false) THEN 'inferred' ELSE 'explicit' END] AS PathProvenance,
  [r IN relationships(p) | {RelType: type(r), isInferred: coalesce(r.inferred, false), source: coalesce(r.source, 'local')}] AS StepDetails
```

**Grader Rationale:** The chatbot executed a valid Cypher query returning 2 rows, accurately traced the 4-hop normative path from Kurul Kararı 2024/959 through KVKK Madde 9, Madde 5, and 6698 Sayılı KVKK to the Turkish Constitution, covered all required facts, and correctly stated the explicit provenance.

---

### Q09 — Path-finding (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** Aydınlatma Tebliği Madde 4'ten başlayarak KVKK Madde 10, KVKK Madde 18 ve İdari Para Cezası üzerinden KVKK Kurulu'nun itiraz mercii olan İdare Mahkemelerine (veya KVKK Kurulu'na) uzanan 4–5 adımlı yaptırım ve denetim zincirini adım adım göster.

**Gold-Standard Answer:** 5 adımlı (5-hop) yaptırım ve denetim zinciri: Aydınlatma Tebliği Madde 4 -[REFERS_TO]-> KVKK Madde 10 <-[REFERS_TO]- KVKK Madde 18 -[TRIGGERS_SANCTION]-> İdari Para Cezası (KVKK m. 18/1-a) <-[IMPOSES]- Kişisel Verileri Koruma Kurumu ve Kurulu <-[REVIEWS_APPEALS_AGAINST]- İdare Mahkemeleri (5 hop; tamamı açık mevzuat ilişkisi).

**Chatbot Answer (Pruned Schema):**
Aydınlatma Tebliği Madde 4'ten başlayarak KVKK Madde 10, KVKK Madde 18 ve İdari Para Cezaları üzerinden Kişisel Verileri Koruma Kurumu ve Kurulu'na (KVKK) 4 adımda, Kurul kararlarının yargısal itiraz mercii olan İdare Mahkemelerine ise 5 adımda ulaşan yaptırım ve denetim zinciri aşağıda adım adım sunulmaktadır.

### 1. Aydınlatma Yükümlülüğü Temel Yaptırım ve İtiraz Zinciri (4 ve 5 Adımlı Yol)

* **1. Adım — Aydınlatma Tebliği Madde 4 → KVKK Madde 10:**
  Aydınlatma Tebliği Madde 4 (ve bağlantılı Madde 5), aydınlatma metinlerinde yer alması zorunlu asgari bilgi unsurları ile usul kurallarını (veri sorumlusunun kimliği, işleme amacı, aktarım, hukuki sebep, toplama yöntemi ve KVKK m. 11 kapsamındaki hakların açık, anlaşılır, sade dille ve açık rıza metninden ayrı olarak sunulması) detaylandırarak KVKK Madde 10'daki bilgilendirme yükümlülüğüne bağlanır.
* **2. Adım — KVKK Madde 10 → KVKK Madde 18:**
  KVKK Madde 10/1-a..e uyarınca veri elde edilirken ilgili kişiyi bilgilendirme yükümlülüğüne uyulmaması hali, kabahat ve yaptırım düzenlemesi olan KVKK Madde 18'e atıf yapar.
* **3. Adım — KVKK Madde 18 → İdari Para Cezası – Aydınlatma İhlali (KVKK m. 18/1-a):**
  KVKK Madde 18/1-a kapsamında aydınlatma yükümlülüğünün ihlali, **5.000 TL – 100.000 TL** kanun taban tutar aralığında idari para cezası yaptırımını tetikler (belirtilen taban tutarlar her yıl yeniden değerlemeye tabidir).
* **4. Adım — İdari Para Cezası → Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK) [4 Adımlı Zincir Sonu]:**
  KVKK Madde 18 uyarınca öngörülen bu idari para cezası, yetkili denetim otoritesi olan Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK) tarafından uygulanır.
* **5. Adım — Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK) → İdare Mahkemeleri [5 Adımlı Tam Zincir]:**
  KVKK Madde 18/3 (2024 tarihli 7499 sayılı Kanun değişikliği sonrası) uyarınca, Kurul tarafından verilen idari para cezalarına karşı yargısal itiraz/dava yolu olarak **İdare Mahkemeleri** görevlidir.

### 2. KVKK Madde 18 Üzerinden Bağlanan Diğer İdari Para Cezası Zincirleri (4 ve 5 Adımlı Paralel Yollar)

Aydınlatma yükümlülüğünün doğrudan yaptırım karşılığı KVKK m. 18/1-a olmakla birlikte, KVKK Madde 18 düğümünün tüm idari para cezası bentlerini bünyesinde barındırması sebebiyle aynı 4 adımlı (KVKK Kurulu) ve 5 adımlı (İdare Mahkemeleri) denetim zinciri aşağıdaki iki yaptırım kategorisi üzerinden de izlenebilmektedir:

* **İdari Para Cezası – Veri Güvenliği, Kurul Kararı ve VERBİS İhlali (KVKK m. 18/1-b, c, ç):**
  * *KVKK m. 18/1-b (Veri güvenliği — m. 12):* 15.000 TL – 1.000.000 TL kanun taban tutar aralığı.
  * *KVKK m. 18/1-c (Kurul kararlarını 30 gün içinde yerine getirmeme — m. 15):* 25.000 TL – 1.000.000 TL kanun taban tutar aralığı.
  * *KVKK m. 18/1-ç (VERBİS kayıt/bildirim yükümlülüğü — m. 16):* 20.000 TL – 1.000.000 TL kanun taban tutar aralığı.
  * (Bu tutarlar da her yıl yeniden değerlemeye tabi olup kamu kurumları için m. 18/3 uyarınca disiplin hükümleri uygulanır; 4. adımda KVKK Kurulu tarafından uygulanır ve 5. adımda İdare Mahkemelerinin denetimine tabidir.)
* **İdari Para Cezası – Standart Sözleşme 5 İş Günü Bildirim İhlali (KVKK m. 18/1-d, 2024):**
  * 7499 sayılı 2024 Reform Kanunu ile KVKK m. 9/5 bağlantılı olarak eklenen m. 18/1-d uyarınca, imzalanan Standart Sözleşmenin 5 iş günü içinde Kuruma bildirilmemesi halinde hem veri sorumlusu hem veri işleyene **50.000 TL – 1.000.000 TL** taban idari para cezası uygulanabilir; 4. adımda KVKK Kurulu'na, 5. adımda ise İdare Mahkemelerine bağlanır.

**Veri Kaynağı / Dayanak Niteliği:** Bu yanıtta yer alan tüm tespitler **Açık Mevzuat Verisi (Explicit)** niteliğindeki doğrudan mevzuat ve yaptırım kayıtlarına dayanmaktadır (çıkarımsal kural veya Wikidata harici bilgi tabanı verisi kullanılmamıştır).

**Generated Cypher:**
```cypher
MATCH p = (a1:Article {id: 'art_aydinlatma_teb_4'})-[r1:REFERS_TO|IMPACTS_IF_AMENDED]-(a2:Article {id: 'art_kvkk_10'})-[r2:REFERS_TO|IMPACTS_IF_AMENDED]-(a3:Article {id: 'art_kvkk_18'})-[r3:TRIGGERS_SANCTION]->(f:AdministrativeFine)<-[r4:IMPOSES]-(k:SupervisoryAuthority {id: 'actor_kurul'})<-[r5:REVIEWS_APPEALS_AGAINST]-(j:JudicialBody {id: 'actor_idare_mahkemesi'})
RETURN
  length(p) AS Hops,
  [n IN nodes(p) | n.name] AS PathNodes,
  [r IN relationships(p) | type(r)] AS PathRels,
  [r IN relationships(p) | CASE WHEN r.source = 'wikidata' THEN 'wikidata' WHEN coalesce(r.inferred, false) THEN 'inferred' ELSE 'explicit' END] AS PathProvenance,
  [r IN relationships(p) | {RelType: type(r), isInferred: coalesce(r.inferred, false), source: coalesce(r.source, 'local')}] AS StepProvenance
UNION
MATCH p = (a1:Article {id: 'art_aydinlatma_teb_4'})-[r1:REFERS_TO|IMPACTS_IF_AMENDED]-(a2:Article {id: 'art_kvkk_10'})-[r2:REFERS_TO|IMPACTS_IF_AMENDED]-(a3:Article {id: 'art_kvkk_18'})-[r3:TRIGGERS_SANCTION]->(f:AdministrativeFine)<-[r4:IMPOSES]-(k:SupervisoryAuthority {id: 'actor_kurul'})
RETURN
  length(p) AS Hops,
  [n IN nodes(p) | n.name] AS PathNodes,
  [r IN relationships(p) | type(r)] AS PathRels,
  [r IN relationships(p) | CASE WHEN r.source = 'wikidata' THEN 'wikidata' WHEN coalesce(r.inferred, false) THEN 'inferred' ELSE 'explicit' END] AS PathProvenance,
  [r IN relationships(p) | {RelType: type(r), isInferred: coalesce(r.inferred, false), source: coalesce(r.source, 'local')}] AS StepProvenance
```

**Grader Rationale:** The chatbot executes a valid Cypher query returning 6 rows and accurately details the 4-hop and 5-hop enforcement chains from Aydınlatma Tebliği Madde 4 through KVKK Madde 10, KVKK Madde 18, and İdari Para Cezası (m. 18/1-a) to KVKK Kurulu and İdare Mahkemeleri, covering all checklist items and correctly identifying the provenance as explicit.

---

### Q10 — Listing (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** RDFS ontolojisine göre 6698 sayılı KVKK'ya dayanılarak çıkarılan TÜM ikincil mevzuatları (Yönetmelik, Tebliğ ve Kurul İlke Kararları) türleriyle birlikte listele ve hangilerinin çıkarımsal olarak T.C. Anayasası'ndan yetki aldığını belirt.

**Gold-Standard Answer:** SecondaryLegislation üst sınıfı (subClassOf*0..) üzerinden toplam 10 ikincil düzenleme vardır: 3 Yönetmelik (VERBİS, Silme/Yok Etme, Yurt Dışı Aktarım), 2 Tebliğ (Aydınlatma, Başvuru Usul ve Esasları) ve 5 Kurul İlke Kararı (2018/10, 2019/10, 2018/119, 2020/167, 2024/959). Bunların tamamı (10/10) geçişli DERIVES_AUTHORITY_FROM (inferred: true) kuralıyla T.C. Anayasası'ndan yetki alır.

**Chatbot Answer (Pruned Schema):**
6698 sayılı Kişisel Verilerin Korunması Kanunu'na (KVKK) dayanılarak çıkarılan ve sistemdeki normlar hiyerarşisi kapsamında tanımlanan tüm ikincil mevzuatlar (toplam 10 düzenleyici işlem), türlerine göre aşağıda listelenmiştir. KVKK m. 22/1-ç, d, e hükümleri uyarınca Kurulun yönetmelik, tebliğ ve ilke kararı gibi düzenleyici işlemler yapma yetkisi bulunmakta olup; Anayasa Madde 20/3 (kanunilik ve kişisel verilerin korunması hakkı) ile Anayasa Madde 124/1 (kamu tüzel kişilerinin kanunların uygulanmasını göstermek üzere düzenleme yapma yetkisi) çerçevesinde, listelenen **10 ikincil mevzuatın tamamı** 6698 sayılı KVKK aracılığıyla çıkarımsal olarak Türkiye Cumhuriyeti Anayasası'ndan yetki almaktadır.

### 1. Yönetmelikler (3 Adet)
- **Kişisel Verilerin Silinmesi, Yok Edilmesi veya Anonim Hale Getirilmesi Hakkında Yönetmelik**
  - Doğrudan Dayanak: 6698 sayılı KVKK
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik**
  - Doğrudan Dayanak: 6698 sayılı KVKK (Yönetmelik m. 3 uyarınca KVKK m. 9/11 ve m. 22/1-e ile Anayasa m. 20/3 ve m. 124'e dayanmaktadır)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Veri Sorumluları Sicili Hakkında Yönetmelik**
  - Doğrudan Dayanak: 6698 sayılı KVKK (KVKK m. 16 kapsamında VERBİS yükümlülükleriyle bağlantılıdır)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.

### 2. Tebliğler (2 Adet)
- **Aydınlatma Yükümlülüğünün Yerine Getirilmesinde Uyulacak Usul ve Esaslar Hakkında Tebliğ**
  - Doğrudan Dayanak: 6698 sayılı KVKK (KVKK m. 10 aydınlatma yükümlülüğünü ve Tebliğ m. 4–5 asgari unsurları detaylandırır)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ**
  - Doğrudan Dayanak: 6698 sayılı KVKK (KVKK m. 11 ve m. 13 kapsamında başvuru kanalları ve 30 günlük yanıt süresini düzenler)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.

### 3. Kurul Kararları ve İlke Kararları (5 Adet)
- **Kurul Kararı 2018/10 (Özel Nitelikli Veriler İçin Yeterli Önlemler)**
  - Doğrudan Dayanak: 6698 sayılı KVKK (m. 22/1-ç yetkisi kapsamında)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Kurul İlke Kararı 2018/119 (Yetkisiz Erişimi Önleme Tedbirleri)**
  - Doğrudan Dayanak: 6698 sayılı KVKK
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Kurul Kararı 2019/10 (72 Saat Veri İhlali Bildirim Usulü)**
  - Doğrudan Dayanak: 6698 sayılı KVKK (KVKK m. 12/5 veri ihlali bildirimi çerçevesinde)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Kurul Kararı 2020/167 (Biyometrik Mesai Takibinde Ölçülülük İlkesi)**
  - Doğrudan Dayanak: 6698 sayılı KVKK
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.
- **Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri)**
  - Doğrudan Dayanak: 6698 sayılı KVKK (KVKK m. 9/5 ve Yurt Dışı Aktarım Yönetmeliği m. 10, m. 14/5 ile bağlantılı olarak)
  - Anayasal Yetki Bağı: 6698 sayılı KVKK aracılığıyla çıkarımsal olarak T.C. Anayasası'ndan yetki alır.

### Genel Değerlendirme
Normlar hiyerarşisinin geçişlilik ilkesi uyarınca, doğrudan 6698 sayılı KVKK'ya dayanan yukarıdaki **10 ikincil düzenlemenin tamamı** (3 Yönetmelik, 2 Tebliğ ve 5 Kurul Kararı / İlke Kararı) 6698 sayılı Kanun aracılığıyla T.C. Anayasası'ndan yetki almaktadır.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** İkincil mevzuatların RDFS sınıf hiyerarşisi içindeki türleri, 6698 sayılı KVKK'ya doğrudan dayanma ilişkileri ile Anayasa m. 20, m. 124 ve KVKK m. 10, 11, 12, 13, 16, 22 hükümleri açık mevzuat verisine dayanmaktadır.
- **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Tüm ikincil mevzuatların 6698 sayılı KVKK aracılığıyla Türkiye Cumhuriyeti Anayasası'ndan yetki alması, normlar hiyerarşisi geçişlilik kuralı üzerinden türetilen çıkarımsal hukuki ilişkiye dayanmaktadır.

**Generated Cypher:**
```cypher
MATCH (sec)-[:INSTANCE_OF]->(cls:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: 'SecondaryLegislation'})
MATCH (sec)-[r1:BASED_ON]->(kvkk:Statute {id: 'doc_kvkk'})
OPTIONAL MATCH (sec)-[r2:DERIVES_AUTHORITY_FROM]->(anayasa:Constitution {id: 'doc_anayasa'})
RETURN DISTINCT
       sec.id AS MevzuatId,
       sec.name AS MevzuatAdi,
       cls.label AS MevzuatTuru,
       kvkk.name AS DayanakKanun,
       type(r1) AS RelType,
       coalesce(r1.inferred, false) AS isInferred,
       coalesce(r1.source, 'local') AS source,
       (r2 IS NOT NULL) AS AnayasadanYetkiAlirMi,
       anayasa.name AS Anayasa,
       type(r2) AS YetkiRelType,
       CASE WHEN r2 IS NOT NULL THEN coalesce(r2.inferred, false) ELSE null END AS YetkiIsInferred,
       CASE WHEN r2 IS NOT NULL THEN coalesce(r2.source, 'local') ELSE null END AS YetkiSource,
       r2.rule AS CikarimKurali,
       r2.viaStatute AS AraciKanun
ORDER BY cls.label, sec.name
```

**Grader Rationale:** The chatbot accurately lists all 10 secondary regulations grouped by their RDFS types (3 Yönetmelik, 2 Tebliğ, 5 Kurul/İlke Kararı) from the 10 returned Neo4j rows, correctly identifies that all 10 derive authority inferentially from the Turkish Constitution via KVKK, and explicitly notes both explicit and inferred provenance.

---

### Q11 — Listing (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `PARTIAL`)
**Question:** Anayasa Madde 20 veya KVKK Madde 5 değiştirildiğinde çok adımlı atıf zinciri nedeniyle dolaylı olarak etkilenecek (IMPACTS_IF_AMENDED) tüm kanun ve yönetmelik maddelerini hop uzaklıklarıyla birlikte listele.

**Gold-Standard Answer:** Transitive_Normative_Impact_Rule (IMPACTS_IF_AMENDED, inferred: true, 2–5 hop) uyarınca: Anayasa m. 20 değişirse dolaylı olarak KVKK m. 2, 6, 8, 9, 18, Aydınlatma Tebliği m. 4, Yurt Dışı Aktarım Yönetmeliği m. 10 gibi çok sayıda alt madde (2–4 hop uzaklıkta) etkilenir; KVKK m. 5 değişirse KVKK m. 18 ve Yurt Dışı Aktarım Yönetmeliği m. 10 (2 hop) etkilenir.

**Chatbot Answer (Pruned Schema):**
Anayasa Madde 20 (kişisel verilerin korunmasını isteme hakkı ve kanunilik ilkesi — m. 20/3) veya 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) Madde 5 değiştirildiğinde, çok adımlı normatif atıf ve dayanak zinciri üzerinden geçişli normatif etki kuralı uyarınca dolaylı olarak etkilenecek toplam 8 kanun ve yönetmelik maddesi ilişkisi tespit edilmiştir:

### 1. Anayasa Madde 20 Değiştirildiğinde Dolaylı Olarak Etkilenecek Maddeler

**2 Adım (2 Hop) Uzaklıkta Etkilenen Kanun Maddeleri (6698 Sayılı Kişisel Verilerin Korunması Kanunu):**
* **KVKK Madde 2 (Kapsam):** Kanunun yalnızca gerçek kişilerin kişisel verilerine ve tamamen/kısmen otomatik ya da bir veri kayıt sisteminin parçası olan otomatik olmayan işleme faaliyetlerine uygulanacağını düzenler (m. 2/1).
* **KVKK Madde 6 (Özel Nitelikli Kişisel Veriler):** Özel nitelikli kişisel verilerin işlenme şartlarını düzenleyen kanun maddesidir.
* **KVKK Madde 8 (Yurt İçi Aktarım):** Kişisel verilerin yurt içinde aktarılmasına ilişkin esasları düzenleyen kanun maddesidir.
* **KVKK Madde 9 (Yurt Dışı Aktarım):** Kişisel verilerin yurt dışına aktarılmasını düzenleyen kanun maddesidir.
* **KVKK Madde 18 (Kabahatler ve İdari Para Cezaları):** Aydınlatma (m. 10 -> m. 18/1-a: 5.000–100.000 TL), veri güvenliği (m. 12 -> m. 18/1-b: 15.000–1.000.000 TL), Kurul kararlarını yerine getirmeme (m. 15 -> m. 18/1-c: 25.000–1.000.000 TL), VERBİS kayıt/bildirim (m. 16 -> m. 18/1-ç: 20.000–1.000.000 TL) ve standart sözleşmenin 5 iş günü içinde bildirilmemesi (m. 9/5 -> m. 18/1-d: 50.000–1.000.000 TL) kabahatlerine ilişkin idari para cezalarını ve idare mahkemelerinde dava yolunu (m. 18/3) düzenler.

**3 Adım (3 Hop) Uzaklıkta Etkilenen Yönetmelik Maddesi (Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik):**
* **Yurt Dışı Aktarım Yönetmeliği Madde 10 (Uygun Güvenceler ve Standart Sözleşme):** Yeterlilik kararı bulunmadığında başvurulacak uygun güvenceleri (anlaşma, bağlayıcı şirket kuralları, standart sözleşme, yazılı taahhütname) düzenler; Yönetmelik m. 3 uyarınca 6698 sayılı KVKK m. 9/11 ve m. 22/1-e ile Anayasa m. 20/3 ve m. 124'e dayanır.

---

### 2. KVKK Madde 5 Değiştirildiğinde Dolaylı Olarak Etkilenecek Maddeler

**2 Adım (2 Hop) Uzaklıkta Etkilenen Kanun ve Yönetmelik Maddeleri:**
* **KVKK Madde 18 (Kabahatler ve İdari Para Cezaları — 6698 Sayılı Kanun):** Yukarıda belirtilen idari para cezası bentlerini (m. 18/1-a, b, c, ç, d) ve idari yargı yolunu (m. 18/3) düzenler.
* **Yurt Dışı Aktarım Yönetmeliği Madde 10 (Uygun Güvenceler ve Standart Sözleşme — Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik):** Uygun güvenceleri (m. 10) ve imzalanan standart sözleşmenin 5 iş günü içinde Kuruma bildirilmesi yükümlülüğünü (Yönetmelik m. 14/5 & KVKK m. 9/5; ihlalinde KVKK m. 18/1-d yaptırımı) düzenler.

**Veri Kaynağı / Dayanak Niteliği:**
* **Açık Mevzuat Verisi (Explicit):** İlgili kanun ve yönetmelik maddelerinin adları, madde numaraları, konu başlıkları, ait oldukları mevzuat metinleri ve hidrate edilmiş hüküm özetleri.
* **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Anayasa Madde 20 ve KVKK Madde 5 değişikliklerinin çok adımlı atıf/dayanak zinciri boyunca diğer kanun ve yönetmelik maddelerine olan 2 ve 3 adım uzaklıktaki dolaylı etkileri (geçişli normatif etki kuralı).

**Generated Cypher:**
```cypher
MATCH (src:Article)-[r:IMPACTS_IF_AMENDED]->(target:Article)-[:PART_OF]->(doc)
WHERE src.id IN ['art_anayasa_20', 'art_kvkk_5']
  AND (doc:Statute OR doc:Regulation)
RETURN src.id AS SourceArticleId,
       src.name AS SourceArticleName,
       target.id AS ImpactedArticleId,
       target.name AS ImpactedArticleName,
       target.articleNo AS ArticleNo,
       target.topic AS Topic,
       doc.name AS DocumentName,
       labels(doc) AS DocumentLabels,
       r.hopDistance AS HopDistance,
       r.rule AS Rule,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source
ORDER BY src.id, r.hopDistance, target.id
```

**Grader Rationale:** The answer accurately retrieves 8 rows covering KVKK m. 2, 6, 8, 9, 18 and Yurt Dışı Aktarım Yönetmeliği m. 10 with exact hop distances and EXPLICIT + INFERRED provenance. However, due to filtering for only :Statute or :Regulation in the Cypher query, it omits Aydınlatma Tebliği m. 4, which is a required fact in the gold standard.

---

### Q12 — Listing (`EXPLICIT` | Verdict: `CORRECT`)
**Question:** Grafımızda tanımlı tüm özel nitelikli kişisel veri kategorilerini (SpecialCategoryData) ve 7499 sayılı 2024 Reform Kanunu'nun değiştirdiği KVKK maddelerini listele.

**Gold-Standard Answer:** 4 özel nitelikli kişisel veri kategorisi vardır: Biyometrik Veri (Parmak İzi, Yüz Tanıma), Sağlık Verisi (Tıbbi Teşhis, Reçete, Hasta Kaydı), Genetik Veri (DNA Profili, Kalıtsal Tarama) ve Ceza Mahkumiyeti ve Güvenlik Tedbirleri Verisi (Adli Sicil). 7499 sayılı Reform Kanunu (2024) 6698 sayılı KVKK'nın Madde 6, Madde 9 ve Madde 18 hükümlerini değiştirmiştir (AMENDS, explicit).

**Chatbot Answer (Pruned Schema):**
Mevcut kayıtlar ve mevzuat hükümleri doğrultusunda tanımlı özel nitelikli kişisel veri kategorileri ile 7499 sayılı Kanun kapsamında değiştirilen KVKK maddeleri aşağıda listelenmektedir:

### 1. Tanımlı Özel Nitelikli Kişisel Veri Kategorileri
Sorgu sonuçlarına göre veri modelinde kayıtlı bulunan 4 özel nitelikli kişisel veri kategorisi şunlardır:
- **Biyometrik Veri (Parmak İzi, Yüz Tanıma)** — *Nitelik:* Özel Nitelikli
- **Sağlık Verisi (Tıbbi Teşhis, Reçete, Hasta Kaydı)** — *Nitelik:* Özel Nitelikli
- **Genetik Veri (DNA Profili, Kalıtsal Tarama)** — *Nitelik:* Özel Nitelikli
- **Ceza Mahkumiyeti ve Güvenlik Tedbirleri Verisi (Adli Sicil)** — *Nitelik:* Özel Nitelikli

*(Not: KVKK Madde 6/1 hükmü uyarınca kanun metninde ırk, etnik köken, siyasi düşünce, din ve cinsel hayat verileri de özel nitelikli kişisel veriler arasında sayılmaktadır; yukarıdaki 4 kategori ise sistemde doğrudan tanımlanmış veri kategorilerini ifade etmektedir.)*

---

### 2. 7499 Sayılı Kanun (2024 Reformu) ile Değiştirilen KVKK Maddeleri
7499 sayılı Kanun tarafından değiştirildiği tespit edilen 3 KVKK maddesi şunlardır:
1. **KVKK Madde 6 — Özel Nitelikli Kişisel Veriler:** 2024 (7499 sayılı Kanun) değişikliği sonrasında m. 6/3 ile özel nitelikli verilerin işlenebileceği sınırlı şartlar (açık rıza, kanunlarda açıkça öngörülme, fiili imkansızlık, alenileştirme, hakkın tesisi/korunması, sır saklama yükümlülüğü altındaki kişilerce yürütülen kamu sağlığı ve tıbbi teşhis/tedavi faaliyetleri, istihdam/SGK/iş güvenliği yükümlülükleri) düzenlenmiş; m. 6/4 uyarınca Kurul tarafından belirlenen yeterli ek güvenlik önlemlerinin alınması zorunlu tutulmuştur (Kurul Kararı 2018/10).
2. **KVKK Madde 9 — Yurt Dışı Aktarım:** Yurt dışına veri aktarımı rejimini düzenlemektedir. Bağlantılı düzenlemeler (Yurt Dışı Aktarım Yönetmeliği m. 10, m. 14/5 ve KVKK m. 18/1-d) çerçevesinde, yeterlilik kararı bulunmayan hallerde uygun güvenceler kapsamında imzalanan standart sözleşmenin 5 iş günü içinde Kuruma bildirilmesi (m. 9/5) ve Yönetmelik dayanağı (m. 9/11) bu madde kapsamında yer almaktadır.
3. **KVKK Madde 18 — Kabahatler ve İdari Para Cezaları:** 2024 (7499 sayılı Kanun) düzenlemesiyle m. 18/1-d bendi kapsamında standart sözleşmenin 5 iş günü içinde Kuruma bildirilmemesi (m. 9/5 ihlali) için 50.000 TL – 1.000.000 TL aralığında idari para cezası (kanun taban tutarı) öngörülmüş; m. 18/3 ile de Kurul tarafından verilen idari para cezalarına karşı İdare Mahkemelerinde dava açılabileceği hükme bağlanmıştır.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Yanıttaki tüm özel nitelikli veri kategorileri, 7499 sayılı Kanun'un değiştirdiği KVKK maddeleri ve ilişkili kanun hükümleri doğrudan açık mevzuat ve alan verilerine dayanmaktadır.

**Generated Cypher:**
```cypher
MATCH (d:SpecialCategoryData)
RETURN 'SpecialCategoryData' AS Category,
       d.id AS ItemId,
       d.name AS ItemName,
       d.sensitivity AS Details,
       null AS RelType,
       false AS isInferred,
       coalesce(d.source, 'local') AS source
UNION
MATCH (am:AmendmentLaw {id: 'doc_kanun_7499'})-[r:AMENDS]->(art:Article)-[:PART_OF]->(s:Statute {id: 'doc_kvkk'})
RETURN 'AmendedKVKKArticle' AS Category,
       art.id AS ItemId,
       art.name AS ItemName,
       coalesce(toString(art.articleNo), '') + ' - ' + coalesce(art.topic, '') AS Details,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source
```

**Grader Rationale:** The Cypher query accurately retrieved all 7 expected records (4 SpecialCategoryData categories and 3 KVKK articles amended by Law No. 7499), and the answer covers every item in the checklist while explicitly noting the EXPLICIT provenance.

---

### Q13 — Comparison (`EXPLICIT + INFERRED (inferred: true)` | Verdict: `CORRECT`)
**Question:** Sekiz kurumsal/kamusal veri işleme sürecinin tamamını tabi oldukları yükümlülük sayısı, yerine getirdikleri kontrol sayısı ve maruz kaldıkları yaptırım riski sayısı açısından karşılaştır; hangi süreçler tam uyumlu (sıfır yaptırım riski) kontrol grubudur?

**Gold-Standard Answer:** 8 süreç karşılaştırıldığında: İK Bordro ve SGK Yasal Bildirim Süreci (özel sektör, 4/4 yükümlülük yerine getirildi) ile Belediye Vatandaş Çağrı Merkezi ve Başvuru Sistemi (kamu kurumu, 4/4 yükümlülük yerine getirildi) 0 yaptırım riski ile tam uyumlu kontrol gruplarıdır. En yüksek riskli süreçler Genetik Test Laboratuvarı (7 zorunlu yükümlülük, 1 yerine getirilen, 4 yaptırım riski + artırımlı TCK 135/2), Parmak İzi Takibi (6 zorunlu, 1 yerine getirilen, 3 yaptırım + artırımlı TCK 135/2), Fintek e-KYC (7 zorunlu, 4 yerine getirilen, 3 yaptırım + artırımlı TCK 135/2), E-Ticaret (5 zorunlu, 2 yerine getirilen, 3 idari yaptırım), Hastane (6 zorunlu, 4 yerine getirilen, 3 yaptırım + artırımlı) ve İşe Alım Adli Sicil (6 zorunlu, 3 yerine getirilen, 2 yaptırım + artırımlı) süreçleridir.

**Chatbot Answer (Pruned Schema):**
6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) uyum analizi kapsamında incelenen sekiz kurumsal ve kamusal veri işleme sürecinin yükümlülük sayısı, yerine getirilen kontrol sayısı ve maruz kalınan yaptırım riski sayısı bakımından karşılaştırması aşağıda sunulmaktadır.

### 1. Tam Uyumlu Kontrol Grubu (Sıfır Yaptırım Riski)
İncelenen sekiz süreç arasında tabi olduğu tüm yükümlülükleri eksiksiz yerine getiren ve **sıfır (0) yaptırım riski** taşıyan **iki tam uyumlu kontrol grubu** süreci bulunmaktadır:
1. **İK Bordro ve SGK Yasal Bildirim Süreci** (İnsan Kaynakları / Özel Şirket / Yurt dışı aktarım: Yok): **4** yükümlülüğe tabi olup **4** kontrolün tamamını yerine getirmiştir; yaptırım riski **0**'dır.
2. **Belediye Vatandaş Çağrı Merkezi ve Başvuru Sistemi** (Kamu Hizmeti / Kamu Kurumu / Yurt dışı aktarım: Yok): **4** yükümlülüğe tabi olup **4** kontrolün tamamını yerine getirmiştir; yaptırım riski **0**'dır.

### 2. Yaptırım Riski Taşıyan Süreçlerin Karşılaştırması
Kalan altı süreçte ise tabi olunan yükümlülüklerin tamamı karşılanamadığı için **2 ila 4** arasında değişen yaptırım riskleri tespit edilmiştir (düşük riskten yüksek riske ve yükümlülük yoğunluğuna göre):

3. **İşe Alım Adli Sicil ve Referans Tarama Süreci** (İnsan Kaynakları / Özel Şirket / Yurt dışı aktarım: Yok): **6** yükümlülüğe karşılık **3** kontrol yerine getirilmiş (%50 uyum), **2** yaptırım riski oluşmuştur.
4. **Hastane Hasta Kayıt ve Tedavi Süreci** (Sağlık / Sağlık Kuruluşu / Yurt dışı aktarım: Yok): **6** yükümlülüğe karşılık **4** kontrol yerine getirilmiş, **3** yaptırım riski oluşmuştur.
5. **Parmak İziyle Personel Giriş-Çıkış Takibi** (İnsan Kaynakları / Özel Şirket / Yurt dışı aktarım: Yok): **6** yükümlülüğe karşılık yalnızca **1** kontrol yerine getirilmiş (5 yükümlülük eksik), **3** yaptırım riski oluşmuştur.
6. **E-Ticaret Müşteri Kayıt ve Bulut CRM Süreci** (E-Ticaret / Özel Şirket / Yurt dışı aktarım: Var): **5** yükümlülüğe karşılık **2** kontrol yerine getirilmiş, **3** yaptırım riski oluşmuştur.
7. **Fintek Uzaktan Kimlik Doğrulama (e-KYC / Yüz Tanıma) Süreci** (Finans / Fintek / Özel Şirket / Yurt dışı aktarım: Var): **7** yükümlülüğe karşılık **4** kontrol yerine getirilmiş, **4** yaptırım riski oluşmuştur.
8. **Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı** (Sağlık / Biyoteknoloji / Özel Laboratuvar / Yurt dışı aktarım: Var): **7** yükümlülüğe karşılık yalnızca **1** kontrol yerine getirilmiş (6 yükümlülük eksik), **4** yaptırım riski ile en kırılgan uyum profilini sergilemiştir.

### 3. Karşılaştırmalı Hukuki Değerlendirme ve İlgili Mevzuat Çerçevesi
- **Yük ve Kontrol Açığı İlişkisi:** Tam uyumlu iki süreç 4'er yükümlülüğün tamamını kapatırken, özellikle özel nitelikli kişisel verilerin (sağlık, genetik, biyometrik, ceza mahkûmiyeti) ve/veya yurt dışı veri aktarımının bulunduğu süreçlerde yükümlülük sayısı **5–7** bandına çıkmakta; yerine getirilen kontrol sayısındaki düşüklük (örneğin Parmak İzi ve Genetik Laboratuvar süreçlerinde yalnızca 1'er kontrol) yaptırım riskini artırmaktadır.
- **Yurt Dışı Aktarım Etkisi:** Yurt dışına aktarım içeren her üç süreç de (E-Ticaret Bulut CRM, Fintek e-KYC ve Genetik Laboratuvar) yaptırım riski taşımakta ve en yüksek risk grubu (4 yaptırım riski) tamamen yurt dışı aktarım ile özel nitelikli/biyometrik-genetik veri işleyen son iki süreçte yoğunlaşmaktadır. 7499 sayılı 2024 Reform Kanunu ve **Kurul Kararı 2024/959** uyarınca Standart Sözleşme/BCR mekanizmalarının ve 5 iş günü bildirim yükümlülüğünün ihlali, **KVKK m. 18/1-d** kapsamında veri sorumlusu ve veri işleyene **50.000–1.000.000 TL** taban idari para cezası riski doğurmaktadır.
- **Kurul İlke Kararları ve İdari/Cezai Yaptırım Dayanakları:** Eksik kontroller kapsamında; özel nitelikli verilerde şifreleme, iki faktörlü doğrulama ve yetki matrisi öngören **Kurul Kararı 2018/10**, yetkisiz erişimi önleyici tedbirlere ilişkin **Kurul İlke Kararı 2018/119**, 72 saatlik ihlal bildirimine ilişkin **Kurul Kararı 2019/10** ve biyometrik mesai takibinde ölçülülüğü düzenleyen **Kurul Kararı 2020/167** temel referanslardır. Bu yükümlülüklerin ihlali hâlinde **KVKK m. 18/1-a** (aydınlatma), **KVKK m. 18/1-b** (veri güvenliği: 15.000–1.000.000 TL taban), **KVKK m. 18/1-c** (Kurul kararı: 25.000–1.000.000 TL taban) ve **KVKK m. 18/1-ç** (VERBİS: 20.000–1.000.000 TL taban; kamu kurumları için m. 18/3 disiplin hükümleri) kapsamındaki idari para cezalarının (her yıl yeniden değerlemeye tabi) yanı sıra, **TCK m. 135** (verileri hukuka aykırı kaydetme; özel nitelikli verilerde m. 135/2 gereği 1,5–4,5 yıl hapis) ve KVKK m. 17/2 atfıyla **TCK m. 138** (verileri yok etmeme) uyarınca gerçek kişiler bakımından ceza sorumluluğu gündeme gelebilmektedir.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Süreçlerin nitelikleri, yerine getirilen uyum kontrolleri ile bağlantılı KVKK/TCK hükümleri ve Kişisel Verileri Koruma Kurulu kararları.
- **Çıkarımsal Hukuki Kural (Inferred — `inferred: true`):** Süreçlerin tabi olduğu yükümlülüklerin ve yerine getirilmeyen kontrollere bağlı maruz kalınan yaptırım risklerinin türetilmesi.

**Generated Cypher:**
```cypher
MATCH (a:ProcessingActivity)
OPTIONAL MATCH (a)-[r1:MUST_COMPLY_WITH]->(ob1)
WITH a,
     count(DISTINCT ob1) AS obligationCount,
     collect(DISTINCT CASE WHEN r1 IS NOT NULL THEN {RelType: type(r1), isInferred: coalesce(r1.inferred, false), source: coalesce(r1.source, 'local')} END) AS obProv
OPTIONAL MATCH (a)-[r2:FULFILLS]->(ob2)
WITH a, obligationCount, obProv,
     count(DISTINCT ob2) AS fulfilledControlCount,
     collect(DISTINCT CASE WHEN r2 IS NOT NULL THEN {RelType: type(r2), isInferred: coalesce(r2.inferred, false), source: coalesce(r2.source, 'local')} END) AS fulProv
OPTIONAL MATCH (a)-[r3:EXPOSED_TO_SANCTION]->(s)
WITH a, obligationCount, fulfilledControlCount, obProv, fulProv,
     count(DISTINCT s) AS sanctionRiskCount,
     collect(DISTINCT CASE WHEN r3 IS NOT NULL THEN {RelType: type(r3), isInferred: coalesce(r3.inferred, false), source: coalesce(r3.source, 'local')} END) AS sancProv
RETURN a.id AS activityId,
       a.name AS activityName,
       a.sector AS sector,
       a.controllerType AS controllerType,
       a.crossBorderTransfer AS crossBorderTransfer,
       obligationCount,
       fulfilledControlCount,
       sanctionRiskCount,
       (sanctionRiskCount = 0) AS isFullyCompliantControlGroup,
       obProv + fulProv + sancProv AS provenanceMetadata
ORDER BY sanctionRiskCount ASC, obligationCount DESC, a.id ASC
```

**Grader Rationale:** The chatbot executes a valid Cypher aggregation across all 8 ProcessingActivity nodes, accurately identifies the two zero-risk control groups (İK Bordro and Belediye) along with the obligation, control, and sanction risk counts for all eight processes, covers the relevant KVKK Art. 18 and TCK Art. 135/2 legal consequences, and explicitly reports both EXPLICIT and INFERRED provenance.

---

### Q14 — Comparison (`EXPLICIT` | Verdict: `CORRECT`)
**Question:** KVKK Madde 18'deki idari para cezası bentleri (a, b/c/ç, d) ile TCK m. 135, 136 ve 138 hapis cezalarını tutar/süre aralıkları ve bunları vermeye yetkili merciler bakımından karşılaştır.

**Gold-Standard Answer:** KVKK m. 18 idari para cezaları KVKK Kurulu tarafından verilir (itiraz 2024 sonrası İdare Mahkemesi): m. 18/1-a Aydınlatma 5.000–100.000 TL; m. 18/1-b,c,ç Veri Güvenliği/Kurul Kararı/VERBİS 15.000–1.000.000 TL (tabanlar 15k/25k/20k); m. 18/1-d Standart Sözleşme 5 iş günü bildirimi (2024) 50.000–1.000.000 TL. TCK hapis cezaları Türk Ceza Mahkemelerince verilir: TCK m. 135 1–3 yıl (özel nitelikli veride +%50 -> 1,5–4,5 yıl), TCK m. 136 2–4 yıl, TCK m. 138 1–2 yıl. Tüzel kişiler için TCK m. 140 güvenlik tedbiri uygulanır.

**Chatbot Answer (Pruned Schema):**
6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) m. 18 kapsamındaki idari para cezaları ile 5237 sayılı Türk Ceza Kanunu (TCK) m. 135, 136 ve 138 kapsamındaki hapis cezaları; yaptırım türü, tutar/süre aralıkları, muhatapları ve yetkili merciler bakımından aşağıdaki şekilde karşılaştırılmaktadır:

### 1. Yaptırım Tutarları ve Süre Aralıkları Bakımından Karşılaştırma

**A. KVKK Madde 18 İdari Para Cezaları (Kanun Taban Tutarları)**
KVKK m. 18/1 uyarınca öngörülen aşağıdaki tutarlar kanuni temel/taban tutarlar olup her yıl yeniden değerleme oranına tabidir:
- **KVKK m. 18/1-a (Aydınlatma Yükümlülüğü İhlali – m. 10):** **5.000 TL – 100.000 TL**
- **KVKK m. 18/1-b (Veri Güvenliği Yükümlülüğü İhlali – m. 12):** **15.000 TL – 1.000.000 TL**
- **KVKK m. 18/1-ç (VERBİS Kayıt ve Bildirim Yükümlülüğü İhlali – m. 16):** **20.000 TL – 1.000.000 TL**
- **KVKK m. 18/1-c (Kurul Kararlarını Yerine Getirmeme – m. 15):** **25.000 TL – 1.000.000 TL**
- **KVKK m. 18/1-d (Standart Sözleşmenin 5 İş Günü İçinde Bildirilmemesi – m. 9/5, 7499 sayılı 2024 Reform Kanunu):** **50.000 TL – 1.000.000 TL** (Bu bent kapsamında hem veri sorumlusu hem de veri işleyen hakkında idari para cezası uygulanabilir.)
- **Kamu Kurumları İstisnası (m. 18/3):** Kamu kurum ve kuruluşları için idari para cezası yerine disiplin hükümleri uygulanır.

**B. TCK Madde 135, 136 ve 138 Hapis Cezaları (Süre Aralıkları ve Artırım Halleri)**
- **TCK m. 135 (Verileri Hukuka Aykırı Kaydetme):**
  - *Temel hal (m. 135/1):* **1 yıldan 3 yıla kadar hapis**.
  - *Özel nitelikli kişisel veriler (m. 135/2):* Siyasi/dini görüş, ırk, sağlık, biyometrik vb. özel nitelikli verilerin hukuka aykırı kaydında ceza yarı oranında (%50) artırılır (**1,5 – 4,5 yıl hapis**).
- **TCK m. 136 (Verileri Hukuka Aykırı Verme, Yayma veya Ele Geçirme):**
  - *Temel hal (m. 136/1):* **2 yıldan 4 yıla kadar hapis**.
- **TCK m. 138 (Verileri Yok Etmeme – KVKK m. 17/2 Atfı):**
  - *Temel hal (m. 138/1):* Kanunun belirlediği süreler geçmesine rağmen verileri sistem içinde yok etmeme halinde **1 yıldan 2 yıla kadar hapis**.
  - *CMK kapsamındaki veriler (m. 138/2):* Ceza Muhakemesi Kanunu uyarınca ortadan kaldırılması gereken veriler söz konusuysa ceza **bir kat artırılır**.
- **Nitelikli Haller ve Ceza Sorumluluğunun Şahsiliği:**
  - *TCK m. 137:* Suçun kamu görevlisinin yetkisini kötüye kullanması veya belirli meslek/sanat kolaylığıyla işlenmesi halinde (TCK m. 135 ve m. 136 bakımından) ceza yarı oranında (%50) artırılır.
  - *Gerçek Kişi – Tüzel Kişi Ayrımı:* Ceza yargılamasında şirket tüzel kişiliği değil, sorumlu gerçek kişiler yargılanır. TCK m. 135–138 suçlarının tüzel kişi yararına işlenmesi halinde tüzel kişiye hapis cezası verilmez; TCK m. 140 ve m. 60 uyarınca iznin iptali ve müsadere gibi güvenlik tedbirleri uygulanır.

### 2. Yetkili Merciler ve Yargı/İtiraz Yolu Bakımından Karşılaştırma

- **KVKK m. 18 İdari Para Cezaları:**
  - *Cezayı Vermeye Yetkili Merci:* **Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK)**.
  - *İtiraz ve Yargı Denetimi Mercii:* 7499 sayılı Kanun ile 2024 sonrası getirilen düzenleme (KVKK m. 18/3) uyarınca Kurulca verilen idari para cezalarına karşı **İdare Mahkemelerinde** dava açılabilir.
- **TCK m. 135, 136 ve 138 Hapis Cezaları:**
  - *Soruşturma Usulü:* TCK m. 139 gereğince bu suçlar **resen soruşturulur**.
  - *Yargılamaya ve Cezayı/Güvenlik Tedbirini Vermeye Yetkili Merci:* **Türk Ceza Mahkemeleri** (Tüzel kişiler hakkında TCK m. 140 ve m. 60 kapsamında uygulanan güvenlik tedbirleri de ceza mahkemesince karara bağlanır).

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** Bu yanıt, doğrudan açık mevzuat ve yaptırım-merci eşleştirmelerine dayanmaktadır.

**Generated Cypher:**
```cypher
MATCH (s)
WHERE (s:AdministrativeFine AND s.id IN ['sanc_idari_aydinlatma', 'sanc_idari_guvenlik_verbis', 'sanc_idari_standart_sozlesme'])
   OR (s:CriminalPenalty AND s.id IN ['sanc_tck_135', 'sanc_tck_136', 'sanc_tck_138'])
OPTIONAL MATCH (auth)-[r:IMPOSES|ADJUDICATES]->(s)
RETURN
  CASE WHEN s:AdministrativeFine THEN 'İdari Para Cezası (KVKK m. 18)' ELSE 'Hapis Cezası (TCK)' END AS SanctionType,
  s.id AS SanctionId,
  s.name AS SanctionName,
  s.minFineTRY AS minFineTRY,
  s.maxFineTRY AS maxFineTRY,
  s.subClauseFloors AS subClauseFloors,
  s.minPrisonYears AS minPrisonYears,
  s.maxPrisonYears AS maxPrisonYears,
  s.aggravatedIncreasePercent AS aggravatedIncreasePercent,
  s.note AS note,
  auth.id AS AuthorityId,
  auth.name AS AuthorityName,
  labels(auth) AS AuthorityLabels,
  type(r) AS RelType,
  coalesce(r.inferred, false) AS isInferred,
  coalesce(r.source, 'local') AS source
ORDER BY SanctionType, SanctionId, RelType
```

**Grader Rationale:** The chatbot answer accurately covers all KVKK Art. 18 administrative fine brackets, TCK Arts. 135, 136, and 138 imprisonment ranges (including aggravated circumstances and TCK Art. 140 security measures), and the competent/appeal authorities, while returning 7 valid explicit Neo4j rows.

---

### Q15 — Comparison (`EXPLICIT + WIKIDATA (source: "wikidata")` | Verdict: `CORRECT`)
**Question:** 6698 sayılı KVKK, 7499 sayılı 2024 Reform Kanunu ve AB GDPR'ı hem hukuki uyum bağlantıları hem de Wikidata'daki yayım/yürürlük tarihleri ile yetki alanları bakımından karşılaştır.

**Gold-Standard Answer:** Açık mevzuat bağlantıları: 6698 sayılı KVKK (2016) başlangıçta AB 95/46/EC Direktifi ve Avrupa Konseyi 108 Sayılı Sözleşmesi ile uyumlu hazırlanmıştır; 7499 sayılı 2024 Reform Kanunu ise KVKK m. 6, 9 ve 18'i değiştirerek AB GDPR (özellikle GDPR m. 46 uygun güvenceler / standart sözleşme) ile uyumlaştırmıştır. Wikidata verilerine göre: 6698 KVKK (Q12808674) 2016-04-07 yayım tarihli olup Türkiye (Q43) yetki alanındadır; AB GDPR (Q1172506) ise 2016-05-04 yayım ve 2018-05-25 yürürlük tarihli olup Avrupa Ekonomik Alanı (Q8932) yetki alanına uygulanır. (Explicit + Wikidata).

**Chatbot Answer (Pruned Schema):**
6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK), 7499 sayılı Kanun (2024 KVKK Reform Kanunu / 8. Yargı Paketi) ve Avrupa Birliği Genel Veri Koruma Tüzüğü (GDPR — (AB) 2016/679), hem yerel mevzuattaki hukuki uyum/değişiklik bağlantıları hem de **Wikidata** harici bilgi tabanından alınan yayım/yürürlük tarihleri ve yetki alanı verileri bakımından aşağıda karşılaştırılmaktadır.

### 1. Hukuki Uyum ve Değişiklik Bağlantıları
- **6698 Sayılı KVKK (2016):** Türk hukukunda kişisel verilerin korunmasına ilişkin temel kanun olan 6698 sayılı KVKK, ilk halinde **Avrupa Konseyi 108 Sayılı Veri Koruma Sözleşmesi** ve **Avrupa Birliği 95/46/EC Sayılı Veri Koruma Direktifi** ile uyumlu olarak düzenlenmiştir. Kanun, 2024 yılında **7499 sayılı Kanun** ile değişikliğe uğramıştır.
- **7499 Sayılı Kanun (2024):** 6698 sayılı KVKK'yı ve özellikle **KVKK Madde 6**, **KVKK Madde 9** ve **KVKK Madde 18** hükümlerini değiştirmiştir. 7499 sayılı Kanun, belge düzeyinde doğrudan **AB GDPR ((AB) 2016/679)** ile uyumludur.
- **AB GDPR ((AB) 2016/679) ve Madde Düzeyinde Uyum:** AB GDPR, 7499 sayılı Kanun ile doğrudan hukuki uyum bağlantısına sahiptir. Madde düzeyinde ise **KVKK Madde 9** ile **GDPR Madde 46** birbirleriyle doğrudan uyumludur:
  - **GDPR Madde 46**, yeterlilik kararı bulunmadığı hallerde Standart Sözleşme Maddeleri (SCC), Bağlayıcı Şirket Kuralları (BCR) ve davranış kuralları gibi uygun güvencelerle uluslararası veri aktarımını düzenlemekte olup 2024 tarihli KVKK Madde 9 reformunun temel modelini oluşturmaktadır.
  - Bu kapsamda **Yurt Dışı Aktarım Yönetmeliği Madde 10** uygun güvenceleri (anlaşma, BCR, Standart Sözleşme, yazılı taahhütname) düzenlemekte; **Yönetmelik Madde 14/5** ve **KVKK Madde 9/5** ise imzalanan Standart Sözleşmenin **5 iş günü** içinde Kuruma bildirilmesini zorunlu kılmaktadır (bildirim ihlali **KVKK Madde 18/1-d** uyarınca 50.000 TL – 1.000.000 TL kanun taban aralığında idari para cezasına tabidir).
  - Ayrıca 7499 sayılı Kanun ile değiştirilen **KVKK Madde 18/3** uyarınca Kurulca verilen idari para cezalarına karşı İdare Mahkemelerinde dava açılabilmektedir.

### 2. Wikidata Verileri: Yayım/Yürürlük Tarihleri ve Yetki Alanları
**Wikidata** harici bilgi tabanından alınan verilere göre üç düzenlemenin meta verileri şu şekildedir:

- **6698 Sayılı KVKK (Wikidata QID: `Q12808674`):**
  - **Wikidata Etiketi ve Niteliği:** İngilizce etiketi *"Law on the Protection of Personal Data"*, türü *"statute"* olarak kayıtlıdır.
  - **Yayım / Yürürlük Tarihi:** Wikidata'da yayım tarihi **7 Nisan 2016 (`2016-04-07`)** olarak yer almaktadır; Wikidata kaydında ayrı bir yürürlük tarihi bilgisi bulunmamaktadır.
  - **Yetki Alanı:** Wikidata'daki yetki alanı bağlantısına göre **Türkiye (`Q43`)** yargı yetkisi alanında uygulanmaktadır. (Uyumlu olduğu uluslararası belgelerin Wikidata kimlikleri ise 108 Sayılı Sözleşme için `Q2996334` ve 95/46/EC Direktifi için `Q911488`'dir.)

- **7499 Sayılı Kanun (2024):**
  - **Yayım / Yürürlük Tarihi ve Yetki Alanı:** Yerel mevzuat kayıtlarında yılı **2024** olarak yer almakla birlikte, **Wikidata** harici bilgi tabanında bu kanunla eşleştirilmiş bir Wikidata kaydı (QID), yayım/yürürlük tarihi veya Wikidata yetki alanı bağlantısı bulunmamaktadır.

- **AB GDPR ((AB) 2016/679 — Wikidata QID: `Q1172506`):**
  - **Wikidata Etiketi ve Niteliği:** İngilizce etiketi *"General Data Protection Regulation"*, kısa adı *"GDPR"*, türü *"regulation of the European Union"* ve *"cyber-security regulation"* olarak kayıtlıdır.
  - **Yayım / Yürürlük Tarihi:** Wikidata'da yayım tarihi **4 Mayıs 2016 (`2016-05-04`)**, yürürlük tarihi ise **25 Mayıs 2018 (`2018-05-25`)** olarak kayıtlıdır.
  - **Yetki Alanı:** Wikidata'daki yetki alanı bağlantısına göre **Avrupa Ekonomik Alanı (`Q8932`)** yargı yetkisi alanında uygulanmaktadır.

### 3. Karşılaştırmalı Değerlendirme
Wikidata tarihlerine göre 6698 sayılı KVKK (`2016-04-07`), GDPR'ın yayımından (`2016-05-04`) yaklaşık bir ay önce yayımlanmış olması nedeniyle ilk metninde GDPR öncesindeki 95/46/EC Direktifi ve 108 Sayılı Sözleşme ile uyumlu olarak Türkiye yetki alanı (`Q43`) için kurgulanmıştır. GDPR ise `2018-05-25` tarihinde Avrupa Ekonomik Alanı'nda (`Q8932`) yürürlüğe girmiştir. 2024 yılında kabul edilen 7499 sayılı Reform Kanunu ise KVKK'nın 6, 9 ve 18. maddelerini değiştirerek (özellikle yurt dışı aktarımda KVKK m. 9 ile GDPR m. 46 arasında doğrudan uyum kurarak) Türk veri koruma hukukunu GDPR standartlarına yaklaştırmıştır.

**Veri Kaynağı / Dayanak Niteliği:**
- **Açık Mevzuat Verisi (Explicit):** 6698 sayılı KVKK, 7499 sayılı Kanun ve AB GDPR arasındaki değişiklik (`m. 6, m. 9, m. 18`) ve hukuki uyum ilişkileri ile KVKK m. 9/5, m. 18/1-d, m. 18/3, GDPR m. 46 ve Yurt Dışı Aktarım Yönetmeliği m. 10, m. 14/5 hükümleri.
- **Wikidata Harici Bilgi Tabanı (`source: "wikidata"`):** 6698 sayılı KVKK (`Q12808674`) ve AB GDPR'a (`Q1172506`) ait yayım/yürürlük tarihleri, İngilizce etiket/tür nitelikleri ve yetki alanı bağlantıları (Türkiye — `Q43`; Avrupa Ekonomik Alanı — `Q8932`).

**Generated Cypher:**
```cypher
MATCH (n)
WHERE (n:Statute OR n:AmendmentLaw OR n:InternationalInstrument)
  AND n.id IN ['doc_kvkk', 'doc_kanun_7499', 'doc_gdpr']
OPTIONAL MATCH (n)-[r:HARMONIZED_WITH|AMENDS|WD_APPLIES_TO_JURISDICTION]-(target)
RETURN n.id AS DocId,
       n.name AS DocName,
       n.year AS Year,
       n.lawNo AS LawNo,
       n.wikidata_id AS wikidataId,
       n.wd_label_en AS wdLabelEn,
       n.wd_inception AS wdInception,
       n.wd_publication_date AS wdPublicationDate,
       n.wd_effective_date AS wdEffectiveDate,
       n.wd_official_website AS wdOfficialWebsite,
       n.wd_short_names AS wdShortNames,
       n.wd_instance_of AS wdInstanceOf,
       n.name AS SourceNode,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source,
       target.id AS TargetId,
       target.name AS TargetName,
       target.wikidata_id AS TargetWikidataId
UNION
MATCH (n)<-[:PART_OF]-(a:Article)-[r:HARMONIZED_WITH]-(target)
WHERE (n:Statute OR n:AmendmentLaw OR n:InternationalInstrument)
  AND n.id IN ['doc_kvkk', 'doc_kanun_7499', 'doc_gdpr']
RETURN n.id AS DocId,
       n.name AS DocName,
       n.year AS Year,
       n.lawNo AS LawNo,
       n.wikidata_id AS wikidataId,
       n.wd_label_en AS wdLabelEn,
       n.wd_inception AS wdInception,
       n.wd_publication_date AS wdPublicationDate,
       n.wd_effective_date AS wdEffectiveDate,
       n.wd_official_website AS wdOfficialWebsite,
       n.wd_short_names AS wdShortNames,
       n.wd_instance_of AS wdInstanceOf,
       a.name AS SourceNode,
       type(r) AS RelType,
       coalesce(r.inferred, false) AS isInferred,
       coalesce(r.source, 'local') AS source,
       target.id AS TargetId,
       target.name AS TargetName,
       target.wikidata_id AS TargetWikidataId
```

**Grader Rationale:** The chatbot answer accurately covers all required legal harmonization links (95/46/EC, Convention 108, Law No. 7499 amending Articles 6, 9, 18, and GDPR Article 46), all Wikidata dates and jurisdictions (KVKK Q12808674 on 2016-04-07 in Q43; GDPR Q1172506 published 2016-05-04, effective 2018-05-25 in Q8932), and explicitly cites both explicit statute data and Wikidata provenance based on 13 returned rows.

---

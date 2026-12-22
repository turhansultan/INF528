#!/usr/bin/env python3
"""
INF 528 - Final Project - Task 5 (Part B): Dynamic Question-Aware Schema Pruner
Decomposes the full scaled KVKK Knowledge Graph schema into 9 focused domain/ontology
modules and dynamically injects ONLY the schema elements relevant to each user question.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

SCHEMA_HEADER = "### Neo4j Knowledge Graph Schema (Full-Scale 6698 KVKK KG — Dynamic Slice)\n"
FULL_SCHEMA_HEADER = "### Neo4j Knowledge Graph Schema (Full-Scale 6698 KVKK KG — Complete Schema)\n"

# 9 clean, self-contained schema modules covering 100% of the scaled KG + RDFS + Wikidata
SCHEMA_MODULES: dict[str, dict[str, object]] = {
    "normative_hierarchy": {
        "title": "Normative Hierarchy & Articles",
        "keywords": [
            "anayasa", "kanun", "yönetmelik", "tebliğ", "mevzuat", "ikincil", "üst mevzuat",
            "madde", "dayanak", "dayan", "atıf", "değiş", "etkile", "reform", "7499", "zincir",
            "hiyerarşi", "anayasal", "yol", "bağlantı", "silme", "imha", "ilke", "amaç", "kapsam",
            "istisna", "28", "124", "20", "yürürlük", "yerine geç", "1961", "1982",
        ],
        "text": """#### [Module: Normative Hierarchy & Statutory Articles]
Nodes:
- `:Constitution` {id, name, lawNo, year, hierarchyRank, wikidata_id} -> "Türkiye Cumhuriyeti Anayasası" (`doc_anayasa`)
- `:Statute` {id, name, lawNo, year, hierarchyRank, wikidata_id} -> "6698 Sayılı Kişisel Verilerin Korunması Kanunu" (`doc_kvkk`), "5237 Sayılı Türk Ceza Kanunu" (`doc_tck`)
- `:AmendmentLaw` {id, name, lawNo, year, hierarchyRank} -> "7499 Sayılı Kanun (2024 KVKK Reform Kanunu / 8. Yargı Paketi)" (`doc_kanun_7499`)
- `:Regulation` {id, name, year, hierarchyRank} -> "Veri Sorumluları Sicili Hakkında Yönetmelik" (`doc_verbis_yon`), "Kişisel Verilerin Silinmesi, Yok Edilmesi veya Anonim Hale Getirilmesi Hakkında Yönetmelik" (`doc_silme_yon`), "Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik" (`doc_aktarim_yon`)
- `:Communique` {id, name, year, hierarchyRank} -> "Aydınlatma Yükümlülüğünün Yerine Getirilmesinde Uyulacak Usul ve Esaslar Hakkında Tebliğ" (`doc_aydinlatma_teb`), "Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ" (`doc_basvuru_teb`)
- `:Article` {id, name, articleNo, topic, summary, clauses} -> Anayasa m. 20/124 (`art_anayasa_20`, `art_anayasa_124`); KVKK m. 1..22, 28 (`art_kvkk_1`..`art_kvkk_28`); TCK m. 135..140 (`art_tck_135`..`art_tck_140`); Aydınlatma Tebliği m. 4 (`art_aydinlatma_teb_4`), Başvuru Tebliği m. 5 (`art_basvuru_teb_5`), VERBİS Yön. m. 5 (`art_verbis_yon_5`), Silme Yön. m. 7 (`art_silme_yon_7`), Yurt Dışı Aktarım Yön. m. 10 (`art_aktarim_yon_10`), GDPR m. 46 (`art_gdpr_46`).
Relationships:
- `(:Article)-[:PART_OF]->(:Constitution|:Statute|:AmendmentLaw|:Regulation|:Communique|:InternationalInstrument)` (explicit)
- `(:Regulation|:Communique|:BoardDecision)-[:BASED_ON]->(:Statute)` (explicit)
- `(:Statute|:AmendmentLaw)-[:GROUNDED_IN]->(:Constitution)` (explicit)
- `(:AmendmentLaw)-[:AMENDS]->(:Statute|:Article)` (explicit)
- `(:Article)-[:REFERS_TO]->(:Article)` (explicit)
- `(:Article)-[:IMPACTS_IF_AMENDED {inferred: true, rule, hopDistance}]->(:Article)` (inferred)
- `(:Regulation|:Communique|:BoardDecision)-[:DERIVES_AUTHORITY_FROM {inferred: true, rule, viaStatute}]->(:Constitution)` (inferred)""",
    },
    "international_law": {
        "title": "International Data Protection Instruments",
        "keywords": [
            "gdpr", "avrupa", "uluslararası", "sözleşme", "108", "95/46", "direktif", "tüzük",
            "uyum", "karşılaştır", "yurt dış", "aktarım", "ab ", "avrupa konseyi", "coe", "46",
        ],
        "text": """#### [Module: International Instruments & Comparative Harmonization]
Nodes:
- `:InternationalInstrument` {id, name, lawNo, year, hierarchyRank, wikidata_id, wd_publication_date, wd_effective_date}
  - `doc_gdpr`: "Avrupa Birliği Genel Veri Koruma Tüzüğü (GDPR — (AB) 2016/679)"
  - `doc_coe_108`: "Avrupa Konseyi 108 Sayılı Veri Koruma Sözleşmesi"
  - `doc_eu_dir_95_46`: "Avrupa Birliği 95/46/EC Sayılı Veri Koruma Direktifi"
- `:InternationalOrganization` {id, name, roleDescription, wikidata_id, wd_inception, wd_official_website} -> `actor_coe`: "Avrupa Konseyi (Council of Europe)"
- `:Article` -> `art_gdpr_46`: "GDPR Madde 46"
Relationships:
- `(:Statute|:AmendmentLaw|:Article)-[:HARMONIZED_WITH]->(:InternationalInstrument|:Article)` (explicit)
- `(:InternationalInstrument)-[:ISSUED_BY]->(:InternationalOrganization)` (explicit)""",
    },
    "board_decisions": {
        "title": "KVKK Board Principle Decisions & Precedents",
        "keywords": [
            "ilke kararı", "kurul kararı", "emsal", "karar", "2018/10", "2019/10", "2020/167",
            "2018/119", "2024/959", "72 saat", "biyometrik", "parmak izi", "ölçülülük", "standart sözleşme",
            "bağlayıcı", "precedent",
        ],
        "text": """#### [Module: KVKK Board Principle Decisions (İlke Kararları)]
Nodes:
- `:BoardDecision` {id, name, decisionNo, year, summary}
  - `dec_2018_10`: "Kurul Kararı 2018/10 (Özel Nitelikli Veriler İçin Yeterli Önlemler)"
  - `dec_2019_10`: "Kurul Kararı 2019/10 (72 Saat Veri İhlali Bildirim Usulü)"
  - `dec_2018_119`: "Kurul İlke Kararı 2018/119 (Yetkisiz Erişimi Önleme Tedbirleri)"
  - `dec_2020_167`: "Kurul Kararı 2020/167 (Biyometrik Mesai Takibinde Ölçülülük İlkesi)"
  - `dec_2024_959`: "Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri)"
Relationships:
- `(:BoardDecision)-[:INTERPRETS]->(:Article)` (explicit)
- `(:BoardDecision)-[:BASED_ON]->(:Statute)` (explicit)
- `(:BoardDecision)-[:ISSUED_BY]->(:SupervisoryAuthority)` (explicit)
- `(:ProcessingActivity)-[:BOUND_BY_PRECEDENT {inferred: true, rule, viaObligations, viaArticles}]->(:BoardDecision)` (inferred)""",
    },
    "actors_governance": {
        "title": "Legal Actors & Constitutional/Public Institutions",
        "keywords": [
            "veri sorumlusu", "veri işleyen", "ilgili kişi", "kurul", "kurum", "kvkk kurumu",
            "tbmm", "meclis", "anayasa mahkemesi", "aym", "ceza mahkemesi", "idare mahkemesi",
            "adalet bakanlığı", "bakanlık", "aktör", "otorite", "yetki", "mahkeme", "itiraz",
            "müşterek", "üye", "web", "merkez", "kuruluş", "denetim", "yargı", "merci",
        ],
        "text": """#### [Module: Legal Actors & Constitutional/Regulatory Institutions]
Nodes:
- `:DataController` (`actor_veri_sorumlusu`), `:DataProcessor` (`actor_veri_isleyen`), `:DataSubject` (`actor_ilgili_kisi`) {id, name, roleDescription}
- `:SupervisoryAuthority` (`actor_kurul`: "Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK)")
- `:LegislativeBody` (`actor_tbmm`: "Türkiye Büyük Millet Meclisi (TBMM)")
- `:JudicialBody` (`actor_aym`: "Türkiye Cumhuriyeti Anayasa Mahkemesi", `actor_ceza_mahkemesi`: "Türk Ceza Mahkemeleri", `actor_idare_mahkemesi`: "İdare Mahkemeleri")
- `:Ministry` (`actor_adalet_bak`: "T.C. Adalet Bakanlığı")
- `:InternationalOrganization` (`actor_coe`: "Avrupa Konseyi (Council of Europe)")
Relationships:
- `(:DataProcessor)-[:ACTS_ON_BEHALF_OF]->(:DataController)` (explicit)
- `(:Statute|:AmendmentLaw)-[:ENACTED_BY]->(:LegislativeBody)` (explicit)
- `(:Regulation|:Communique|:BoardDecision)-[:ISSUED_BY]->(:SupervisoryAuthority)` (explicit)
- `(:PublicAuthority)-[:AFFILIATED_WITH {legalBasis, relation}]->(:PublicAuthority)` (explicit)
- `(:JudicialBody)-[:REVIEWS_APPEALS_AGAINST {legalBasis}]->(:SupervisoryAuthority)` (explicit)
- `(:DataProcessor)-[:JOINTLY_LIABLE_FOR {inferred: true, rule, legalBasis}]->(:RemedialObligation)` (inferred)
- `(:ProcessingActivity)-[:SUBJECT_TO_ENFORCEMENT_BY {inferred: true, rule, viaSanctions}]->(:SupervisoryAuthority|:JudicialBody)` (inferred)""",
    },
    "compliance_activities": {
        "title": "Processing Activities, Data Categories, Obligations & Legal Bases",
        "keywords": [
            "süreç", "faaliyet", "e-ticaret", "bulut", "parmak izi", "hastane", "bordro", "sgk",
            "genetik", "laboratuvar", "fintek", "kyc", "yüz tanıma", "belediye", "çağrı merkezi",
            "adli sicil", "işe alım", "veri", "özel nitelikli", "biyometrik", "sağlık", "kimlik",
            "iletişim", "finans", "konum", "yükümlülük", "uymak", "uyum", "aydınlatma", "verbis",
            "veri güvenliği", "72 saat", "silme", "yurt dışı", "hukuki sebep", "açık rıza", "sözleşme",
            "meşru menfaat", "kontrol grubu", "eksik", "karşılaştır", "risk",
        ],
        "text": """#### [Module: Processing Activities, Data Categories, Obligations & Legal Bases]
Nodes:
- `:ProcessingActivity` {id, name, sector, controllerType, crossBorderTransfer}:
  - `act_eticaret`: "E-Ticaret Müşteri Kayıt ve Bulut CRM Süreci" (crossBorderTransfer: true)
  - `act_parmakizi`: "Parmak İziyle Personel Giriş-Çıkış Takibi"
  - `act_hastane`: "Hastane Hasta Kayıt ve Tedavi Süreci"
  - `act_bordro`: "İK Bordro ve SGK Yasal Bildirim Süreci" (compliant control #1)
  - `act_genetik_lab`: "Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı" (crossBorderTransfer: true)
  - `act_fintech_kyc`: "Fintek Uzaktan Kimlik Doğrulama (e-KYC / Yüz Tanıma) Süreci" (crossBorderTransfer: true)
  - `act_kamu_belediye`: "Belediye Vatandaş Çağrı Merkezi ve Başvuru Sistemi" (Kamu Kurumu, compliant control #2)
  - `act_ik_adli_sicil`: "İşe Alım Adli Sicil ve Referans Tarama Süreci"
- `:PersonalData` {id, name, sensitivity}: `data_kimlik`, `data_iletisim`, `data_finans`, `data_lokasyon`
- `:SpecialCategoryData` {id, name, sensitivity}: `data_biyometrik`, `data_saglik`, `data_genetik`, `data_ceza_mahkumiyet`
- `:PreventiveObligation` {id, name, appliesToClass, crossBorderOnly, notificationBusinessDays, description}: `ob_aydinlatma`, `ob_ozel_onlem`, `ob_verbis`, `ob_yurtdisi_aktarim`
- `:RemedialObligation` {id, name, appliesToClass, breachNotificationHours, responseDeadlineDays, description}: `ob_veri_guvenligi`, `ob_silme`, `ob_basvuru_yanit`, `ob_kurul_karari_uyum`
- `:ConsentBasedBasis` (`basis_acik_riza`), `:StatutoryExemptionBasis` (`basis_sozlesme`, `basis_kanun_hukuki`, `basis_mesru_menfaat`, `basis_kamu_sagligi`), `:CrossBorderMechanism` (`basis_yurtdisi_guvence`)
Relationships:
- `(:ProcessingActivity)-[:PROCESSES]->(:PersonalData|:SpecialCategoryData)` (explicit)
- `(:ProcessingActivity)-[:RELIES_ON]->(:ConsentBasedBasis|:StatutoryExemptionBasis|:CrossBorderMechanism)` (explicit)
- `(:ProcessingActivity)-[:FULFILLS]->(:PreventiveObligation|:RemedialObligation)` (explicit)
- `(:Article)-[:DEFINES_OBLIGATION]->(:PreventiveObligation|:RemedialObligation)` (explicit)
- `(:Article)-[:ESTABLISHES_BASIS]->(:ConsentBasedBasis|:StatutoryExemptionBasis|:CrossBorderMechanism)` (explicit)
- `(:ProcessingActivity)-[:MUST_COMPLY_WITH {inferred: true, rule, viaData, viaOntologyClass}]->(:PreventiveObligation|:RemedialObligation)` (inferred)""",
    },
    "sanctions_penalties": {
        "title": "Sanctions (Administrative Fines, Criminal Penalties & Security Measures)",
        "keywords": [
            "ceza", "yaptırım", "para cezası", "idari", "hapis", "tck", "suç", "kabahat",
            "135", "136", "137", "138", "139", "140", "18", "artırım", "%50", "güvenlik tedbiri",
            "tüzel kişi", "risk", "maruz", "karşılaştır", "yargı", "ceza mahkemesi", "şikayete tabi",
            "resen", "standart sözleşme", "müsadere",
        ],
        "text": """#### [Module: Sanctions — Administrative Fines, Criminal Penalties & Security Measures]
Nodes:
- `:AdministrativeFine` {id, name, minFineTRY, maxFineTRY, subClauseFloors, note}:
  - `sanc_idari_aydinlatma` (m. 18/1-a: 5.000–100.000 TL)
  - `sanc_idari_guvenlik_verbis` (m. 18/1-b,c,ç: 15.000–1.000.000 TL)
  - `sanc_idari_standart_sozlesme` (m. 18/1-d, 2024: 50.000–1.000.000 TL)
- `:CriminalPenalty` {id, name, minPrisonYears, maxPrisonYears, aggravatedIncreasePercent, note}:
  - `sanc_tck_135` (1–3 yıl; m. 135/2 +%50 = 1,5–4,5 yıl), `sanc_tck_136` (2–4 yıl), `sanc_tck_138` (1–2 yıl)
- `:SecurityMeasure` {id, name, note}: `sanc_tuzel_guvenlik` (TCK m. 140 & m. 60 — tüzel kişilere güvenlik tedbiri)
Relationships:
- `(:PreventiveObligation|:RemedialObligation)-[:ENFORCED_BY]->(:AdministrativeFine|:CriminalPenalty)` (explicit)
- `(:Article)-[:TRIGGERS_SANCTION]->(:AdministrativeFine|:CriminalPenalty|:SecurityMeasure)` (explicit)
- `(:SupervisoryAuthority)-[:IMPOSES]->(:AdministrativeFine)` (explicit)
- `(:JudicialBody)-[:ADJUDICATES]->(:CriminalPenalty|:SecurityMeasure|:AdministrativeFine)` (explicit)
- `(:ProcessingActivity)-[:EXPOSED_TO_SANCTION {inferred: true, rule, dueToMissingObligations}]->(:AdministrativeFine|:CriminalPenalty)` (inferred)
- `(:ProcessingActivity)-[:AGGRAVATED_PENALTY_APPLIES {inferred: true, rule, legalBasis, adjustedMinYears, adjustedMaxYears, triggeredByData}]->(:CriminalPenalty)` (inferred)
- `(:ProcessingActivity)-[:SUBJECT_TO_ENFORCEMENT_BY {inferred: true, rule, viaSanctions}]->(:SupervisoryAuthority|:JudicialBody)` (inferred)""",
    },
    "rights_remedies": {
        "title": "Data Subject Rights & Procedural Remedies",
        "keywords": [
            "hak", "ilgili kişi", "başvuru", "şikayet", "süre", "30 gün", "60 gün", "tazminat",
            "otomatik", "düzeltme", "erişim", "11", "13", "14", "15", "kep", "usül", "usul",
        ],
        "text": """#### [Module: Data Subject Rights & Procedural Remedy Chain]
Nodes:
- `:DataSubjectRight` {id, name, description}: `right_erisim`, `right_duzeltme_silme`, `right_aktarim_bilgisi`, `right_itiraz_tazminat`, `right_sikayet`
- `:DataSubject` (`actor_ilgili_kisi`), `:DataController` (`actor_veri_sorumlusu`), `:SupervisoryAuthority` (`actor_kurul`)
Relationships:
- `(:Article)-[:GRANTS_RIGHT]->(:DataSubjectRight)` (explicit)
- `(:DataSubject)-[:HAS_RIGHT]->(:DataSubjectRight)` (explicit)
- `(:DataSubject)-[:APPLIES_TO {deadlineDays: 30, legalBasis: "KVKK m. 13"}]->(:DataController)` (explicit)
- `(:DataSubject)-[:COMPLAINS_TO {deadlineFromResponseDays: 30, maxDeadlineDays: 60, legalBasis: "KVKK m. 14"}]->(:SupervisoryAuthority)` (explicit)""",
    },
    "wikidata_external": {
        "title": "Wikidata External Knowledge Base Enrichment",
        "keywords": [
            "wikidata", "qid", "web sitesi", "resmi site", "kuruluş tarihi", "kurulmuş", "yayım tarihi",
            "yürürlük tarihi", "merkez", "nerede", "hangi anayasa", "yerine geç", "1961", "yetki alanı",
            "dış kaynak", "harici", "bilgi tabanı", "gdpr", "avrupa konseyi", "tbmm", "anayasa mahkemesi",
            "adalet bakanlığı", "kısa ad",
        ],
        "text": """#### [Module: Wikidata External Knowledge Base (`source: "wikidata"`)]
Enriched properties on 15 linked nodes (`doc_anayasa`, `doc_kvkk`, `doc_tck`, `doc_gdpr`, `doc_coe_108`, `doc_eu_dir_95_46`, `actor_kurul`, `actor_tbmm`, `actor_aym`, `actor_adalet_bak`, `actor_coe`, `data_biyometrik`, `data_saglik`, `data_genetik`, `basis_acik_riza`):
- Properties: `wikidata_id` (e.g., "Q646519", "Q12808674", "Q1172506", "Q61072436", "Q274918", "Q2037815", "Q4294877", "Q8908"), `wd_label_en`, `wd_inception`, `wd_publication_date`, `wd_effective_date`, `wd_official_website`, `wd_short_names`, `wd_instance_of`, `wd_source` ("wikidata").
- `:ExternalEntity` {id, wikidata_id, name, name_en, wd_type, source: "wikidata"} (e.g., Turkey Q43, European Union Q458, European Economic Area Q8932, Turkish Constitution of 1961 Q847801, Ankara Q3640, Çankaya Q1020646, Palace of Europe Q465591).
Relationships (ALL carry `source: "wikidata"` and `wikidataProperty`):
- `(:Node)-[:WD_APPLIES_TO_JURISDICTION {source: "wikidata", wikidataProperty}]->(:ExternalEntity)`
- `(:PublicAuthority)-[:WD_HEADQUARTERED_IN {source: "wikidata", wikidataProperty: "P159"}]->(:ExternalEntity)`
- `(:LegalDocument)-[:WD_REPLACES {source: "wikidata", wikidataProperty}]->(:ExternalEntity|:LegalDocument)`
- `(:Node)-[:WD_PART_OF {source: "wikidata", wikidataProperty}]->(:ExternalEntity)`""",
    },
    "rdfs_ontology": {
        "title": "RDFS Ontology Taxonomy (INSTANCE_OF / subClassOf / subPropertyOf)",
        "keywords": [
            "ikincil mevzuat", "üst mevzuat", "tüm", "hangi", "liste", "kategori", "tür", "sınıf",
            "ontoloji", "rdfs", "alt sınıf", "özel nitelikli", "yükümlülük", "yaptırım", "kamu otorite",
            "hukuki sebep", "önleyici", "düzeltici", "normatif", "bağımlılık",
        ],
        "text": """#### [Module: RDFS Ontology Layer (Loaded via rdflib-neo4j)]
- Every domain & external node connects via `-[:INSTANCE_OF]->(:Resource:Class {label, comment, uri})`.
- Class hierarchy via `(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class)`:
  - `LegalNorm` <- `LegalDocument` (`PrimaryLegislation` <- `Constitution`, `Statute` <- `AmendmentLaw`; `SecondaryLegislation` <- `Regulation`, `Communique`, `BoardDecision`; `InternationalInstrument`) & `Article`
  - `LegalActor` <- `RegulatedEntity` (`DataController`, `DataProcessor`), `ProtectedParty` (`DataSubject`), `PublicAuthority` (`SupervisoryAuthority`, `LegislativeBody`, `JudicialBody`, `Ministry`, `InternationalOrganization`)
  - `PersonalData` <- `SpecialCategoryData`
  - `Obligation` <- `PreventiveObligation`, `RemedialObligation`
  - `LegalBasis` <- `ConsentBasedBasis`, `StatutoryExemptionBasis`, `CrossBorderMechanism`
  - `Sanction` <- `AdministrativeFine`, `CriminalPenalty`, `SecurityMeasure`
- Property hierarchy via `(:Resource:Property)-[:subPropertyOf*1..]->(:Resource:Property)`:
  - `NORMATIVE_DEPENDENCY` <- `BASED_ON`, `GROUNDED_IN`, `AMENDS`, `HARMONIZED_WITH`, `INTERPRETS`, `REFERS_TO`, `IMPACTS_IF_AMENDED`, `DERIVES_AUTHORITY_FROM`
  - `LEGAL_PROVISION_EFFECT` <- `DEFINES_OBLIGATION`, `GRANTS_RIGHT`, `ESTABLISHES_BASIS`
  - `SANCTION_LINK` <- `ENFORCED_BY`, `TRIGGERS_SANCTION`, `EXPOSED_TO_SANCTION`, `AGGRAVATED_PENALTY_APPLIES`
  - `EXTERNAL_KB_LINK` <- `WD_APPLIES_TO_JURISDICTION`, `WD_HEADQUARTERED_IN`, `WD_REPLACES`, `WD_PART_OF`""",
    },
}

ALL_MODULE_ORDER = list(SCHEMA_MODULES.keys())


def get_full_schema_prompt() -> str:
    body = "\n\n".join(str(SCHEMA_MODULES[m]["text"]) for m in ALL_MODULE_ORDER)
    return f"{FULL_SCHEMA_HEADER}\n{body}\n"


@dataclass
class PrunedSchemaResult:
    schema_text: str
    selected_modules: list[str]
    excluded_modules: list[str]
    module_scores: dict[str, int]
    full_chars: int
    pruned_chars: int
    char_reduction_pct: float


def prune_schema_for_question(question: str, max_modules: int = 4) -> PrunedSchemaResult:
    """
    Dynamically select ONLY the schema modules relevant to a given natural-language question.
    Balances aggressive prompt token savings with zero recall loss on cross-module queries.
    """
    q_low = question.lower()
    scores: dict[str, int] = {}

    for mod_name, cfg in SCHEMA_MODULES.items():
        score = 0
        for kw in cfg["keywords"]:  # type: ignore[index]
            if kw in q_low:
                # Longer / multi-word domain phrases receive higher weight
                score += 3 if (" " in kw or len(kw) >= 8) else 2
        scores[mod_name] = score

    # Pick all modules with positive score, ranked by score, capped to max_modules
    ranked = sorted(
        [(m, s) for m, s in scores.items() if s > 0],
        key=lambda x: (-x[1], ALL_MODULE_ORDER.index(x[0])),
    )
    selected: list[str] = [m for m, _ in ranked[:max_modules]]

    # Lightweight structural dependency closure (keeps multi-hop / Wikidata / ontology safe):
    # 1. Explicit Wikidata signal must always include `wikidata_external`
    if re.search(r"wikidata|qid|web site|resmi site|kuruluş tarih|yayım tarih|yürürlük tarih|yerine geç|1961|merkez", q_low):
        if "wikidata_external" not in selected:
            selected.append("wikidata_external")

    # 2. Path-finding ("yol", "zincir", "adım adım", "hop") between activity and constitution needs normative_hierarchy
    if re.search(r"zincir|adım adım|yol|bağlantı|anayasa", q_low) and "normative_hierarchy" not in selected:
        selected.append("normative_hierarchy")

    # 3. Parent-class / secondary legislation / listing queries need rdfs_ontology
    if re.search(r"ikincil mevzuat|tüm .*veri|özel nitelikli|önleyici|düzeltici|sınıf|ontoloji|hangi .*kurul|hangi .*otorite|hangi .*mevzuat", q_low):
        if "rdfs_ontology" not in selected:
            selected.append("rdfs_ontology")

    # 4. Fallback if nothing matched strongly
    if not selected:
        selected = ["normative_hierarchy", "compliance_activities", "rdfs_ontology"]

    # Preserve canonical order
    selected = [m for m in ALL_MODULE_ORDER if m in set(selected)]
    excluded = [m for m in ALL_MODULE_ORDER if m not in set(selected)]

    full_text = get_full_schema_prompt()
    pruned_body = "\n\n".join(str(SCHEMA_MODULES[m]["text"]) for m in selected)
    pruned_text = f"{SCHEMA_HEADER}\n{pruned_body}\n"

    full_chars = len(full_text)
    pruned_chars = len(pruned_text)
    reduction_pct = round((full_chars - pruned_chars) / full_chars * 100.0, 2) if full_chars else 0.0

    return PrunedSchemaResult(
        schema_text=pruned_text,
        selected_modules=selected,
        excluded_modules=excluded,
        module_scores=scores,
        full_chars=full_chars,
        pruned_chars=pruned_chars,
        char_reduction_pct=reduction_pct,
    )

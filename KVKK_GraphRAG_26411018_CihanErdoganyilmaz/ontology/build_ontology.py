#!/usr/bin/env python3
"""
INF 528 - Final Project - Task 2 (Part A): Build Scaled RDFS Ontology in Turtle (.ttl)
Domain: Full-Scale Turkish Personal Data Protection Law (6698 KVKK) Ecosystem
Inspired by: Kelsen's Hierarchy of Norms, ELI (European Legislation Identifier), and W3C DPV.

Scales Assignment #4's 31-class ontology to 39 RDFS classes across 4 hierarchy levels
and 38 rdf:Property definitions (supporting chained inference rules AND Wikidata integration).
"""

from __future__ import annotations

from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, RDFS

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_TTL = PROJECT_ROOT / "ontology" / "kvkk_ontology.ttl"

KVKK = Namespace("http://example.org/turkish-law/kvkk#")


def build_kvkk_ontology() -> Graph:
    g = Graph()
    g.bind("kvkk", KVKK)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)

    # ------------------------------------------------------------------
    # 1. RDFS Classes (39 rdfs:Class across 4 hierarchy levels)
    # ------------------------------------------------------------------
    classes: dict[str, tuple[str | None, str]] = {
        # --- Hierarchy 1: Normative Hierarchy (ELI / Kelsen — 4 levels) ---
        "LegalNorm": (
            None,
            "Türk ve uluslararası veri koruma hukukundaki tüm bağlayıcı veya referans normların üst sınıfı. "
            "(Top-level class for all legal instruments, statutory provisions, and binding board precedents.)",
        ),
        "LegalDocument": (
            "LegalNorm",
            "Anayasa, kanun, yönetmelik, tebliğ, uluslararası sözleşme ve kurul kararları gibi tam belgeler. "
            "(Complete legislative, regulatory, international, or precedent instruments.)",
        ),
        "PrimaryLegislation": (
            "LegalDocument",
            "Normlar hiyerarşisinin üst basamağındaki asli mevzuat: Anayasa ve Kanunlar. "
            "(Higher-rank primary domestic legislation: Constitution and Statutes.)",
        ),
        "Constitution": (
            "PrimaryLegislation",
            "Normlar hiyerarşisinin en üstündeki temel norm (T.C. Anayasası). "
            "(Supreme constitutional norm.)",
        ),
        "Statute": (
            "PrimaryLegislation",
            "TBMM tarafından çıkarılan kanunlar (ör. 6698 KVKK, 5237 TCK). "
            "(Parliamentary statutes.)",
        ),
        "AmendmentLaw": (
            "Statute",
            "Mevcut kanunlarda değişiklik yapan reform kanunları (ör. 7499 sayılı 2024 Reform Kanunu). "
            "(Amending statutes modifying existing primary legislation.)",
        ),
        "SecondaryLegislation": (
            "LegalDocument",
            "Kanunlara dayanarak idari otoritelerce çıkarılan alt mevzuat: Yönetmelik, Tebliğ ve İlke Kararları. "
            "(Subordinate regulations, communiques, and regulatory decisions grounded in statutes.)",
        ),
        "Regulation": (
            "SecondaryLegislation",
            "Kanunların uygulanmasını göstermek üzere çıkarılan yönetmelikler. "
            "(Administrative regulations implementing statutory provisions.)",
        ),
        "Communique": (
            "SecondaryLegislation",
            "Yönetmelik ve kanun hükümlerinin usul-esas detaylarını açıklayan tebliğler. "
            "(Official communiques detailing procedural rules.)",
        ),
        "BoardDecision": (
            "SecondaryLegislation",
            "KVKK Kurulu tarafından yayımlanan bağlayıcı ilke kararları ve emsal düzenleyici kararlar. "
            "(Binding KVKK Board principle decisions and regulatory precedents.)",
        ),
        "InternationalInstrument": (
            "LegalDocument",
            "Türk veri koruma hukukunu etkileyen uluslararası sözleşme, direktif ve tüzükler (GDPR, CoE 108, 95/46/EC). "
            "(International treaties, directives, and regulations shaping domestic data protection law.)",
        ),
        "Article": (
            "LegalNorm",
            "Bir mevzuat belgesinin içindeki bağımsız madde hükmü. "
            "(Individual statutory, constitutional, regulatory, or treaty article.)",
        ),
        # --- Hierarchy 2: Legal Actors & Institutions (W3C DPV / Public Law — 4 levels) ---
        "LegalActor": (
            None,
            "Veri koruma ekosisteminde hak sahibi, yükümlü, yasama, yargı veya düzenleyici konumundaki tüm aktörler. "
            "(All legal actors and institutions participating in data governance.)",
        ),
        "RegulatedEntity": (
            "LegalActor",
            "KVKK yükümlülüklerine ve Kurul denetimine tabi aktörler (Veri Sorumlusu, Veri İşleyen). "
            "(Entities bound by KVKK compliance obligations.)",
        ),
        "DataController": (
            "RegulatedEntity",
            "Veri işleme amaç ve vasıtalarını belirleyen asıl yükümlü aktör (Veri Sorumlusu — m. 3). "
            "(Party determining purposes and means of processing.)",
        ),
        "DataProcessor": (
            "RegulatedEntity",
            "Veri sorumlusunun yetkisiyle onun adına veri işleyen aktör (Veri İşleyen — m. 3, m. 12/2). "
            "(Party processing data on behalf of a DataController.)",
        ),
        "ProtectedParty": (
            "LegalActor",
            "KVKK ile temel hakları korunan gerçek kişi kategorisi. "
            "(Category of legally protected natural persons.)",
        ),
        "DataSubject": (
            "ProtectedParty",
            "Kişisel verisi işlenen gerçek kişi (İlgili Kişi — m. 3). "
            "(Natural person whose personal data is processed.)",
        ),
        "PublicAuthority": (
            "LegalActor",
            "Yasama, yargı, yürütme, düzenleme veya uluslararası norm koyma yetkisine sahip kamu/uluslararası kurumlar. "
            "(Domestic or international public institutions holding legislative, judicial, or regulatory authority.)",
        ),
        "SupervisoryAuthority": (
            "PublicAuthority",
            "Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK — m. 19–22). "
            "(Turkish Personal Data Protection Authority and Board.)",
        ),
        "LegislativeBody": (
            "PublicAuthority",
            "Kanun yapma yetkisine sahip yasama organı (TBMM). "
            "(Parliamentary legislative body.)",
        ),
        "JudicialBody": (
            "PublicAuthority",
            "Anayasal, cezai veya idari yargı denetimi yapan mahkemeler (AYM, Ceza ve İdare Mahkemeleri). "
            "(Constitutional, criminal, and administrative courts.)",
        ),
        "Ministry": (
            "PublicAuthority",
            "Yürütme organı içinde ilgili bakanlıklar (T.C. Adalet Bakanlığı). "
            "(Government ministry.)",
        ),
        "InternationalOrganization": (
            "PublicAuthority",
            "Uluslararası veri koruma sözleşmelerini kabul eden uluslararası kuruluşlar (Avrupa Konseyi). "
            "(Intergovernmental organization.)",
        ),
        # --- Hierarchy 3: Data Categories (KVKK m. 3 & m. 6 / W3C DPV) ---
        "PersonalData": (
            None,
            "Kimliği belirli veya belirlenebilir gerçek kişiye ilişkin her türlü bilgi (KVKK m. 3). "
            "(Any information relating to an identified or identifiable natural person.)",
        ),
        "SpecialCategoryData": (
            "PersonalData",
            "Sağlık, biyometrik, genetik, ceza mahkumiyeti vb. sıkı şartlara tabi özel nitelikli kişisel veriler (KVKK m. 6). "
            "(Sensitive personal data subject to heightened safeguards; inherits all PersonalData obligations.)",
        ),
        # --- Hierarchy 4: Deontic Obligations (Preventive vs. Remedial) ---
        "Obligation": (
            None,
            "KVKK kapsamında veri sorumlularına yüklenen hukuki görevlerin üst sınıfı. "
            "(Top-level class for statutory compliance obligations.)",
        ),
        "PreventiveObligation": (
            "Obligation",
            "Veri işlemeye başlamadan veya işleme anında sağlanması gereken önleyici yükümlülükler. "
            "(Ex-ante / preventive compliance duties.)",
        ),
        "RemedialObligation": (
            "Obligation",
            "Veri ihlali, ilgili kişi başvurusu, Kurul kararı veya imha aşamasında devreye giren düzeltici yükümlülükler. "
            "(Protective, incident-response, response-handling, and lifecycle erasure duties.)",
        ),
        # --- Hierarchy 5: Legal Bases for Processing (W3C DPV) ---
        "LegalBasis": (
            None,
            "Kişisel veri işlemenin hukuka uygunluk sebeplerinin üst sınıfı (KVKK m. 5, 6, 9). "
            "(Top-level class for lawful grounds of processing.)",
        ),
        "ConsentBasedBasis": (
            "LegalBasis",
            "İlgili kişinin bilgilendirmeye dayalı özgür iradesiyle verdiği açık rıza temelli hukuki sebep. "
            "(Processing grounded in explicit consent.)",
        ),
        "StatutoryExemptionBasis": (
            "LegalBasis",
            "Açık rıza aranmaksızın kanunla tanınan işleme şartları (m. 5/2 ve m. 6/3). "
            "(Non-consent statutory lawful bases.)",
        ),
        "CrossBorderMechanism": (
            "LegalBasis",
            "KVKK m. 9 kapsamında yurt dışına aktarım için yeterlilik kararı veya standart sözleşme mekanizmaları. "
            "(Cross-border data transfer legal mechanisms under KVKK m. 9.)",
        ),
        # --- Hierarchy 6: Sanctions (Kabahat vs. Suç vs. Güvenlik Tedbiri) ---
        "Sanction": (
            None,
            "KVKK ve TCK hükümlerinin ihlali halinde doğan tüm hukuki yaptırımların üst sınıfı. "
            "(Top-level class for legal sanctions.)",
        ),
        "AdministrativeFine": (
            "Sanction",
            "KVKK Kurulu tarafından KVKK m. 18 uyarınca uygulanan idari para cezaları (Kabahatler). "
            "(Administrative monetary fines imposed by the SupervisoryAuthority.)",
        ),
        "CriminalPenalty": (
            "Sanction",
            "Ceza mahkemelerince TCK m. 135–138 uyarınca verilen hapis cezaları (Suçlar). "
            "(Criminal imprisonment penalties under the Turkish Penal Code.)",
        ),
        "SecurityMeasure": (
            "Sanction",
            "TCK m. 140 & m. 60 uyarınca tüzel kişiler hakkında uygulanan güvenlik tedbirleri (izin iptali, müsadere). "
            "(Criminal security measures imposed on legal persons under TCK m. 140.)",
        ),
        # --- Concrete Domain & External Classes ---
        "DataSubjectRight": (
            None,
            "KVKK m. 11–14 kapsamında ilgili kişiye tanınan temel hak ve başvuru yolları. "
            "(Statutory rights granted to DataSubjects.)",
        ),
        "ProcessingActivity": (
            None,
            "Bir veri sorumlusunun yürüttüğü somut kurumsal veya kamusal kişisel veri işleme faaliyeti. "
            "(Concrete organizational data processing activity evaluated for compliance.)",
        ),
        "ExternalEntity": (
            None,
            "Wikidata harici bilgi tabanından zenginleştirme sırasında bağlanan coğrafi, kurumsal veya kavramsal varlıklar. "
            "(External reference entities imported via Wikidata SPARQL enrichment.)",
        ),
    }

    for cls_name, (parent_name, comment) in classes.items():
        cls_uri = KVKK[cls_name]
        g.add((cls_uri, RDF.type, RDFS.Class))
        g.add((cls_uri, RDFS.label, Literal(cls_name)))
        g.add((cls_uri, RDFS.comment, Literal(comment)))
        if parent_name:
            g.add((cls_uri, RDFS.subClassOf, KVKK[parent_name]))

    # ------------------------------------------------------------------
    # 2. RDFS Properties (38 rdf:Property with subPropertyOf, domain, range)
    # ------------------------------------------------------------------
    properties: dict[str, tuple[str | None, str | None, str | None, str]] = {
        # --- Abstract Super-Properties ---
        "NORMATIVE_DEPENDENCY": (
            None,
            "LegalNorm",
            "LegalNorm",
            "İki hukuk normu arasındaki her türlü dayanak, anayasal temel, değişiklik, yorum veya atıf bağımlılığının üst ilişkisi.",
        ),
        "LEGAL_PROVISION_EFFECT": (
            None,
            "Article",
            None,
            "Bir kanun maddesinin doğurduğu normatif işlevlerin (yükümlülük, hak veya hukuki sebep) üst ilişkisi.",
        ),
        "SANCTION_LINK": (
            None,
            None,
            "Sanction",
            "Bir madde, yükümlülük veya faaliyetin yaptırımla bağlantısını temsil eden üst ilişki.",
        ),
        "GOVERNANCE_LINK": (
            None,
            "PublicAuthority",
            None,
            "Kamu/uluslararası otoritelerin yasama, yargı, denetim ve atama yetkilerini gruplayan üst ilişki.",
        ),
        "EXTERNAL_KB_LINK": (
            None,
            None,
            None,
            "Wikidata harici bilgi tabanından (source: 'wikidata') elde edilen harici bağlantıların üst ilişkisi.",
        ),
        # --- Explicit LPG Properties ---
        "PART_OF": (
            None,
            "Article",
            "LegalDocument",
            "Bir maddenin ait olduğu mevzuat belgesine bağını gösterir.",
        ),
        "BASED_ON": (
            "NORMATIVE_DEPENDENCY",
            "SecondaryLegislation",
            "PrimaryLegislation",
            "Normlar hiyerarşisi kuralı: Yalnızca ikincil mevzuat bir üst mevzuata (Kanun) dayanabilir.",
        ),
        "GROUNDED_IN": (
            "NORMATIVE_DEPENDENCY",
            "Statute",
            "Constitution",
            "Bir kanunun anayasal dayanağını gösterir.",
        ),
        "AMENDS": (
            "NORMATIVE_DEPENDENCY",
            "AmendmentLaw",
            "LegalNorm",
            "Bir reform/değişiklik kanununun (ör. 7499 s.K.) değiştirdiği kanun veya maddeleri gösterir.",
        ),
        "HARMONIZED_WITH": (
            "NORMATIVE_DEPENDENCY",
            "LegalNorm",
            "LegalNorm",
            "Ulusal bir mevzuat veya maddenin uluslararası bir enstrümanla (GDPR, CoE 108, 95/46/EC) uyum/ilham ilişkisini gösterir.",
        ),
        "INTERPRETS": (
            "NORMATIVE_DEPENDENCY",
            "BoardDecision",
            "Article",
            "KVKK Kurulu ilke kararının yorumladığı ve somutlaştırdığı kanun maddesini gösterir.",
        ),
        "ISSUED_BY": (
            None,
            "LegalDocument",
            "PublicAuthority",
            "Bir mevzuatı, ilke kararını veya uluslararası sözleşmeyi çıkaran/kabul eden otoriteyi gösterir.",
        ),
        "ENACTED_BY": (
            None,
            "PrimaryLegislation",
            "LegislativeBody",
            "Bir kanunu yasalaştıran parlamento organını (TBMM) gösterir.",
        ),
        "REFERS_TO": (
            "NORMATIVE_DEPENDENCY",
            "Article",
            "Article",
            "Bir mevzuat maddesinin başka bir maddeye açık hukuki atfını gösterir.",
        ),
        "DEFINES_OBLIGATION": (
            "LEGAL_PROVISION_EFFECT",
            "Article",
            "Obligation",
            "Bir kanun maddesinin tanımladığı uyum yükümlülüğünü gösterir.",
        ),
        "GRANTS_RIGHT": (
            "LEGAL_PROVISION_EFFECT",
            "Article",
            "DataSubjectRight",
            "Bir kanun maddesinin ilgili kişiye tanıdığı temel hakkı gösterir.",
        ),
        "ESTABLISHES_BASIS": (
            "LEGAL_PROVISION_EFFECT",
            "Article",
            "LegalBasis",
            "Bir kanun maddesinin öngördüğü veri işleme hukuki sebebini gösterir.",
        ),
        "ENFORCED_BY": (
            "SANCTION_LINK",
            "Obligation",
            "Sanction",
            "Bir yükümlülüğün ihlali halinde devreye giren idari veya cezai yaptırımı gösterir.",
        ),
        "TRIGGERS_SANCTION": (
            "SANCTION_LINK",
            "Article",
            "Sanction",
            "Bir yaptırım maddesinin öngördüğü cezayı veya güvenlik tedbirini gösterir.",
        ),
        "HAS_RIGHT": (
            None,
            "ProtectedParty",
            "DataSubjectRight",
            "İlgili kişinin sahip olduğu kanuni hakları gösterir.",
        ),
        "APPLIES_TO": (
            None,
            "ProtectedParty",
            "DataController",
            "İlgili kişinin KVKK m. 13 uyarınca veri sorumlusuna zorunlu ilk başvuru yolunu gösterir (30 gün).",
        ),
        "COMPLAINS_TO": (
            None,
            "ProtectedParty",
            "SupervisoryAuthority",
            "İlgili kişinin KVKK m. 14 uyarınca Kurula şikayet yolunu gösterir (30/60 gün).",
        ),
        "ACTS_ON_BEHALF_OF": (
            None,
            "DataProcessor",
            "DataController",
            "Veri işleyenin veri sorumlusu adına hareket ettiğini gösterir (KVKK m. 3, m. 12/2).",
        ),
        "IMPOSES": (
            "GOVERNANCE_LINK",
            "SupervisoryAuthority",
            "AdministrativeFine",
            "Yetki sınırı kuralı: KVKK Kurulu yalnızca idari para cezası kesebilir (hapis cezası ceza mahkemelerine aittir).",
        ),
        "ADJUDICATES": (
            "GOVERNANCE_LINK",
            "JudicialBody",
            "Sanction",
            "Yargı organının hükmettiği ceza/güvenlik tedbiri veya itiraz incelemesini gösterir.",
        ),
        "REVIEWS_APPEALS_AGAINST": (
            "GOVERNANCE_LINK",
            "JudicialBody",
            "PublicAuthority",
            "Yargı organının bir idari otoritenin kararlarına karşı yapılan itiraz/iptal davalarını incelemesini gösterir.",
        ),
        "AFFILIATED_WITH": (
            "GOVERNANCE_LINK",
            "PublicAuthority",
            "PublicAuthority",
            "İki kamu otoritesi arasındaki kurumsal ilişki veya üye seçimi bağını gösterir (ör. KVKK — Adalet Bakanlığı, TBMM).",
        ),
        "PROCESSES": (
            None,
            "ProcessingActivity",
            "PersonalData",
            "Bir kurumsal faaliyetin işlediği kişisel veri kategorisini gösterir (SpecialCategoryData alt sınıfı geçerlidir).",
        ),
        "RELIES_ON": (
            None,
            "ProcessingActivity",
            "LegalBasis",
            "Bir faaliyetin dayandığı hukuki işleme sebebini gösterir.",
        ),
        "FULFILLS": (
            None,
            "ProcessingActivity",
            "Obligation",
            "Bir faaliyetin fiilen yerine getirdiği gözlemlenen uyum kontrolünü gösterir.",
        ),
        # --- Inferred KG Properties (8 — 4-stage chained inference pipeline!) ---
        "MUST_COMPLY_WITH": (
            None,
            "ProcessingActivity",
            "Obligation",
            "[Inferred - Stage 1] RDFS PersonalData/SpecialCategoryData kalıtımı ve yurt dışı aktarım kuralıyla türetilen zorunlu yükümlülük.",
        ),
        "EXPOSED_TO_SANCTION": (
            "SANCTION_LINK",
            "ProcessingActivity",
            "Sanction",
            "[Inferred - Stage 2 Chained] Zorunlu yükümlülükler ile yerine getirilen kontroller arasındaki uyum açığından doğan yaptırım riski.",
        ),
        "AGGRAVATED_PENALTY_APPLIES": (
            "SANCTION_LINK",
            "ProcessingActivity",
            "CriminalPenalty",
            "[Inferred - Stage 3 Chained] TCK m. 135/2 uyarınca özel nitelikli veri işleyip m. 135 riskine maruz kalan süreçlerde %50 artırımlı ceza.",
        ),
        "SUBJECT_TO_ENFORCEMENT_BY": (
            None,
            "ProcessingActivity",
            "PublicAuthority",
            "[Inferred - Stage 3 Chained] Uyum açığı bulunan bir sürecin maruz kaldığı yaptırıma göre yetkili denetim/yargı merciine bağlanması.",
        ),
        "BOUND_BY_PRECEDENT": (
            None,
            "ProcessingActivity",
            "BoardDecision",
            "[Inferred - Stage 2 Chained] Bir sürecin tabi olduğu zorunlu yükümlülük veya maddenin yorumlandığı Kurul İlke Kararına bağlanması.",
        ),
        "JOINTLY_LIABLE_FOR": (
            None,
            "DataProcessor",
            "Obligation",
            "[Inferred] KVKK m. 12/2 uyarınca veri işleyenin veri güvenliği tedbirlerinde veri sorumlusu ile müşterek sorumluluğu.",
        ),
        "IMPACTS_IF_AMENDED": (
            "NORMATIVE_DEPENDENCY",
            "Article",
            "Article",
            "[Inferred - Transitive] Çok adımlı REFERS_TO zinciri (2–5 hop) üzerinden bir madde değişikliğinin dolaylı etkilediği bağlı maddeler.",
        ),
        "DERIVES_AUTHORITY_FROM": (
            "NORMATIVE_DEPENDENCY",
            "SecondaryLegislation",
            "Constitution",
            "[Inferred - Transitive] BASED_ON + GROUNDED_IN geçişliliğiyle tüm ikincil mevzuat ve Kurul kararlarının anayasal dayanağı.",
        ),
        # --- Wikidata External KB Relationships (all tagged with source: "wikidata") ---
        "WD_APPLIES_TO_JURISDICTION": (
            "EXTERNAL_KB_LINK",
            None,
            "ExternalEntity",
            "[Wikidata P1001/P17] Bir mevzuat veya kurumun Wikidata'da tanımlı yetki/ülke alanı.",
        ),
        "WD_HEADQUARTERED_IN": (
            "EXTERNAL_KB_LINK",
            "PublicAuthority",
            "ExternalEntity",
            "[Wikidata P159] Bir kamu veya uluslararası kurumun Wikidata'daki merkez şehri.",
        ),
        "WD_REPLACES": (
            "EXTERNAL_KB_LINK",
            "LegalDocument",
            None,
            "[Wikidata P1365] Bir yasal düzenlemenin Wikidata'ya göre yürürlükten kaldırdığı/yerine geçtiği önceki düzenleme.",
        ),
        "WD_PART_OF": (
            "EXTERNAL_KB_LINK",
            None,
            "ExternalEntity",
            "[Wikidata P361/P279] Bir kurumun veya hukuki kavramın Wikidata'daki üst sınıfı veya parçası olduğu yapı.",
        ),
    }

    for prop_name, (super_prop, dom, rng, comment) in properties.items():
        prop_uri = KVKK[prop_name]
        g.add((prop_uri, RDF.type, RDF.Property))
        g.add((prop_uri, RDFS.label, Literal(prop_name)))
        g.add((prop_uri, RDFS.comment, Literal(comment)))
        if super_prop:
            g.add((prop_uri, RDFS.subPropertyOf, KVKK[super_prop]))
        if dom:
            g.add((prop_uri, RDFS.domain, KVKK[dom]))
        if rng:
            g.add((prop_uri, RDFS.range, KVKK[rng]))

    return g


def main() -> None:
    OUTPUT_TTL.parent.mkdir(parents=True, exist_ok=True)
    g = build_kvkk_ontology()
    g.serialize(destination=str(OUTPUT_TTL), format="turtle")
    print(f"[OK] Serialized scaled RDFS ontology to: {OUTPUT_TTL}")
    print(f"     Total RDF triples : {len(g)}")
    print(f"     rdfs:Class count  : {len(list(g.subjects(RDF.type, RDFS.Class)))}")
    print(f"     rdfs:subClassOf   : {len(list(g.triples((None, RDFS.subClassOf, None))))}")
    print(f"     rdf:Property count: {len(list(g.subjects(RDF.type, RDF.Property)))}")
    print(f"     rdfs:subPropertyOf: {len(list(g.triples((None, RDFS.subPropertyOf, None))))}")
    print(f"     rdfs:domain count : {len(list(g.triples((None, RDFS.domain, None))))}")
    print(f"     rdfs:range count  : {len(list(g.triples((None, RDFS.range, None))))}")


if __name__ == "__main__":
    main()

// ============================================================================
// INF 528 - Final Project - Complete Self-Contained Neo4j Cypher Export
// Domain: Full-Scale Turkish Personal Data Protection Law (6698 KVKK) KG
//
// Contents:
//   Section A : Scaled LPG (105 domain nodes, 216 explicit relationships)
//   Section B : RDFS Ontology Definitions (40 Classes, 42 Properties, subClassOf, subPropertyOf, domain, range)
//   Section C : INSTANCE_OF links + 8 Chained Cypher Inference Rules (145 inferred:true rels)
//   Section D : Wikidata External KB Enrichment (15 QIDs, 14 :ExternalEntity, 19 source:'wikidata' rels)
//   Section E : 22 Neo4j Range Indexes for Query Performance Optimization
// ============================================================================

// ==================== SECTION A: SCALED LPG CONSTRUCTION ====================
// ============================================================================
// INF 528 - Final Project - Task 1: Scaled Labeled Property Graph (LPG)
// Domain: Full-Scale Turkish Personal Data Protection Law (6698 KVKK) Ecosystem
// Domain Nodes: 105 | Explicit Relationships: 215+
// Scaling from Assignment #4: 62 -> 105 domain nodes, 107 -> 215+ explicit rels
// Note: Pure LPG stage — NO ontology classes, NO inferred rels, NO Wikidata yet.
// ============================================================================

// --- 1. Legislation & Normative Documents (12 nodes) ---
CREATE (doc_anayasa:Constitution {
    id: "doc_anayasa",
    name: "Türkiye Cumhuriyeti Anayasası",
    lawNo: "2709",
    year: 1982,
    hierarchyRank: 1
})
CREATE (doc_kvkk:Statute {
    id: "doc_kvkk",
    name: "6698 Sayılı Kişisel Verilerin Korunması Kanunu",
    lawNo: "6698",
    year: 2016,
    hierarchyRank: 2
})
CREATE (doc_tck:Statute {
    id: "doc_tck",
    name: "5237 Sayılı Türk Ceza Kanunu",
    lawNo: "5237",
    year: 2004,
    hierarchyRank: 2
})
CREATE (doc_kanun_7499:AmendmentLaw {
    id: "doc_kanun_7499",
    name: "7499 Sayılı Kanun (2024 KVKK Reform Kanunu / 8. Yargı Paketi)",
    lawNo: "7499",
    year: 2024,
    hierarchyRank: 2
})
CREATE (doc_verbis_yon:Regulation {
    id: "doc_verbis_yon",
    name: "Veri Sorumluları Sicili Hakkında Yönetmelik",
    year: 2017,
    hierarchyRank: 3
})
CREATE (doc_silme_yon:Regulation {
    id: "doc_silme_yon",
    name: "Kişisel Verilerin Silinmesi, Yok Edilmesi veya Anonim Hale Getirilmesi Hakkında Yönetmelik",
    year: 2017,
    hierarchyRank: 3
})
CREATE (doc_aktarim_yon:Regulation {
    id: "doc_aktarim_yon",
    name: "Kişisel Verilerin Yurt Dışına Aktarılmasına İlişkin Usul ve Esaslar Hakkında Yönetmelik",
    year: 2024,
    hierarchyRank: 3
})
CREATE (doc_aydinlatma_teb:Communique {
    id: "doc_aydinlatma_teb",
    name: "Aydınlatma Yükümlülüğünün Yerine Getirilmesinde Uyulacak Usul ve Esaslar Hakkında Tebliğ",
    year: 2018,
    hierarchyRank: 4
})
CREATE (doc_basvuru_teb:Communique {
    id: "doc_basvuru_teb",
    name: "Veri Sorumlusuna Başvuru Usul ve Esasları Hakkında Tebliğ",
    year: 2018,
    hierarchyRank: 4
})
CREATE (doc_gdpr:InternationalInstrument {
    id: "doc_gdpr",
    name: "Avrupa Birliği Genel Veri Koruma Tüzüğü (GDPR — (AB) 2016/679)",
    lawNo: "2016/679",
    year: 2016,
    hierarchyRank: 5
})
CREATE (doc_coe_108:InternationalInstrument {
    id: "doc_coe_108",
    name: "Avrupa Konseyi 108 Sayılı Veri Koruma Sözleşmesi",
    lawNo: "ETS 108",
    year: 1981,
    hierarchyRank: 5
})
CREATE (doc_eu_dir_95_46:InternationalInstrument {
    id: "doc_eu_dir_95_46",
    name: "Avrupa Birliği 95/46/EC Sayılı Veri Koruma Direktifi",
    lawNo: "95/46/EC",
    year: 1995,
    hierarchyRank: 5
})

// --- 2. Legal Articles (36 nodes) ---
CREATE (art_anayasa_20:Article {
    id: "art_anayasa_20",
    name: "Anayasa Madde 20",
    articleNo: 20,
    topic: "Temel Hak",
    summary: "Kişisel verilerin korunmasını isteme hakkını anayasal güvence altına alır; işleme usul ve esaslarının kanunla düzenleneceğini öngörür.",
    clauses: [
        "m. 20/3: Herkes kendisiyle ilgili kişisel verilerin korunmasını isteme hakkına sahiptir; bilgilendirilme, erişim, düzeltme/silme ve amaca uygun kullanım denetimi bu hakka dahildir.",
        "m. 20/3 (Kanunilik): Kişisel veriler ancak kanunda öngörülen hallerde veya kişinin açık rızasıyla işlenebilir; esas ve usuller kanunla düzenlenir."
    ]
})
CREATE (art_anayasa_124:Article {
    id: "art_anayasa_124",
    name: "Anayasa Madde 124",
    articleNo: 124,
    topic: "Yönetmelik Yetkisi",
    summary: "Cumhurbaşkanı, bakanlıklar ve kamu tüzel kişilerinin görev alanlarına giren kanunların uygulanmasını sağlamak üzere yönetmelik çıkarma yetkisini düzenler.",
    clauses: [
        "m. 124/1: Kamu tüzel kişileri (KVKK Kurumu dahil) kanunların uygulanmasını göstermek ve bunlara aykırı olmamak şartıyla yönetmelik çıkarabilir."
    ]
})
CREATE (art_kvkk_1:Article {
    id: "art_kvkk_1",
    name: "KVKK Madde 1",
    articleNo: 1,
    topic: "Amaç",
    summary: "Kişisel verilerin işlenmesinde başta özel hayatın gizliliği olmak üzere kişilerin temel hak ve özgürlüklerini korumayı ve veri işleyenlerin yükümlülüklerini düzenlemeyi amaçlar.",
    clauses: [
        "m. 1/1: Özel hayatın gizliliği ve temel hakların korunması ile gerçek ve tüzel kişilerin veri işleme yükümlülüklerinin belirlenmesi."
    ]
})
CREATE (art_kvkk_2:Article {
    id: "art_kvkk_2",
    name: "KVKK Madde 2",
    articleNo: 2,
    topic: "Kapsam",
    summary: "Kanunun kişisel verisi işlenen gerçek kişiler ile verileri otomatik veya veri kayıt sistemi parçası olarak işleyen gerçek ve tüzel kişilere uygulanacağını belirtir.",
    clauses: [
        "m. 2/1: Yalnızca gerçek kişilerin kişisel verileri koruma kapsamındadır; tamamen/kısmen otomatik veya veri kayıt sisteminin parçası olan otomatik olmayan işlemeler dahildir."
    ]
})
CREATE (art_kvkk_3:Article {
    id: "art_kvkk_3",
    name: "KVKK Madde 3",
    articleNo: 3,
    topic: "Tanımlar",
    summary: "Kişisel veri, ilgili kişi (gerçek kişi), veri sorumlusu, veri işleyen ve açık rıza kavramlarını tanımlar.",
    clauses: [
        "m. 3/1-a..ı: Açık rıza, anonim hale getirme, ilgili kişi (gerçek kişi), kişisel veri, Kurul, Kurum, veri işleyen, veri kayıt sistemi ve veri sorumlusu tanımları."
    ]
})
CREATE (art_kvkk_4:Article {
    id: "art_kvkk_4",
    name: "KVKK Madde 4",
    articleNo: 4,
    topic: "Genel İlkeler",
    summary: "Veri işlemenin beş temel ilkesini belirler: hukuka ve dürüstlüğe uygunluk, doğruluk/güncellik, belirli-açık-meşru amaç, amaçla bağlantılı-sınırlı-ölçülü olma ve gerekli süre kadar muhafaza.",
    clauses: [
        "m. 4/2-a,b,c: Hukuka ve dürüstlük kurallarına uygunluk; doğru ve gerektiğinde güncel olma; belirli, açık ve meşru amaçlar için işlenme.",
        "m. 4/2-ç,d: İşlendikleri amaçla bağlantılı, sınırlı ve ölçülü olma (ölçülülük ilkesi); mevzuatta öngörülen veya amaç için gerekli süre kadar muhafaza edilme."
    ]
})
CREATE (art_kvkk_5:Article {
    id: "art_kvkk_5",
    name: "KVKK Madde 5",
    articleNo: 5,
    topic: "İşleme Şartları",
    summary: "Standart kişisel verilerin açık rıza ile veya m. 5/2'deki kanuni sebeplerle işlenmesini düzenler.",
    clauses: [
        "m. 5/1: İlgili kişinin açık rızası genel işleme şartıdır.",
        "m. 5/2-a: Kanunlarda açıkça öngörülmesi.",
        "m. 5/2-b: Fiili imkansızlık nedeniyle rızasını açıklayamayacak kişinin veya başkasının hayatı/beden bütünlüğü.",
        "m. 5/2-c: Bir sözleşmenin kurulması veya ifasıyla doğrudan doğruya ilgili olması.",
        "m. 5/2-ç: Veri sorumlusunun hukuki yükümlülüğünü yerine getirebilmesi için zorunlu olması.",
        "m. 5/2-d: İlgili kişinin kendisi tarafından alenileştirilmiş olması.",
        "m. 5/2-e: Bir hakkın tesisi, kullanılması veya korunması için veri işlemenin zorunlu olması.",
        "m. 5/2-f: Temel hak ve özgürlüklere zarar vermemek kaydıyla veri sorumlusunun meşru menfaati."
    ]
})
CREATE (art_kvkk_6:Article {
    id: "art_kvkk_6",
    name: "KVKK Madde 6",
    articleNo: 6,
    topic: "Özel Nitelikli Kişisel Veriler",
    summary: "Hassas verileri özel nitelikli sayar; 2024 (7499 s.K.) sonrası m. 6/3 sınırlı şartlarını ve m. 6/4 yeterli önlemlerini öngörür.",
    clauses: [
        "m. 6/1: Irk, etnik köken, siyasi düşünce, din, sağlık, cinsel hayat, ceza mahkumiyeti, biyometrik ve genetik veriler.",
        "m. 6/3 (2024 değişikliği): Açık rıza, kanunlarda açıkça öngörülme, fiili imkansızlık, alenileştirme, hakkın tesisi/korunması, kamu sağlığı ve tıbbi teşhis/tedavi (sır saklama yükümlüleri), istihdam/SGK/iş güvenliği yükümlülükleri.",
        "m. 6/4: Kurul tarafından belirlenen yeterli ek güvenlik önlemlerinin alınması zorunludur (Kurul Kararı 2018/10)."
    ]
})
CREATE (art_kvkk_7:Article {
    id: "art_kvkk_7",
    name: "KVKK Madde 7",
    articleNo: 7,
    topic: "Silme ve Yok Etme",
    summary: "İşleme sebebi ortadan kalkan kişisel verilerin resen veya talep üzerine silinmesi, yok edilmesi veya anonimleştirilmesini düzenler.",
    clauses: [
        "m. 7/1: İşleme şartlarının tamamı ortadan kalkınca resen veya ilgili kişinin talebiyle imha/anonimleştirme zorunludur.",
        "m. 7/3: Usul ve esaslar Silme, Yok Etme veya Anonim Hale Getirme Yönetmeliği ile belirlenir.",
        "Yaptırım bağlantısı: Süre dolmasına rağmen yok etmeme fiili m. 17/2 atfıyla TCK m. 138 suçunu doğurur."
    ]
})
CREATE (art_kvkk_8:Article {
    id: "art_kvkk_8",
    name: "KVKK Madde 8",
    articleNo: 8,
    topic: "Yurt İçi Aktarım",
    summary: "Kişisel verilerin Türkiye içinde üçüncü kişilere aktarılmasını m. 5 ve m. 6 şartlarına bağlar.",
    clauses: [
        "m. 8/1: Açık rıza ile yurt içi aktarım.",
        "m. 8/2: m. 5/2 şartları veya yeterli önlemlerle m. 6/3 şartları varsa açık rıza aranmaksızın aktarım."
    ]
})
CREATE (art_kvkk_9:Article {
    id: "art_kvkk_9",
    name: "KVKK Madde 9",
    articleNo: 9,
    topic: "Yurt Dışı Aktarım",
    summary: "2024 (7499 s.K.) ile üç kademeli yurt dışı aktarım rejimi kurar.",
    clauses: [
        "1. Kademe (m. 9/1-3): Yeterlilik kararı bulunan ülke, sektör veya uluslararası kuruluşa aktarım.",
        "2. Kademe (m. 9/4 — Uygun Güvenceler): Uluslararası sözleşme niteliğinde olmayan anlaşma + Kurul izni; Bağlayıcı Şirket Kuralları (BCR) + Kurul onayı; Standart Sözleşme; Yazılı Taahhütname + Kurul izni.",
        "Bildirim Kuralı (m. 9/5 & Yönetmelik m. 14/5): İmzalanan Standart Sözleşme 5 iş günü içinde Kuruma bildirilir (ihlalinde m. 18/1-d: 50.000–1.000.000 TL taban idari para cezası).",
        "3. Kademe (m. 9/6 — Arızi İstisnalar): Süreklilik arz etmeyen istisnai hallerde bilgilendirilmiş açık rıza, sözleşmenin ifası, üstün kamu yararı vb.",
        "Anayasal/Kanuni Dayanak: Anayasa m. 20/3 ve m. 124 ile KVKK m. 9/11 ve m. 22/1-e; AB GDPR m. 46 ile uyumlu."
    ]
})
CREATE (art_kvkk_10:Article {
    id: "art_kvkk_10",
    name: "KVKK Madde 10",
    articleNo: 10,
    topic: "Aydınlatma Yükümlülüğü",
    summary: "Veri sorumlusunun veri elde edilirken ilgili kişiyi bilgilendirme yükümlülüğünü düzenler.",
    clauses: [
        "m. 10/1-a..e: Veri sorumlusunun kimliği, işleme amacı, aktarım alıcıları/amacı, toplama yöntemi ve hukuki sebebi, m. 11 hakları bildirilmelidir.",
        "İhlal yaptırımı: KVKK m. 18/1-a (5.000–100.000 TL kanun taban aralığı)."
    ]
})
CREATE (art_kvkk_11:Article {
    id: "art_kvkk_11",
    name: "KVKK Madde 11",
    articleNo: 11,
    topic: "İlgili Kişinin Hakları",
    summary: "İlgili kişinin (gerçek kişi) veri sorumlusuna başvurarak kullanabileceği tüm temel hakları sayar.",
    clauses: [
        "m. 11/1-a,b,c: İşlenip işlenmediğini öğrenme, bilgi talep etme, işleme amacını ve amaca uygun kullanımı öğrenme.",
        "m. 11/1-ç: Yurt içinde veya yurt dışında aktarıldığı üçüncü kişileri bilme.",
        "m. 11/1-d,e: Eksik/yanlış verinin düzeltilmesini ve m. 7 şartlarında silinmesini/yok edilmesini isteme.",
        "m. 11/1-f: (d) ve (e) kapsamındaki işlemlerin aktarım yapılan üçüncü kişilere bildirilmesini isteme.",
        "m. 11/1-g,ğ: Münhasıran otomatik sistemlerle analiz sonucu aleyhe sonuca itiraz etme ve kanuna aykırı işleme zararının giderilmesini talep etme."
    ]
})
CREATE (art_kvkk_12:Article {
    id: "art_kvkk_12",
    name: "KVKK Madde 12",
    articleNo: 12,
    topic: "Veri Güvenliği ve İhlal Bildirimi",
    summary: "Teknik/idari veri güvenliği tedbirleri, veri işleyenle müşterek sorumluluk ve 72 saat ihlal bildirimini düzenler.",
    clauses: [
        "m. 12/1: Hukuka aykırı işlemeyi ve erişimi önleme, muhafazayı sağlama için her türlü teknik ve idari tedbir.",
        "m. 12/2: Veri sorumlusu, verilerin kendi adına Veri İşleyen tarafından işlenmesi halinde m. 12/1 teknik ve idari tedbirlerin alınmasında veri işleyenle müştereken sorumludur.",
        "m. 12/5 & Kurul Kararı 2019/10: Hukuka aykırı erişim/sızıntı halinde en kısa sürede (en geç 72 saat içinde) Kurula ve ilgili kişiye bildirim yapma görevi öncelikle veri sorumlusuna aittir.",
        "İhlal yaptırımı: KVKK m. 18/1-b (15.000–1.000.000 TL kanun taban aralığı)."
    ]
})
CREATE (art_kvkk_13:Article {
    id: "art_kvkk_13",
    name: "KVKK Madde 13",
    articleNo: 13,
    topic: "Veri Sorumlusuna Başvuru",
    summary: "İlgili kişinin m. 11 hakları için önce veri sorumlusuna zorunlu başvurusunu düzenler.",
    clauses: [
        "m. 13/1: Kurula şikayet öncesi veri sorumlusuna yazılı veya Kurulca belirlenen yöntemlerle başvuru zorunludur.",
        "m. 13/2: Veri sorumlusu talebi en kısa sürede ve en geç 30 gün içinde ücretsiz sonuçlandırır (Başvuru Tebliği m. 5)."
    ]
})
CREATE (art_kvkk_14:Article {
    id: "art_kvkk_14",
    name: "KVKK Madde 14",
    articleNo: 14,
    topic: "Kurula Şikayet",
    summary: "Başvurunun reddi, yetersiz yanıt veya süresinde cevap verilmemesi halinde Kurula şikayet usulünü düzenler.",
    clauses: [
        "m. 14/1: İlgili kişi, cevabı öğrendiği tarihten itibaren 30 gün ve her halde başvuru tarihinden itibaren 60 gün içinde Kurula şikayette bulunabilir.",
        "m. 14/2: m. 13 başvuru yolu tüketilmeden şikayet yoluna gidilemez.",
        "m. 14/3: Kişilik hakları ihlal edilenlerin genel hükümlere göre yargı yoluyla tazminat talep hakkı saklıdır."
    ]
})
CREATE (art_kvkk_15:Article {
    id: "art_kvkk_15",
    name: "KVKK Madde 15",
    articleNo: 15,
    topic: "Şikayet Üzerine veya Resen İnceleme",
    summary: "Kurulun şikayet üzerine veya resen yaptığı inceleme usulünü ve kararların 30 gün içinde yerine getirilmesini düzenler.",
    clauses: [
        "m. 15/1: Kurul, şikayet üzerine veya ihlal iddiasını öğrenmesi durumunda resen gerekli incelemeyi yapar.",
        "m. 15/4: 60 gün içinde Kurulca cevap verilmezse talep reddedilmiş sayılır.",
        "m. 15/5: İhlal tespitinde Kurulun giderim kararları tebliğden itibaren gecikmeksizin ve en geç 30 gün içinde yerine getirilir (ihlalinde m. 18/1-c)."
    ]
})
CREATE (art_kvkk_16:Article {
    id: "art_kvkk_16",
    name: "KVKK Madde 16",
    articleNo: 16,
    topic: "VERBİS",
    summary: "Veri Sorumluları Siciline (VERBİS) kayıt yükümlülüğünü ve istisna kriterlerini düzenler.",
    clauses: [
        "m. 16/2: İstisna kapsamı dışındaki veri sorumluları (yıllık çalışan >50 veya mali bilanço eşiğini aşanlar, yurt dışı yerleşik veri sorumluları, kamu kurumları veya ana faaliyeti özel nitelikli veri işleme olanlar) veri işlemeye başlamadan önce VERBİS'e kayıt olur.",
        "İhlal yaptırımı: KVKK m. 18/1-ç (20.000–1.000.000 TL kanun taban aralığı)."
    ]
})
CREATE (art_kvkk_17:Article {
    id: "art_kvkk_17",
    name: "KVKK Madde 17",
    articleNo: 17,
    topic: "Suçlar",
    summary: "Kişisel verilere ilişkin suçlarda 5237 sayılı TCK m. 135–140 hükümlerine ve m. 7 ihlalinde TCK m. 138'e atıf yapar.",
    clauses: [
        "m. 17/1: Kişisel verilere ilişkin suçlar bakımından TCK m. 135–140 uygulanır (yargılama yetkisi ceza mahkemelerine aittir; KVKK Kurulu hapis cezası veremez).",
        "m. 17/2: KVKK m. 7'ye aykırı olarak verileri silmeyen veya anonim hale getirmeyenler TCK m. 138 uyarınca cezalandırılır.",
        "Tüzel kişi kuralı (TCK m. 20 & m. 140): Şirket tüzel kişiliğine hapis cezası verilemez; sorumlu gerçek kişiler yargılanır, tüzel kişi hakkında TCK m. 140/60 güvenlik tedbirleri uygulanır."
    ]
})
CREATE (art_kvkk_18:Article {
    id: "art_kvkk_18",
    name: "KVKK Madde 18",
    articleNo: 18,
    topic: "Kabahatler ve İdari Para Cezaları",
    summary: "KVKK Kurulunun uygulayabileceği idari para cezası bentlerini ve 2024 sonrası idare mahkemesi itiraz yolunu düzenler.",
    clauses: [
        "m. 18/1-a (Aydınlatma — m. 10): 5.000 TL – 100.000 TL (kanun taban tutarı; her yıl yeniden değerlemeye tabidir).",
        "m. 18/1-b (Veri güvenliği — m. 12): 15.000 TL – 1.000.000 TL.",
        "m. 18/1-c (Kurul kararlarını yerine getirmeme — m. 15): 25.000 TL – 1.000.000 TL.",
        "m. 18/1-ç (VERBİS kayıt/bildirim — m. 16): 20.000 TL – 1.000.000 TL.",
        "m. 18/1-d (Standart sözleşme 5 iş günü bildirimi — m. 9/5, 2024): 50.000 TL – 1.000.000 TL.",
        "m. 18/3 (2024 — 7499 s.K.): Kurulca verilen idari para cezalarına karşı İdare Mahkemelerinde dava açılabilir; kamu kurumlarında disiplin hükümleri uygulanır."
    ]
})
CREATE (art_kvkk_19:Article {
    id: "art_kvkk_19",
    name: "KVKK Madde 19",
    articleNo: 19,
    topic: "Kurumun Kuruluşu ve Statüsü",
    summary: "Kişisel Verileri Koruma Kurumunun idari/mali özerkliğini, kamu tüzel kişiliğini, Ankara merkezini ve Adalet Bakanlığı ile ilişkisini düzenler.",
    clauses: [
        "m. 19/1: Kamu tüzel kişiliğini haiz, idari ve mali özerkliğe sahip Kişisel Verileri Koruma Kurumu kurulmuştur.",
        "m. 19/2: Kurum, Adalet Bakanlığı ile ilişkilidir ve merkezi Ankara'dadır."
    ]
})
CREATE (art_kvkk_21:Article {
    id: "art_kvkk_21",
    name: "KVKK Madde 21",
    articleNo: 21,
    topic: "Kurulun Oluşumu",
    summary: "Kişisel Verileri Koruma Kurulunun 9 üyeden oluştuğunu ve 5 üyenin TBMM, 4 üyenin Cumhurbaşkanınca seçildiğini düzenler.",
    clauses: [
        "m. 21/1-2: Kurul, 5'i TBMM ve 4'ü Cumhurbaşkanı tarafından seçilen toplam 9 üyeden oluşur; görev süresi 4 yıldır."
    ]
})
CREATE (art_kvkk_22:Article {
    id: "art_kvkk_22",
    name: "KVKK Madde 22",
    articleNo: 22,
    topic: "Kurulun Görev ve Yetkileri",
    summary: "Kurulun düzenleyici işlem çıkarma, yeterlilik kararı verme, özel nitelikli veri önlemlerini belirleme ve idari para cezası verme yetkilerini sayar.",
    clauses: [
        "m. 22/1-ç,d,e: Özel nitelikli veriler için yeterli önlemleri belirlemek, VERBİS'i tutmak, düzenleyici işlemleri (yönetmelik/tebliğ/ilke kararı) yapmak ve idari yaptırımlara karar vermek."
    ]
})
CREATE (art_kvkk_28:Article {
    id: "art_kvkk_28",
    name: "KVKK Madde 28",
    articleNo: 28,
    topic: "İstisnalar",
    summary: "Kanunun tamamen (m. 28/1) veya kısmen (m. 28/2) uygulanmayacağı istisna hallerini düzenler.",
    clauses: [
        "m. 28/1 (Tam istisna): Gerçek kişilerin tamamen kendisi veya aynı konutta yaşayan aile fertleriyle ilgili faaliyetleri; resmi istatistik/anonim araştırma; milli savunma/güvenlik istihbaratı; yargı/infaz makamları işlemleri; ifade/sanat/bilim özgürlüğü.",
        "m. 28/2 (Kısmi istisna — m. 10, 11, 16 uygulanmaz): Suç önleme/soruşturma; ilgili kişinin alenileştirdiği veriler; kamu denetim/disiplin görevleri; bütçe/vergi mali çıkarları."
    ]
})
CREATE (art_tck_135:Article {
    id: "art_tck_135",
    name: "TCK Madde 135",
    articleNo: 135,
    topic: "Hukuka Aykırı Kaydetme Suçu",
    summary: "Kişisel verileri hukuka aykırı kaydedenlere 1–3 yıl hapis; özel nitelikli veride %50 artırım öngörür.",
    clauses: [
        "TCK m. 135/1: Hukuka aykırı kişisel veri kaydı: 1 yıldan 3 yıla kadar hapis.",
        "TCK m. 135/2: Özel nitelikli veriler (siyasi/dini görüş, ırk, sağlık, biyometrik vb.) konusunda ceza yarı oranında (%50) artırılır (1,5 – 4,5 yıl).",
        "TCK m. 137: Kamu görevlisinin yetkisini kötüye kullanması veya meslek/sanat kolaylığıyla işlenmesinde ceza yarı oranında artırılır."
    ]
})
CREATE (art_tck_136:Article {
    id: "art_tck_136",
    name: "TCK Madde 136",
    articleNo: 136,
    topic: "Hukuka Aykırı Verme veya Ele Geçirme Suçu",
    summary: "Kişisel verileri hukuka aykırı olarak başkasına veren, yayan veya ele geçiren kişiye 2–4 yıl hapis cezası öngörür.",
    clauses: [
        "TCK m. 136/1: Hukuka aykırı verme, yayma veya ele geçirme: 2 yıldan 4 yıla kadar hapis.",
        "TCK m. 137: Nitelikli hallerde (kamu görevlisi/meslek kolaylığı) ceza yarı oranında artırılır."
    ]
})
CREATE (art_tck_137:Article {
    id: "art_tck_137",
    name: "TCK Madde 137",
    articleNo: 137,
    topic: "Nitelikli Haller",
    summary: "TCK m. 135 ve m. 136 suçlarının kamu görevlisi veya belirli bir meslek/sanat kolaylığıyla işlenmesi halinde cezanın %50 artırılmasını düzenler.",
    clauses: [
        "TCK m. 137/1-a,b: Kamu görevlisi tarafından görevin verdiği yetkiyi kötüye kullanmak suretiyle veya belli bir meslek/sanatın sağladığı kolaylıktan yararlanarak işlenmesi halinde ceza yarı oranında artırılır."
    ]
})
CREATE (art_tck_138:Article {
    id: "art_tck_138",
    name: "TCK Madde 138",
    articleNo: 138,
    topic: "Verileri Yok Etmeme Suçu",
    summary: "Kanunun belirlediği süreler geçmesine rağmen verileri yok etmeyenlere 1–2 yıl hapis cezası öngörür.",
    clauses: [
        "TCK m. 138/1: Süresi dolan verileri sistem içinde yok etmeme: 1 yıldan 2 yıla kadar hapis (KVKK m. 17/2 atfı).",
        "TCK m. 138/2: CMK uyarınca ortadan kaldırılması gereken veriler söz konusuysa ceza bir kat artırılır."
    ]
})
CREATE (art_tck_139:Article {
    id: "art_tck_139",
    name: "TCK Madde 139",
    articleNo: 139,
    topic: "Şikayet Koşulu (Resen Soruşturma)",
    summary: "TCK m. 135, 136 ve 138 kişisel veri suçlarının soruşturulması ve kovuşturulmasının şikayete tabi olmadığını belirtir.",
    clauses: [
        "TCK m. 139/1: Kişisel verilerin kaydedilmesi (m. 135), verileri hukuka aykırı olarak verme veya ele geçirme (m. 136) ve verileri yok etmeme (m. 138) suçları şikayete bağlı değildir; savcılıkça resen soruşturulur."
    ]
})
CREATE (art_tck_140:Article {
    id: "art_tck_140",
    name: "TCK Madde 140",
    articleNo: 140,
    topic: "Tüzel Kişiler Hakkında Güvenlik Tedbiri",
    summary: "TCK m. 135–138 suçları dolayısıyla tüzel kişiler hakkında hapis cezası değil, TCK m. 60 kapsamındaki güvenlik tedbirlerinin uygulanacağını düzenler.",
    clauses: [
        "TCK m. 140/1: Bu bölümdeki suçların işlenmesi dolayısıyla tüzel kişiler hakkında bunlara özgü güvenlik tedbirlerine (iznin iptali, müsadere — TCK m. 60) hükmolunur; ceza sorumluluğu şahsi olduğundan hapis sorumlu gerçek kişilere verilir (TCK m. 20)."
    ]
})
CREATE (art_aydinlatma_teb_4:Article {
    id: "art_aydinlatma_teb_4",
    name: "Aydınlatma Tebliği Madde 4",
    articleNo: 4,
    topic: "Aydınlatma Kapsamı",
    summary: "Aydınlatma metinlerinde yer alması zorunlu asgari bilgi unsurlarını ve usul kurallarını detaylandırır.",
    clauses: [
        "Tebliğ m. 4 & m. 5: Veri sorumlusunun kimliği, amaç, aktarım, hukuki sebep, toplama yöntemi ve m. 11 hakları açık, anlaşılır ve sade dille, açık rıza metninden ayrı olarak sunulmalıdır."
    ]
})
CREATE (art_basvuru_teb_5:Article {
    id: "art_basvuru_teb_5",
    name: "Başvuru Tebliği Madde 5",
    articleNo: 5,
    topic: "Başvuru Usul ve Kanalları",
    summary: "İlgili kişinin veri sorumlusuna başvurabileceği resmi kanalları (yazılı, KEP, e-imza, mobil imza) ve kimlik teyit kurallarını düzenler.",
    clauses: [
        "Tebliğ m. 5: İlgili kişi başvurularını Türkçe olarak yazılı, kayıtlı elektronik posta (KEP), güvenli elektronik imza, mobil imza veya sistemde kayıtlı e-posta üzerinden iletir; veri sorumlusu en geç 30 gün içinde yanıtlar."
    ]
})
CREATE (art_verbis_yon_5:Article {
    id: "art_verbis_yon_5",
    name: "VERBİS Yönetmeliği Madde 5",
    articleNo: 5,
    topic: "Sicile Kayıt Usulü",
    summary: "Veri sorumlularının VERBİS kayıt, bildirim ve güncelleme süreleri ile teknik usullerini düzenler.",
    clauses: [
        "Yönetmelik m. 5: Kayıt yükümlülüğü altındaki veri sorumluları işleme başlamadan önce kayıt olur; değişiklikleri 7 gün içinde günceller."
    ]
})
CREATE (art_silme_yon_7:Article {
    id: "art_silme_yon_7",
    name: "Silme Yönetmeliği Madde 7",
    articleNo: 7,
    topic: "Periyodik İmha Esasları",
    summary: "Veri sorumlularının saklama ve imha politikasına uygun olarak periyodik silme, yok etme ve anonimleştirme esaslarını belirler.",
    clauses: [
        "Yönetmelik m. 7: İşleme şartları ortadan kalkan veriler resen veya talep üzerine silinir/yok edilir/anonimleştirilir.",
        "Yönetmelik m. 11–12: Periyodik imha süresi en fazla 6 aydır; ilgili kişinin talebi halinde imha en geç 30 gün içinde tamamlanır."
    ]
})
CREATE (art_aktarim_yon_10:Article {
    id: "art_aktarim_yon_10",
    name: "Yurt Dışı Aktarım Yönetmeliği Madde 10",
    articleNo: 10,
    topic: "Uygun Güvenceler ve Standart Sözleşme",
    summary: "Yeterlilik kararı yoksa uygun güvenceleri (m. 10) ve standart sözleşmenin 5 iş günü içinde bildirimini (m. 14/5 & KVKK m. 9/5) düzenler.",
    clauses: [
        "Yönetmelik m. 3 (Dayanak): 6698 sayılı KVKK m. 9/11 ve m. 22/1-e ile Anayasa m. 20/3 ve m. 124'e dayanır.",
        "Yönetmelik m. 10: Uygun güvenceler (anlaşma, BCR, Standart Sözleşme, yazılı taahhütname).",
        "Yönetmelik m. 14/5 & KVKK m. 9/5: İmzalanan Standart Sözleşme 5 iş günü içinde Kuruma bildirilir; bildirim ihlali KVKK m. 18/1-d (50.000–1.000.000 TL) yaptırımına tabidir."
    ]
})
CREATE (art_gdpr_46:Article {
    id: "art_gdpr_46",
    name: "GDPR Madde 46",
    articleNo: 46,
    topic: "Uygun Güvencelerle Yurt Dışı Aktarım (AB Referansı)",
    summary: "AB GDPR kapsamında yeterlilik kararı yokluğunda Standart Sözleşme Maddeleri (SCC) ve BCR ile yurt dışı veri aktarımını düzenler; 2024 KVKK m. 9 reformunun temel modelidir.",
    clauses: [
        "GDPR Art. 46: Yeterlilik kararı olmadan uluslararası aktarım için uygun güvenceler (BCR, Standart Sözleşme Maddeleri / SCC, davranış kuralları)."
    ]
})

// --- 3. KVKK Board Principle Decisions (5 nodes — NEW CLASS :BoardDecision) ---
CREATE (dec_2018_10:BoardDecision {
    id: "dec_2018_10",
    name: "Kurul Kararı 2018/10 (Özel Nitelikli Veriler İçin Yeterli Önlemler)",
    decisionNo: "2018/10",
    year: 2018,
    summary: "Özel nitelikli kişisel veriler için ayrı politika, şifreleme, iki faktörlü doğrulama, yetki matrisi ve fiziksel güvenlik tedbirlerini zorunlu kılar."
})
CREATE (dec_2019_10:BoardDecision {
    id: "dec_2019_10",
    name: "Kurul Kararı 2019/10 (72 Saat Veri İhlali Bildirim Usulü)",
    decisionNo: "2019/10",
    year: 2019,
    summary: "Veri ihlalinin öğrenilmesinden itibaren gecikmeksizin ve en geç 72 saat içinde Kurula bildirim yapılmasını zorunlu kılar."
})
CREATE (dec_2018_119:BoardDecision {
    id: "dec_2018_119",
    name: "Kurul İlke Kararı 2018/119 (Yetkisiz Erişimi Önleme Tedbirleri)",
    decisionNo: "2018/119",
    year: 2018,
    summary: "Çalışanların veya üçüncü kişilerin kişisel verilere yetkisiz erişimini önleyici teknik ve idari önlemleri zorunlu kılar."
})
CREATE (dec_2020_167:BoardDecision {
    id: "dec_2020_167",
    name: "Kurul Kararı 2020/167 (Biyometrik Mesai Takibinde Ölçülülük İlkesi)",
    decisionNo: "2020/167",
    year: 2020,
    summary: "Alternatif yöntemler varken personel giriş-çıkışında parmak izi/yüz tanıma kullanılmasını KVKK m. 4 ölçülülük ilkesine aykırı bulan emsal karar."
})
CREATE (dec_2024_959:BoardDecision {
    id: "dec_2024_959",
    name: "Kurul Kararı 2024/959 (Standart Sözleşme ve BCR Metinleri)",
    decisionNo: "2024/959",
    year: 2024,
    summary: "2024 reformu (7499 s.K.) sonrasında yurt dışı aktarımda kullanılacak Standart Sözleşme ve BCR metinlerini ve 5 iş günü bildirim usulünü yayımlar."
})

// --- 4. Legal Actors & Public/International Institutions (10 nodes) ---
CREATE (actor_veri_sorumlusu:DataController {
    id: "actor_veri_sorumlusu",
    name: "Veri Sorumlusu",
    roleDescription: "Kişisel verilerin işleme amaçlarını ve vasıtalarını belirleyen, veri kayıt sisteminin kurulmasından ve yönetilmesinden sorumlu gerçek veya tüzel kişi."
})
CREATE (actor_veri_isleyen:DataProcessor {
    id: "actor_veri_isleyen",
    name: "Veri İşleyen",
    roleDescription: "Veri sorumlusunun verdiği yetkiye dayanarak onun adına kişisel verileri işleyen gerçek veya tüzel kişi (ör. bulut sağlayıcı, dış kaynak bordro firması)."
})
CREATE (actor_ilgili_kisi:DataSubject {
    id: "actor_ilgili_kisi",
    name: "İlgili Kişi (Gerçek Kişi)",
    roleDescription: "Kişisel verisi işlenen gerçek kişi (tüzel kişiler KVKK kapsamında ilgili kişi sayılmaz)."
})
CREATE (actor_kurul:SupervisoryAuthority {
    id: "actor_kurul",
    name: "Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK)",
    roleDescription: "İkincil mevzuatı ve ilke kararlarını çıkaran, şikayetleri inceleyen, ihlal bildirimlerini değerlendiren ve idari para cezası uygulayan düzenleyici ve denetleyici otorite."
})
CREATE (actor_tbmm:LegislativeBody {
    id: "actor_tbmm",
    name: "Türkiye Büyük Millet Meclisi (TBMM)",
    roleDescription: "6698 sayılı KVKK, 5237 sayılı TCK ve 7499 sayılı Reform Kanunu'nu yasalaştıran ve KVKK Kurulu'nun 5 üyesini seçen yasama organı."
})
CREATE (actor_aym:JudicialBody {
    id: "actor_aym",
    name: "Türkiye Cumhuriyeti Anayasa Mahkemesi",
    roleDescription: "Anayasa m. 20 kişisel verilerin korunması hakkının anayasallık denetimini ve bireysel başvuruları inceleyen yüksek mahkeme."
})
CREATE (actor_ceza_mahkemesi:JudicialBody {
    id: "actor_ceza_mahkemesi",
    name: "Türk Ceza Mahkemeleri",
    roleDescription: "TCK m. 135–138 kişisel veri suçları hakkında hapis cezasına ve TCK m. 140 güvenlik tedbirlerine hükmetmeye yetkili adli yargı mercileri."
})
CREATE (actor_idare_mahkemesi:JudicialBody {
    id: "actor_idare_mahkemesi",
    name: "İdare Mahkemeleri",
    roleDescription: "2024 reformu (7499 s.K. / KVKK m. 18/3) uyarınca KVKK Kurulu'nun idari para cezası kararlarına karşı açılan iptal/itiraz davalarına bakan yargı mercileri."
})
CREATE (actor_adalet_bak:Ministry {
    id: "actor_adalet_bak",
    name: "T.C. Adalet Bakanlığı",
    roleDescription: "KVKK m. 19/2 uyarınca Kişisel Verileri Koruma Kurumu'nun ilişkili olduğu bakanlık."
})
CREATE (actor_coe:InternationalOrganization {
    id: "actor_coe",
    name: "Avrupa Konseyi (Council of Europe)",
    roleDescription: "Türkiye'nin taraf olduğu 108 Sayılı Veri Koruma Sözleşmesi'ni kabul eden uluslararası kuruluş."
})

// --- 5. Data Categories (8 nodes: 4 standard + 4 special category) ---
CREATE (data_kimlik:PersonalData {
    id: "data_kimlik",
    name: "Kimlik Verisi (Ad-Soyad, T.C. Kimlik No)",
    sensitivity: "Standart"
})
CREATE (data_iletisim:PersonalData {
    id: "data_iletisim",
    name: "İletişim Verisi (E-posta, Telefon)",
    sensitivity: "Standart"
})
CREATE (data_finans:PersonalData {
    id: "data_finans",
    name: "Finans ve Özlük Verisi (Maaş, IBAN, SGK)",
    sensitivity: "Standart"
})
CREATE (data_lokasyon:PersonalData {
    id: "data_lokasyon",
    name: "Konum ve İşlem Güvenliği Verisi (IP, Log, GPS)",
    sensitivity: "Standart"
})
CREATE (data_biyometrik:SpecialCategoryData {
    id: "data_biyometrik",
    name: "Biyometrik Veri (Parmak İzi, Yüz Tanıma)",
    sensitivity: "Özel Nitelikli"
})
CREATE (data_saglik:SpecialCategoryData {
    id: "data_saglik",
    name: "Sağlık Verisi (Tıbbi Teşhis, Reçete, Hasta Kaydı)",
    sensitivity: "Özel Nitelikli"
})
CREATE (data_genetik:SpecialCategoryData {
    id: "data_genetik",
    name: "Genetik Veri (DNA Profili, Kalıtsal Tarama)",
    sensitivity: "Özel Nitelikli"
})
CREATE (data_ceza_mahkumiyet:SpecialCategoryData {
    id: "data_ceza_mahkumiyet",
    name: "Ceza Mahkumiyeti ve Güvenlik Tedbirleri Verisi (Adli Sicil)",
    sensitivity: "Özel Nitelikli"
})

// --- 6. Legal Bases for Processing (6 nodes) ---
CREATE (basis_acik_riza:ConsentBasedBasis {
    id: "basis_acik_riza",
    name: "Açık Rıza",
    requiresExplicitConsent: true,
    description: "Belirli bir konuya ilişkin, bilgilendirmeye dayanan ve özgür iradeyle açıklanan rıza."
})
CREATE (basis_sozlesme:StatutoryExemptionBasis {
    id: "basis_sozlesme",
    name: "Sözleşmenin Kurulması veya İfası",
    requiresExplicitConsent: false,
    description: "Bir sözleşmenin kurulması veya ifasıyla doğrudan doğruya ilgili olması kaydıyla taraflara ait verilerin işlenmesi (KVKK m. 5/2-c)."
})
CREATE (basis_kanun_hukuki:StatutoryExemptionBasis {
    id: "basis_kanun_hukuki",
    name: "Kanunlarda Açıkça Öngörülme ve Hukuki Yükümlülük",
    requiresExplicitConsent: false,
    description: "Kanunlarda açıkça öngörülmesi veya veri sorumlusunun hukuki yükümlülüğünü yerine getirebilmesi için zorunlu olması (KVKK m. 5/2-a,ç & m. 6/3-b,ğ)."
})
CREATE (basis_mesru_menfaat:StatutoryExemptionBasis {
    id: "basis_mesru_menfaat",
    name: "Veri Sorumlusunun Meşru Menfaati (KVKK m. 5/2-f)",
    requiresExplicitConsent: false,
    description: "İlgili kişinin temel hak ve özgürlüklerine zarar vermemek kaydıyla veri sorumlusunun meşru menfaatleri için zorunlu veri işleme."
})
CREATE (basis_kamu_sagligi:StatutoryExemptionBasis {
    id: "basis_kamu_sagligi",
    name: "Kamu Sağlığı ve Tıbbi Teşhis/Tedavi — Sır Saklama Yükümlülüğü (KVKK m. 6/3-f)",
    requiresExplicitConsent: false,
    description: "Kamu sağlığının korunması, koruyucu hekimlik ve tıbbi teşhis/tedavi amacıyla sır saklama yükümlülüğü altındaki kişilerce özel nitelikli veri işlenmesi."
})
CREATE (basis_yurtdisi_guvence:CrossBorderMechanism {
    id: "basis_yurtdisi_guvence",
    name: "Yeterlilik Kararı veya Standart Sözleşme (Yurt Dışı Güvence)",
    requiresExplicitConsent: false,
    description: "KVKK m. 9 kapsamında yurt dışına veri aktarımında aranan yeterlilik kararı veya uygun güvencelerden biri (ör. standart sözleşme, BCR)."
})

// --- 7. Compliance Obligations (8 nodes) ---
CREATE (ob_aydinlatma:PreventiveObligation {
    id: "ob_aydinlatma",
    name: "Aydınlatma Yükümlülüğü",
    appliesToClass: "PersonalData",
    crossBorderOnly: false,
    description: "Veri elde edilirken ilgili kişiye veri sorumlusu, amaç, aktarım, hukuki sebep ve m. 11 haklarının bildirilmesi."
})
CREATE (ob_veri_guvenligi:RemedialObligation {
    id: "ob_veri_guvenligi",
    name: "Veri Güvenliği ve 72 Saat İhlal Bildirimi Yükümlülüğü",
    appliesToClass: "PersonalData",
    crossBorderOnly: false,
    breachNotificationHours: 72,
    description: "Hukuka aykırı işleme ve erişimi önlemek için teknik/idari tedbir alma ve veri ihlali halinde 72 saat içinde Kurula bildirim yapma."
})
CREATE (ob_silme:RemedialObligation {
    id: "ob_silme",
    name: "Silme, Yok Etme veya Anonim Hale Getirme Yükümlülüğü",
    appliesToClass: "PersonalData",
    crossBorderOnly: false,
    description: "İşleme şartları ortadan kalkan kişisel verilerin saklama-imha politikasına uygun şekilde imha edilmesi."
})
CREATE (ob_basvuru_yanit:RemedialObligation {
    id: "ob_basvuru_yanit",
    name: "İlgili Kişi Başvurularını 30 Gün İçinde Yanıtlama Yükümlülüğü",
    appliesToClass: "PersonalData",
    crossBorderOnly: false,
    responseDeadlineDays: 30,
    description: "KVKK m. 13/2 uyarınca ilgili kişi taleplerini en kısa sürede ve en geç 30 gün içinde ücretsiz sonuçlandırma."
})
CREATE (ob_ozel_onlem:PreventiveObligation {
    id: "ob_ozel_onlem",
    name: "Özel Nitelikli Veri İşleme Şartı ve Yeterli Önlem Yükümlülüğü",
    appliesToClass: "SpecialCategoryData",
    crossBorderOnly: false,
    description: "Özel nitelikli kişisel veriler için m. 6 şartlarının sağlanması ve Kurulun 2018/10 kararındaki ek güvenlik önlemlerinin alınması."
})
CREATE (ob_verbis:PreventiveObligation {
    id: "ob_verbis",
    name: "VERBİS Kayıt Yükümlülüğü",
    appliesToClass: "SpecialCategoryData",
    crossBorderOnly: false,
    description: "Ana faaliyet konusu özel nitelikli kişisel veri işleme olan veri sorumlularının VERBİS sistemine kayıt olması."
})
CREATE (ob_yurtdisi_aktarim:PreventiveObligation {
    id: "ob_yurtdisi_aktarim",
    name: "Yurt Dışı Aktarım Güvencesi Sağlama ve 5 İş Günü Bildirim Yükümlülüğü",
    appliesToClass: "PersonalData",
    crossBorderOnly: true,
    notificationBusinessDays: 5,
    description: "Yurt dışına veri aktarırken yeterlilik kararı veya standart sözleşme (5 iş günü içinde Kuruma bildirim) gibi uygun güvencelerin sağlanması."
})
CREATE (ob_kurul_karari_uyum:RemedialObligation {
    id: "ob_kurul_karari_uyum",
    name: "Kurul Kararlarını 30 Gün İçinde Yerine Getirme Yükümlülüğü",
    conditionalOnly: true,
    crossBorderOnly: false,
    complianceDeadlineDays: 30,
    description: "KVKK m. 15/5 uyarınca Kurulca tespit edilen ihlallerin giderilmesine dair kararların tebliğden itibaren en geç 30 gün içinde yerine getirilmesi."
})

// --- 8. Data Subject Rights (5 nodes) ---
CREATE (right_erisim:DataSubjectRight {
    id: "right_erisim",
    name: "Bilgi Talep Etme ve Erişim Hakkı (KVKK m. 11/a-c)",
    description: "Kişisel verilerin işlenip işlenmediğini, işleme amacını ve amaca uygun kullanılıp kullanılmadığını öğrenme hakkı."
})
CREATE (right_duzeltme_silme:DataSubjectRight {
    id: "right_duzeltme_silme",
    name: "Düzeltme, Silme ve Yok Edilmesini İsteme Hakkı (KVKK m. 11/d-e)",
    description: "Eksik veya yanlış işlenen verilerin düzeltilmesini ve m. 7 şartlarında silinmesini/yok edilmesini isteme hakkı."
})
CREATE (right_aktarim_bilgisi:DataSubjectRight {
    id: "right_aktarim_bilgisi",
    name: "Aktarım Alıcılarını Bilme ve Üçüncü Kişilere Bildirim İsteme Hakkı (KVKK m. 11/ç,f)",
    description: "Verilerin yurt içi/dışı aktarıldığı üçüncü kişileri öğrenme ve düzeltme/silme işlemlerinin bu kişilere bildirilmesini isteme hakkı."
})
CREATE (right_itiraz_tazminat:DataSubjectRight {
    id: "right_itiraz_tazminat",
    name: "Otomatik Analize İtiraz ve Zararın Giderilmesini Talep Hakkı (KVKK m. 11/g-ğ)",
    description: "Münhasıran otomatik sistemlerle analiz sonucu aleyhe çıkan sonuca itiraz etme ve hukuka aykırı işleme zararının tazminini isteme hakkı."
})
CREATE (right_sikayet:DataSubjectRight {
    id: "right_sikayet",
    name: "Veri Sorumlusuna Başvuru ve Kurula Şikayet Hakkı (KVKK m. 13–14)",
    description: "İlgili kişinin m. 13 kapsamında veri sorumlusuna başvurma ve sonuç alamazsa m. 14 uyarınca 30/60 gün içinde Kurula şikayette bulunma hakkı."
})

// --- 9. Sanctions (7 nodes: 3 AdministrativeFine + 3 CriminalPenalty + 1 SecurityMeasure) ---
CREATE (sanc_idari_aydinlatma:AdministrativeFine {
    id: "sanc_idari_aydinlatma",
    name: "İdari Para Cezası – Aydınlatma İhlali (KVKK m. 18/1-a)",
    minFineTRY: 5000,
    maxFineTRY: 100000,
    note: "6698 sayılı Kanun m. 18/1-a temel tutar aralığı (her yıl yeniden değerlemeye tabidir; 2024 sonrası İdare Mahkemesinde itiraza tabidir)."
})
CREATE (sanc_idari_guvenlik_verbis:AdministrativeFine {
    id: "sanc_idari_guvenlik_verbis",
    name: "İdari Para Cezası – Veri Güvenliği, Kurul Kararı ve VERBİS İhlali (KVKK m. 18/1-b,c,ç)",
    minFineTRY: 15000,
    maxFineTRY: 1000000,
    subClauseFloors: "m. 18/1-b (Veri güvenliği): 15.000–1.000.000 TL | m. 18/1-ç (VERBİS): 20.000–1.000.000 TL | m. 18/1-c (Kurul kararı): 25.000–1.000.000 TL",
    note: "6698 sayılı Kanun m. 18/1 temel tutarları olup her yıl yeniden değerlemeye tabidir; kamu kurumları için m. 18/3 disiplin hükümleri uygulanır."
})
CREATE (sanc_idari_standart_sozlesme:AdministrativeFine {
    id: "sanc_idari_standart_sozlesme",
    name: "İdari Para Cezası – Standart Sözleşme 5 İş Günü Bildirim İhlali (KVKK m. 18/1-d, 2024)",
    minFineTRY: 50000,
    maxFineTRY: 1000000,
    note: "7499 sayılı 2024 Reform Kanunu ile eklenen m. 18/1-d uyarınca hem veri sorumlusu hem veri işleyene 50.000–1.000.000 TL taban idari para cezası uygulanabilir."
})
CREATE (sanc_tck_135:CriminalPenalty {
    id: "sanc_tck_135",
    name: "Hapis Cezası – Verileri Hukuka Aykırı Kaydetme (TCK m. 135)",
    minPrisonYears: 1,
    maxPrisonYears: 3,
    aggravatedIncreasePercent: 50,
    note: "Özel nitelikli kişisel verilerin hukuka aykırı kaydında TCK m. 135/2 uyarınca ceza yarı oranında artırılır (1,5–4,5 yıl); TCK m. 137 nitelikli halleri ve TCK m. 139 resen soruşturma geçerlidir. Ceza mahkemelerince uygulanır."
})
CREATE (sanc_tck_136:CriminalPenalty {
    id: "sanc_tck_136",
    name: "Hapis Cezası – Verileri Hukuka Aykırı Verme veya Ele Geçirme (TCK m. 136)",
    minPrisonYears: 2,
    maxPrisonYears: 4,
    aggravatedIncreasePercent: 0,
    note: "Kişisel verileri hukuka aykırı olarak başkasına verme, yayma veya ele geçirme suçu (TCK m. 137 nitelikli hallerinde %50 artırım; TCK m. 139 resen soruşturulur)."
})
CREATE (sanc_tck_138:CriminalPenalty {
    id: "sanc_tck_138",
    name: "Hapis Cezası – Verileri Yok Etmeme (TCK m. 138)",
    minPrisonYears: 1,
    maxPrisonYears: 2,
    aggravatedIncreasePercent: 0,
    note: "KVKK m. 17/2 atfı ile süre geçmesine rağmen verileri yok etmeme suçu; CMK kapsamındaki verilerde TCK m. 138/2 gereği bir kat artırım uygulanır; şirket tüzel kişiliği değil sorumlu gerçek kişiler yargılanır."
})
CREATE (sanc_tuzel_guvenlik:SecurityMeasure {
    id: "sanc_tuzel_guvenlik",
    name: "Tüzel Kişiler Hakkında Güvenlik Tedbiri (TCK m. 140 & m. 60)",
    note: "TCK m. 135–138 suçlarının tüzel kişi yararına işlenmesi halinde tüzel kişi hapis cezası almaz; TCK m. 140 & m. 60 uyarınca iznin iptali ve müsadere güvenlik tedbirleri ceza mahkemesince uygulanır."
})

// --- 10. Corporate & Public Processing Activities (8 nodes: 6 non-compliant + 2 compliant controls) ---
CREATE (act_eticaret:ProcessingActivity {
    id: "act_eticaret",
    name: "E-Ticaret Müşteri Kayıt ve Bulut CRM Süreci",
    sector: "E-Ticaret",
    controllerType: "Özel Şirket",
    crossBorderTransfer: true
})
CREATE (act_parmakizi:ProcessingActivity {
    id: "act_parmakizi",
    name: "Parmak İziyle Personel Giriş-Çıkış Takibi",
    sector: "İnsan Kaynakları",
    controllerType: "Özel Şirket",
    crossBorderTransfer: false
})
CREATE (act_hastane:ProcessingActivity {
    id: "act_hastane",
    name: "Hastane Hasta Kayıt ve Tedavi Süreci",
    sector: "Sağlık",
    controllerType: "Sağlık Kuruluşu",
    crossBorderTransfer: false
})
CREATE (act_bordro:ProcessingActivity {
    id: "act_bordro",
    name: "İK Bordro ve SGK Yasal Bildirim Süreci",
    sector: "İnsan Kaynakları",
    controllerType: "Özel Şirket",
    crossBorderTransfer: false
})
CREATE (act_genetik_lab:ProcessingActivity {
    id: "act_genetik_lab",
    name: "Genetik Test ve Yurtdışı Bulut Analiz Laboratuvarı",
    sector: "Sağlık / Biyoteknoloji",
    controllerType: "Özel Laboratuvar",
    crossBorderTransfer: true
})
CREATE (act_fintech_kyc:ProcessingActivity {
    id: "act_fintech_kyc",
    name: "Fintek Uzaktan Kimlik Doğrulama (e-KYC / Yüz Tanıma) Süreci",
    sector: "Finans / Fintek",
    controllerType: "Özel Şirket",
    crossBorderTransfer: true
})
CREATE (act_kamu_belediye:ProcessingActivity {
    id: "act_kamu_belediye",
    name: "Belediye Vatandaş Çağrı Merkezi ve Başvuru Sistemi",
    sector: "Kamu Hizmeti",
    controllerType: "Kamu Kurumu",
    crossBorderTransfer: false
})
CREATE (act_ik_adli_sicil:ProcessingActivity {
    id: "act_ik_adli_sicil",
    name: "İşe Alım Adli Sicil ve Referans Tarama Süreci",
    sector: "İnsan Kaynakları",
    controllerType: "Özel Şirket",
    crossBorderTransfer: false
})

// ============================================================================
// Explicit Relationships (215+ explicit relationships)
// ============================================================================

// --- PART_OF (36) ---
CREATE (art_anayasa_20)-[:PART_OF]->(doc_anayasa)
CREATE (art_anayasa_124)-[:PART_OF]->(doc_anayasa)
CREATE (art_kvkk_1)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_2)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_3)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_4)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_5)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_6)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_7)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_8)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_9)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_10)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_11)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_12)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_13)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_14)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_15)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_16)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_17)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_18)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_19)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_21)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_22)-[:PART_OF]->(doc_kvkk)
CREATE (art_kvkk_28)-[:PART_OF]->(doc_kvkk)
CREATE (art_tck_135)-[:PART_OF]->(doc_tck)
CREATE (art_tck_136)-[:PART_OF]->(doc_tck)
CREATE (art_tck_137)-[:PART_OF]->(doc_tck)
CREATE (art_tck_138)-[:PART_OF]->(doc_tck)
CREATE (art_tck_139)-[:PART_OF]->(doc_tck)
CREATE (art_tck_140)-[:PART_OF]->(doc_tck)
CREATE (art_aydinlatma_teb_4)-[:PART_OF]->(doc_aydinlatma_teb)
CREATE (art_basvuru_teb_5)-[:PART_OF]->(doc_basvuru_teb)
CREATE (art_verbis_yon_5)-[:PART_OF]->(doc_verbis_yon)
CREATE (art_silme_yon_7)-[:PART_OF]->(doc_silme_yon)
CREATE (art_aktarim_yon_10)-[:PART_OF]->(doc_aktarim_yon)
CREATE (art_gdpr_46)-[:PART_OF]->(doc_gdpr)

// --- Normative Hierarchy: BASED_ON (10), GROUNDED_IN (3), AMENDS (4), HARMONIZED_WITH (4), INTERPRETS (6) ---
CREATE (doc_aydinlatma_teb)-[:BASED_ON]->(doc_kvkk)
CREATE (doc_basvuru_teb)-[:BASED_ON]->(doc_kvkk)
CREATE (doc_verbis_yon)-[:BASED_ON]->(doc_kvkk)
CREATE (doc_silme_yon)-[:BASED_ON]->(doc_kvkk)
CREATE (doc_aktarim_yon)-[:BASED_ON]->(doc_kvkk)
CREATE (dec_2018_10)-[:BASED_ON]->(doc_kvkk)
CREATE (dec_2019_10)-[:BASED_ON]->(doc_kvkk)
CREATE (dec_2018_119)-[:BASED_ON]->(doc_kvkk)
CREATE (dec_2020_167)-[:BASED_ON]->(doc_kvkk)
CREATE (dec_2024_959)-[:BASED_ON]->(doc_kvkk)

CREATE (doc_kvkk)-[:GROUNDED_IN]->(doc_anayasa)
CREATE (doc_tck)-[:GROUNDED_IN]->(doc_anayasa)
CREATE (doc_kanun_7499)-[:GROUNDED_IN]->(doc_anayasa)

CREATE (doc_kanun_7499)-[:AMENDS]->(doc_kvkk)
CREATE (doc_kanun_7499)-[:AMENDS]->(art_kvkk_6)
CREATE (doc_kanun_7499)-[:AMENDS]->(art_kvkk_9)
CREATE (doc_kanun_7499)-[:AMENDS]->(art_kvkk_18)

CREATE (doc_kvkk)-[:HARMONIZED_WITH]->(doc_eu_dir_95_46)
CREATE (doc_kvkk)-[:HARMONIZED_WITH]->(doc_coe_108)
CREATE (doc_kanun_7499)-[:HARMONIZED_WITH]->(doc_gdpr)
CREATE (art_kvkk_9)-[:HARMONIZED_WITH]->(art_gdpr_46)

CREATE (dec_2018_10)-[:INTERPRETS]->(art_kvkk_6)
CREATE (dec_2019_10)-[:INTERPRETS]->(art_kvkk_12)
CREATE (dec_2018_119)-[:INTERPRETS]->(art_kvkk_12)
CREATE (dec_2020_167)-[:INTERPRETS]->(art_kvkk_4)
CREATE (dec_2020_167)-[:INTERPRETS]->(art_kvkk_6)
CREATE (dec_2024_959)-[:INTERPRETS]->(art_kvkk_9)

// --- Institutional Authority: ISSUED_BY (11), ENACTED_BY (3), AFFILIATED_WITH (2), ADJUDICATES (5), REVIEWS_APPEALS_AGAINST (1) ---
CREATE (doc_aydinlatma_teb)-[:ISSUED_BY]->(actor_kurul)
CREATE (doc_basvuru_teb)-[:ISSUED_BY]->(actor_kurul)
CREATE (doc_verbis_yon)-[:ISSUED_BY]->(actor_kurul)
CREATE (doc_silme_yon)-[:ISSUED_BY]->(actor_kurul)
CREATE (doc_aktarim_yon)-[:ISSUED_BY]->(actor_kurul)
CREATE (dec_2018_10)-[:ISSUED_BY]->(actor_kurul)
CREATE (dec_2019_10)-[:ISSUED_BY]->(actor_kurul)
CREATE (dec_2018_119)-[:ISSUED_BY]->(actor_kurul)
CREATE (dec_2020_167)-[:ISSUED_BY]->(actor_kurul)
CREATE (dec_2024_959)-[:ISSUED_BY]->(actor_kurul)
CREATE (doc_coe_108)-[:ISSUED_BY]->(actor_coe)

CREATE (doc_kvkk)-[:ENACTED_BY]->(actor_tbmm)
CREATE (doc_tck)-[:ENACTED_BY]->(actor_tbmm)
CREATE (doc_kanun_7499)-[:ENACTED_BY]->(actor_tbmm)

CREATE (actor_kurul)-[:AFFILIATED_WITH {legalBasis: "KVKK m. 19/2", relation: "İlişkili Bakanlık"}]->(actor_adalet_bak)
CREATE (actor_tbmm)-[:AFFILIATED_WITH {legalBasis: "KVKK m. 21/2", relation: "9 Kurul Üyesinden 5'ini Seçer"}]->(actor_kurul)

CREATE (actor_ceza_mahkemesi)-[:ADJUDICATES]->(sanc_tck_135)
CREATE (actor_ceza_mahkemesi)-[:ADJUDICATES]->(sanc_tck_136)
CREATE (actor_ceza_mahkemesi)-[:ADJUDICATES]->(sanc_tck_138)
CREATE (actor_ceza_mahkemesi)-[:ADJUDICATES]->(sanc_tuzel_guvenlik)
CREATE (actor_idare_mahkemesi)-[:ADJUDICATES {legalBasis: "KVKK m. 18/3 (2024)"}]->(sanc_idari_guvenlik_verbis)
CREATE (actor_idare_mahkemesi)-[:REVIEWS_APPEALS_AGAINST {legalBasis: "7499 s.K. / KVKK m. 18/3 (2024)"}]->(actor_kurul)

// --- REFERS_TO (34 — enables rich 2..5 hop normative citation chains!) ---
CREATE (art_kvkk_1)-[:REFERS_TO]->(art_anayasa_20)
CREATE (art_kvkk_2)-[:REFERS_TO]->(art_kvkk_1)
CREATE (art_kvkk_4)-[:REFERS_TO]->(art_anayasa_20)
CREATE (art_kvkk_5)-[:REFERS_TO]->(art_anayasa_20)
CREATE (art_kvkk_6)-[:REFERS_TO]->(art_kvkk_5)
CREATE (art_kvkk_8)-[:REFERS_TO]->(art_kvkk_5)
CREATE (art_kvkk_8)-[:REFERS_TO]->(art_kvkk_6)
CREATE (art_kvkk_9)-[:REFERS_TO]->(art_kvkk_5)
CREATE (art_kvkk_9)-[:REFERS_TO]->(art_kvkk_6)
CREATE (art_kvkk_10)-[:REFERS_TO]->(art_anayasa_20)
CREATE (art_kvkk_10)-[:REFERS_TO]->(art_kvkk_11)
CREATE (art_kvkk_13)-[:REFERS_TO]->(art_kvkk_11)
CREATE (art_kvkk_14)-[:REFERS_TO]->(art_kvkk_13)
CREATE (art_kvkk_15)-[:REFERS_TO]->(art_kvkk_14)
CREATE (art_kvkk_17)-[:REFERS_TO]->(art_tck_135)
CREATE (art_kvkk_17)-[:REFERS_TO]->(art_tck_136)
CREATE (art_kvkk_17)-[:REFERS_TO]->(art_tck_138)
CREATE (art_kvkk_17)-[:REFERS_TO]->(art_tck_140)
CREATE (art_kvkk_18)-[:REFERS_TO]->(art_kvkk_10)
CREATE (art_kvkk_18)-[:REFERS_TO]->(art_kvkk_12)
CREATE (art_kvkk_18)-[:REFERS_TO]->(art_kvkk_15)
CREATE (art_kvkk_18)-[:REFERS_TO]->(art_kvkk_16)
CREATE (art_kvkk_18)-[:REFERS_TO]->(art_kvkk_9)
CREATE (art_kvkk_22)-[:REFERS_TO]->(art_anayasa_124)
CREATE (art_tck_137)-[:REFERS_TO]->(art_tck_135)
CREATE (art_tck_137)-[:REFERS_TO]->(art_tck_136)
CREATE (art_tck_139)-[:REFERS_TO]->(art_tck_135)
CREATE (art_tck_139)-[:REFERS_TO]->(art_tck_136)
CREATE (art_tck_139)-[:REFERS_TO]->(art_tck_138)
CREATE (art_aydinlatma_teb_4)-[:REFERS_TO]->(art_kvkk_10)
CREATE (art_basvuru_teb_5)-[:REFERS_TO]->(art_kvkk_13)
CREATE (art_verbis_yon_5)-[:REFERS_TO]->(art_kvkk_16)
CREATE (art_silme_yon_7)-[:REFERS_TO]->(art_kvkk_7)
CREATE (art_aktarim_yon_10)-[:REFERS_TO]->(art_kvkk_9)
CREATE (art_aktarim_yon_10)-[:REFERS_TO]->(art_anayasa_124)

// --- DEFINES_OBLIGATION (8), GRANTS_RIGHT (6), ESTABLISHES_BASIS (7) ---
CREATE (art_kvkk_10)-[:DEFINES_OBLIGATION]->(ob_aydinlatma)
CREATE (art_kvkk_12)-[:DEFINES_OBLIGATION]->(ob_veri_guvenligi)
CREATE (art_kvkk_7)-[:DEFINES_OBLIGATION]->(ob_silme)
CREATE (art_kvkk_13)-[:DEFINES_OBLIGATION]->(ob_basvuru_yanit)
CREATE (art_kvkk_6)-[:DEFINES_OBLIGATION]->(ob_ozel_onlem)
CREATE (art_kvkk_16)-[:DEFINES_OBLIGATION]->(ob_verbis)
CREATE (art_kvkk_9)-[:DEFINES_OBLIGATION]->(ob_yurtdisi_aktarim)
CREATE (art_kvkk_15)-[:DEFINES_OBLIGATION]->(ob_kurul_karari_uyum)

CREATE (art_kvkk_11)-[:GRANTS_RIGHT]->(right_erisim)
CREATE (art_kvkk_11)-[:GRANTS_RIGHT]->(right_duzeltme_silme)
CREATE (art_kvkk_11)-[:GRANTS_RIGHT]->(right_aktarim_bilgisi)
CREATE (art_kvkk_11)-[:GRANTS_RIGHT]->(right_itiraz_tazminat)
CREATE (art_kvkk_13)-[:GRANTS_RIGHT]->(right_sikayet)
CREATE (art_kvkk_14)-[:GRANTS_RIGHT]->(right_sikayet)

CREATE (art_kvkk_5)-[:ESTABLISHES_BASIS]->(basis_acik_riza)
CREATE (art_kvkk_5)-[:ESTABLISHES_BASIS]->(basis_sozlesme)
CREATE (art_kvkk_5)-[:ESTABLISHES_BASIS]->(basis_kanun_hukuki)
CREATE (art_kvkk_5)-[:ESTABLISHES_BASIS]->(basis_mesru_menfaat)
CREATE (art_kvkk_6)-[:ESTABLISHES_BASIS]->(basis_acik_riza)
CREATE (art_kvkk_6)-[:ESTABLISHES_BASIS]->(basis_kamu_sagligi)
CREATE (art_kvkk_9)-[:ESTABLISHES_BASIS]->(basis_yurtdisi_guvence)

// --- ENFORCED_BY (9) & TRIGGERS_SANCTION (7) ---
CREATE (ob_aydinlatma)-[:ENFORCED_BY]->(sanc_idari_aydinlatma)
CREATE (ob_veri_guvenligi)-[:ENFORCED_BY]->(sanc_idari_guvenlik_verbis)
CREATE (ob_verbis)-[:ENFORCED_BY]->(sanc_idari_guvenlik_verbis)
CREATE (ob_kurul_karari_uyum)-[:ENFORCED_BY]->(sanc_idari_guvenlik_verbis)
CREATE (ob_basvuru_yanit)-[:ENFORCED_BY]->(sanc_idari_guvenlik_verbis)
CREATE (ob_yurtdisi_aktarim)-[:ENFORCED_BY]->(sanc_idari_standart_sozlesme)
CREATE (ob_ozel_onlem)-[:ENFORCED_BY]->(sanc_idari_guvenlik_verbis)
CREATE (ob_ozel_onlem)-[:ENFORCED_BY]->(sanc_tck_135)
CREATE (ob_silme)-[:ENFORCED_BY]->(sanc_tck_138)

CREATE (art_kvkk_18)-[:TRIGGERS_SANCTION]->(sanc_idari_aydinlatma)
CREATE (art_kvkk_18)-[:TRIGGERS_SANCTION]->(sanc_idari_guvenlik_verbis)
CREATE (art_kvkk_18)-[:TRIGGERS_SANCTION]->(sanc_idari_standart_sozlesme)
CREATE (art_tck_135)-[:TRIGGERS_SANCTION]->(sanc_tck_135)
CREATE (art_tck_136)-[:TRIGGERS_SANCTION]->(sanc_tck_136)
CREATE (art_tck_138)-[:TRIGGERS_SANCTION]->(sanc_tck_138)
CREATE (art_tck_140)-[:TRIGGERS_SANCTION]->(sanc_tuzel_guvenlik)

// --- Legal Actor Dynamics (11) ---
CREATE (actor_ilgili_kisi)-[:HAS_RIGHT]->(right_erisim)
CREATE (actor_ilgili_kisi)-[:HAS_RIGHT]->(right_duzeltme_silme)
CREATE (actor_ilgili_kisi)-[:HAS_RIGHT]->(right_aktarim_bilgisi)
CREATE (actor_ilgili_kisi)-[:HAS_RIGHT]->(right_itiraz_tazminat)
CREATE (actor_ilgili_kisi)-[:HAS_RIGHT]->(right_sikayet)
CREATE (actor_ilgili_kisi)-[:APPLIES_TO {deadlineDays: 30, legalBasis: "KVKK m. 13"}]->(actor_veri_sorumlusu)
CREATE (actor_ilgili_kisi)-[:COMPLAINS_TO {deadlineFromResponseDays: 30, maxDeadlineDays: 60, legalBasis: "KVKK m. 14"}]->(actor_kurul)
CREATE (actor_veri_isleyen)-[:ACTS_ON_BEHALF_OF]->(actor_veri_sorumlusu)
CREATE (actor_kurul)-[:IMPOSES]->(sanc_idari_aydinlatma)
CREATE (actor_kurul)-[:IMPOSES]->(sanc_idari_guvenlik_verbis)
CREATE (actor_kurul)-[:IMPOSES]->(sanc_idari_standart_sozlesme)

// --- Processing Activities: PROCESSES (16), RELIES_ON (9), FULFILLS (22) ---
CREATE (act_eticaret)-[:PROCESSES]->(data_kimlik)
CREATE (act_eticaret)-[:PROCESSES]->(data_iletisim)
CREATE (act_parmakizi)-[:PROCESSES]->(data_biyometrik)
CREATE (act_hastane)-[:PROCESSES]->(data_saglik)
CREATE (act_hastane)-[:PROCESSES]->(data_kimlik)
CREATE (act_bordro)-[:PROCESSES]->(data_kimlik)
CREATE (act_bordro)-[:PROCESSES]->(data_finans)
CREATE (act_genetik_lab)-[:PROCESSES]->(data_genetik)
CREATE (act_genetik_lab)-[:PROCESSES]->(data_saglik)
CREATE (act_fintech_kyc)-[:PROCESSES]->(data_kimlik)
CREATE (act_fintech_kyc)-[:PROCESSES]->(data_biyometrik)
CREATE (act_fintech_kyc)-[:PROCESSES]->(data_lokasyon)
CREATE (act_kamu_belediye)-[:PROCESSES]->(data_kimlik)
CREATE (act_kamu_belediye)-[:PROCESSES]->(data_iletisim)
CREATE (act_ik_adli_sicil)-[:PROCESSES]->(data_kimlik)
CREATE (act_ik_adli_sicil)-[:PROCESSES]->(data_ceza_mahkumiyet)

CREATE (act_eticaret)-[:RELIES_ON]->(basis_sozlesme)
CREATE (act_parmakizi)-[:RELIES_ON]->(basis_acik_riza)
CREATE (act_hastane)-[:RELIES_ON]->(basis_kamu_sagligi)
CREATE (act_bordro)-[:RELIES_ON]->(basis_kanun_hukuki)
CREATE (act_genetik_lab)-[:RELIES_ON]->(basis_acik_riza)
CREATE (act_fintech_kyc)-[:RELIES_ON]->(basis_kanun_hukuki)
CREATE (act_fintech_kyc)-[:RELIES_ON]->(basis_yurtdisi_guvence)
CREATE (act_kamu_belediye)-[:RELIES_ON]->(basis_kanun_hukuki)
CREATE (act_ik_adli_sicil)-[:RELIES_ON]->(basis_mesru_menfaat)

// Observed FULFILLS controls:
// act_eticaret: fulfills silme + basvuru_yanit (missing aydinlatma, veri_guvenligi, yurtdisi_aktarim)
CREATE (act_eticaret)-[:FULFILLS]->(ob_silme)
CREATE (act_eticaret)-[:FULFILLS]->(ob_basvuru_yanit)
// act_parmakizi: fulfills ONLY aydinlatma (missing veri_guvenligi, silme, basvuru_yanit, ozel_onlem, verbis)
CREATE (act_parmakizi)-[:FULFILLS]->(ob_aydinlatma)
// act_hastane: fulfills aydinlatma, verbis, veri_guvenligi, basvuru_yanit (missing ozel_onlem, silme)
CREATE (act_hastane)-[:FULFILLS]->(ob_aydinlatma)
CREATE (act_hastane)-[:FULFILLS]->(ob_verbis)
CREATE (act_hastane)-[:FULFILLS]->(ob_veri_guvenligi)
CREATE (act_hastane)-[:FULFILLS]->(ob_basvuru_yanit)
// act_bordro (COMPLIANT CONTROL GROUP #1): fulfills ALL 4 PersonalData obligations -> 0 sanctions!
CREATE (act_bordro)-[:FULFILLS]->(ob_aydinlatma)
CREATE (act_bordro)-[:FULFILLS]->(ob_veri_guvenligi)
CREATE (act_bordro)-[:FULFILLS]->(ob_silme)
CREATE (act_bordro)-[:FULFILLS]->(ob_basvuru_yanit)
// act_genetik_lab: fulfills ONLY aydinlatma (missing ALL other 6 obligations!)
CREATE (act_genetik_lab)-[:FULFILLS]->(ob_aydinlatma)
// act_fintech_kyc: fulfills aydinlatma, veri_guvenligi, verbis, basvuru_yanit (missing ozel_onlem, yurtdisi_aktarim, silme)
CREATE (act_fintech_kyc)-[:FULFILLS]->(ob_aydinlatma)
CREATE (act_fintech_kyc)-[:FULFILLS]->(ob_veri_guvenligi)
CREATE (act_fintech_kyc)-[:FULFILLS]->(ob_verbis)
CREATE (act_fintech_kyc)-[:FULFILLS]->(ob_basvuru_yanit)
// act_kamu_belediye (COMPLIANT CONTROL GROUP #2): fulfills ALL 4 PersonalData obligations -> 0 sanctions!
CREATE (act_kamu_belediye)-[:FULFILLS]->(ob_aydinlatma)
CREATE (act_kamu_belediye)-[:FULFILLS]->(ob_veri_guvenligi)
CREATE (act_kamu_belediye)-[:FULFILLS]->(ob_silme)
CREATE (act_kamu_belediye)-[:FULFILLS]->(ob_basvuru_yanit)
// act_ik_adli_sicil: fulfills aydinlatma, silme, basvuru_yanit (missing veri_guvenligi, ozel_onlem, verbis)
CREATE (act_ik_adli_sicil)-[:FULFILLS]->(ob_aydinlatma)
CREATE (act_ik_adli_sicil)-[:FULFILLS]->(ob_silme)
CREATE (act_ik_adli_sicil)-[:FULFILLS]->(ob_basvuru_yanit);


// ==================== SECTION B: RDFS ONTOLOGY DEFINITIONS ====================
// --- RDFS Ontology Classes (:Resource:Class) ---
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AdministrativeFine"}) SET c.label = "AdministrativeFine", c.comment = "KVKK Kurulu tarafından KVKK m. 18 uyarınca uygulanan idari para cezaları (Kabahatler). (Administrative monetary fines imposed by the SupervisoryAuthority.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AmendmentLaw"}) SET c.label = "AmendmentLaw", c.comment = "Mevcut kanunlarda değişiklik yapan reform kanunları (ör. 7499 sayılı 2024 Reform Kanunu). (Amending statutes modifying existing primary legislation.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) SET c.label = "Article", c.comment = "Bir mevzuat belgesinin içindeki bağımsız madde hükmü. (Individual statutory, constitutional, regulatory, or treaty article.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#BoardDecision"}) SET c.label = "BoardDecision", c.comment = "KVKK Kurulu tarafından yayımlanan bağlayıcı ilke kararları ve emsal düzenleyici kararlar. (Binding KVKK Board principle decisions and regulatory precedents.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Communique"}) SET c.label = "Communique", c.comment = "Yönetmelik ve kanun hükümlerinin usul-esas detaylarını açıklayan tebliğler. (Official communiques detailing procedural rules.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ConsentBasedBasis"}) SET c.label = "ConsentBasedBasis", c.comment = "İlgili kişinin bilgilendirmeye dayalı özgür iradesiyle verdiği açık rıza temelli hukuki sebep. (Processing grounded in explicit consent.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Constitution"}) SET c.label = "Constitution", c.comment = "Normlar hiyerarşisinin en üstündeki temel norm (T.C. Anayasası). (Supreme constitutional norm.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#CriminalPenalty"}) SET c.label = "CriminalPenalty", c.comment = "Ceza mahkemelerince TCK m. 135–138 uyarınca verilen hapis cezaları (Suçlar). (Criminal imprisonment penalties under the Turkish Penal Code.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#CrossBorderMechanism"}) SET c.label = "CrossBorderMechanism", c.comment = "KVKK m. 9 kapsamında yurt dışına aktarım için yeterlilik kararı veya standart sözleşme mekanizmaları. (Cross-border data transfer legal mechanisms under KVKK m. 9.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataController"}) SET c.label = "DataController", c.comment = "Veri işleme amaç ve vasıtalarını belirleyen asıl yükümlü aktör (Veri Sorumlusu — m. 3). (Party determining purposes and means of processing.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataProcessor"}) SET c.label = "DataProcessor", c.comment = "Veri sorumlusunun yetkisiyle onun adına veri işleyen aktör (Veri İşleyen — m. 3, m. 12/2). (Party processing data on behalf of a DataController.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataSubject"}) SET c.label = "DataSubject", c.comment = "Kişisel verisi işlenen gerçek kişi (İlgili Kişi — m. 3). (Natural person whose personal data is processed.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataSubjectRight"}) SET c.label = "DataSubjectRight", c.comment = "KVKK m. 11–14 kapsamında ilgili kişiye tanınan temel hak ve başvuru yolları. (Statutory rights granted to DataSubjects.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ExternalEntity"}) SET c.label = "ExternalEntity", c.comment = "Wikidata harici bilgi tabanından zenginleştirme sırasında bağlanan coğrafi, kurumsal veya kavramsal varlıklar. (External reference entities imported via Wikidata SPARQL enrichment.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#InternationalInstrument"}) SET c.label = "InternationalInstrument", c.comment = "Türk veri koruma hukukunu etkileyen uluslararası sözleşme, direktif ve tüzükler (GDPR, CoE 108, 95/46/EC). (International treaties, directives, and regulations shaping domestic data protection law.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#InternationalOrganization"}) SET c.label = "InternationalOrganization", c.comment = "Uluslararası veri koruma sözleşmelerini kabul eden uluslararası kuruluşlar (Avrupa Konseyi). (Intergovernmental organization.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#JudicialBody"}) SET c.label = "JudicialBody", c.comment = "Anayasal, cezai veya idari yargı denetimi yapan mahkemeler (AYM, Ceza ve İdare Mahkemeleri). (Constitutional, criminal, and administrative courts.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalActor"}) SET c.label = "LegalActor", c.comment = "Veri koruma ekosisteminde hak sahibi, yükümlü, yasama, yargı veya düzenleyici konumundaki tüm aktörler. (All legal actors and institutions participating in data governance.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) SET c.label = "LegalBasis", c.comment = "Kişisel veri işlemenin hukuka uygunluk sebeplerinin üst sınıfı (KVKK m. 5, 6, 9). (Top-level class for lawful grounds of processing.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) SET c.label = "LegalDocument", c.comment = "Anayasa, kanun, yönetmelik, tebliğ, uluslararası sözleşme ve kurul kararları gibi tam belgeler. (Complete legislative, regulatory, international, or precedent instruments.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) SET c.label = "LegalNorm", c.comment = "Türk ve uluslararası veri koruma hukukundaki tüm bağlayıcı veya referans normların üst sınıfı. (Top-level class for all legal instruments, statutory provisions, and binding board precedents.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegislativeBody"}) SET c.label = "LegislativeBody", c.comment = "Kanun yapma yetkisine sahip yasama organı (TBMM). (Parliamentary legislative body.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Ministry"}) SET c.label = "Ministry", c.comment = "Yürütme organı içinde ilgili bakanlıklar (T.C. Adalet Bakanlığı). (Government ministry.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) SET c.label = "Obligation", c.comment = "KVKK kapsamında veri sorumlularına yüklenen hukuki görevlerin üst sınıfı. (Top-level class for statutory compliance obligations.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PersonalData"}) SET c.label = "PersonalData", c.comment = "Kimliği belirli veya belirlenebilir gerçek kişiye ilişkin her türlü bilgi (KVKK m. 3). (Any information relating to an identified or identifiable natural person.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PreventiveObligation"}) SET c.label = "PreventiveObligation", c.comment = "Veri işlemeye başlamadan veya işleme anında sağlanması gereken önleyici yükümlülükler. (Ex-ante / preventive compliance duties.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}) SET c.label = "PrimaryLegislation", c.comment = "Normlar hiyerarşisinin üst basamağındaki asli mevzuat: Anayasa ve Kanunlar. (Higher-rank primary domestic legislation: Constitution and Statutes.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) SET c.label = "ProcessingActivity", c.comment = "Bir veri sorumlusunun yürüttüğü somut kurumsal veya kamusal kişisel veri işleme faaliyeti. (Concrete organizational data processing activity evaluated for compliance.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}) SET c.label = "ProtectedParty", c.comment = "KVKK ile temel hakları korunan gerçek kişi kategorisi. (Category of legally protected natural persons.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) SET c.label = "PublicAuthority", c.comment = "Yasama, yargı, yürütme, düzenleme veya uluslararası norm koyma yetkisine sahip kamu/uluslararası kurumlar. (Domestic or international public institutions holding legislative, judicial, or regulatory authority.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RegulatedEntity"}) SET c.label = "RegulatedEntity", c.comment = "KVKK yükümlülüklerine ve Kurul denetimine tabi aktörler (Veri Sorumlusu, Veri İşleyen). (Entities bound by KVKK compliance obligations.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Regulation"}) SET c.label = "Regulation", c.comment = "Kanunların uygulanmasını göstermek üzere çıkarılan yönetmelikler. (Administrative regulations implementing statutory provisions.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RemedialObligation"}) SET c.label = "RemedialObligation", c.comment = "Veri ihlali, ilgili kişi başvurusu, Kurul kararı veya imha aşamasında devreye giren düzeltici yükümlülükler. (Protective, incident-response, response-handling, and lifecycle erasure duties.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) SET c.label = "Sanction", c.comment = "KVKK ve TCK hükümlerinin ihlali halinde doğan tüm hukuki yaptırımların üst sınıfı. (Top-level class for legal sanctions.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) SET c.label = "SecondaryLegislation", c.comment = "Kanunlara dayanarak idari otoritelerce çıkarılan alt mevzuat: Yönetmelik, Tebliğ ve İlke Kararları. (Subordinate regulations, communiques, and regulatory decisions grounded in statutes.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecurityMeasure"}) SET c.label = "SecurityMeasure", c.comment = "TCK m. 140 & m. 60 uyarınca tüzel kişiler hakkında uygulanan güvenlik tedbirleri (izin iptali, müsadere). (Criminal security measures imposed on legal persons under TCK m. 140.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SpecialCategoryData"}) SET c.label = "SpecialCategoryData", c.comment = "Sağlık, biyometrik, genetik, ceza mahkumiyeti vb. sıkı şartlara tabi özel nitelikli kişisel veriler (KVKK m. 6). (Sensitive personal data subject to heightened safeguards; inherits all PersonalData obligations.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Statute"}) SET c.label = "Statute", c.comment = "TBMM tarafından çıkarılan kanunlar (ör. 6698 KVKK, 5237 TCK). (Parliamentary statutes.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#StatutoryExemptionBasis"}) SET c.label = "StatutoryExemptionBasis", c.comment = "Açık rıza aranmaksızın kanunla tanınan işleme şartları (m. 5/2 ve m. 6/3). (Non-consent statutory lawful bases.)";
MERGE (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SupervisoryAuthority"}) SET c.label = "SupervisoryAuthority", c.comment = "Kişisel Verileri Koruma Kurumu ve Kurulu (KVKK — m. 19–22). (Turkish Personal Data Protection Authority and Board.)";

// --- RDFS Class Hierarchy (subClassOf) ---
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AdministrativeFine"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AmendmentLaw"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Statute"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#BoardDecision"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Communique"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ConsentBasedBasis"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Constitution"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#CriminalPenalty"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#CrossBorderMechanism"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataController"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RegulatedEntity"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataProcessor"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RegulatedEntity"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataSubject"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#InternationalInstrument"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#InternationalOrganization"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#JudicialBody"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegislativeBody"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Ministry"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PreventiveObligation"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalActor"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalActor"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RegulatedEntity"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalActor"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Regulation"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#RemedialObligation"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecurityMeasure"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SpecialCategoryData"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PersonalData"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Statute"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#StatutoryExemptionBasis"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) MERGE (a)-[:subClassOf]->(b);
MATCH (a:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SupervisoryAuthority"}), (b:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (a)-[:subClassOf]->(b);

// --- RDFS Ontology Properties (:Resource:Property) ---
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ACTS_ON_BEHALF_OF"}) SET p.label = "ACTS_ON_BEHALF_OF", p.comment = "Veri işleyenin veri sorumlusu adına hareket ettiğini gösterir (KVKK m. 3, m. 12/2).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ADJUDICATES"}) SET p.label = "ADJUDICATES", p.comment = "Yargı organının hükmettiği ceza/güvenlik tedbiri veya itiraz incelemesini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AFFILIATED_WITH"}) SET p.label = "AFFILIATED_WITH", p.comment = "İki kamu otoritesi arasındaki kurumsal ilişki veya üye seçimi bağını gösterir (ör. KVKK — Adalet Bakanlığı, TBMM).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AGGRAVATED_PENALTY_APPLIES"}) SET p.label = "AGGRAVATED_PENALTY_APPLIES", p.comment = "[Inferred - Stage 3 Chained] TCK m. 135/2 uyarınca özel nitelikli veri işleyip m. 135 riskine maruz kalan süreçlerde %50 artırımlı ceza.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AMENDS"}) SET p.label = "AMENDS", p.comment = "Bir reform/değişiklik kanununun (ör. 7499 s.K.) değiştirdiği kanun veya maddeleri gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#APPLIES_TO"}) SET p.label = "APPLIES_TO", p.comment = "İlgili kişinin KVKK m. 13 uyarınca veri sorumlusuna zorunlu ilk başvuru yolunu gösterir (30 gün).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BASED_ON"}) SET p.label = "BASED_ON", p.comment = "Normlar hiyerarşisi kuralı: Yalnızca ikincil mevzuat bir üst mevzuata (Kanun) dayanabilir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BOUND_BY_PRECEDENT"}) SET p.label = "BOUND_BY_PRECEDENT", p.comment = "[Inferred - Stage 2 Chained] Bir sürecin tabi olduğu zorunlu yükümlülük veya maddenin yorumlandığı Kurul İlke Kararına bağlanması.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#COMPLAINS_TO"}) SET p.label = "COMPLAINS_TO", p.comment = "İlgili kişinin KVKK m. 14 uyarınca Kurula şikayet yolunu gösterir (30/60 gün).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DEFINES_OBLIGATION"}) SET p.label = "DEFINES_OBLIGATION", p.comment = "Bir kanun maddesinin tanımladığı uyum yükümlülüğünü gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DERIVES_AUTHORITY_FROM"}) SET p.label = "DERIVES_AUTHORITY_FROM", p.comment = "[Inferred - Transitive] BASED_ON + GROUNDED_IN geçişliliğiyle tüm ikincil mevzuat ve Kurul kararlarının anayasal dayanağı.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENACTED_BY"}) SET p.label = "ENACTED_BY", p.comment = "Bir kanunu yasalaştıran parlamento organını (TBMM) gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENFORCED_BY"}) SET p.label = "ENFORCED_BY", p.comment = "Bir yükümlülüğün ihlali halinde devreye giren idari veya cezai yaptırımı gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ESTABLISHES_BASIS"}) SET p.label = "ESTABLISHES_BASIS", p.comment = "Bir kanun maddesinin öngördüğü veri işleme hukuki sebebini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXPOSED_TO_SANCTION"}) SET p.label = "EXPOSED_TO_SANCTION", p.comment = "[Inferred - Stage 2 Chained] Zorunlu yükümlülükler ile yerine getirilen kontroller arasındaki uyum açığından doğan yaptırım riski.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXTERNAL_KB_LINK"}) SET p.label = "EXTERNAL_KB_LINK", p.comment = "Wikidata harici bilgi tabanından (source: 'wikidata') elde edilen harici bağlantıların üst ilişkisi.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#FULFILLS"}) SET p.label = "FULFILLS", p.comment = "Bir faaliyetin fiilen yerine getirdiği gözlemlenen uyum kontrolünü gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}) SET p.label = "GOVERNANCE_LINK", p.comment = "Kamu/uluslararası otoritelerin yasama, yargı, denetim ve atama yetkilerini gruplayan üst ilişki.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GRANTS_RIGHT"}) SET p.label = "GRANTS_RIGHT", p.comment = "Bir kanun maddesinin ilgili kişiye tanıdığı temel hakkı gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GROUNDED_IN"}) SET p.label = "GROUNDED_IN", p.comment = "Bir kanunun anayasal dayanağını gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HARMONIZED_WITH"}) SET p.label = "HARMONIZED_WITH", p.comment = "Ulusal bir mevzuat veya maddenin uluslararası bir enstrümanla (GDPR, CoE 108, 95/46/EC) uyum/ilham ilişkisini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HAS_RIGHT"}) SET p.label = "HAS_RIGHT", p.comment = "İlgili kişinin sahip olduğu kanuni hakları gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPACTS_IF_AMENDED"}) SET p.label = "IMPACTS_IF_AMENDED", p.comment = "[Inferred - Transitive] Çok adımlı REFERS_TO zinciri (2–5 hop) üzerinden bir madde değişikliğinin dolaylı etkilediği bağlı maddeler.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPOSES"}) SET p.label = "IMPOSES", p.comment = "Yetki sınırı kuralı: KVKK Kurulu yalnızca idari para cezası kesebilir (hapis cezası ceza mahkemelerine aittir).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#INTERPRETS"}) SET p.label = "INTERPRETS", p.comment = "KVKK Kurulu ilke kararının yorumladığı ve somutlaştırdığı kanun maddesini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ISSUED_BY"}) SET p.label = "ISSUED_BY", p.comment = "Bir mevzuatı, ilke kararını veya uluslararası sözleşmeyi çıkaran/kabul eden otoriteyi gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#JOINTLY_LIABLE_FOR"}) SET p.label = "JOINTLY_LIABLE_FOR", p.comment = "[Inferred] KVKK m. 12/2 uyarınca veri işleyenin veri güvenliği tedbirlerinde veri sorumlusu ile müşterek sorumluluğu.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#LEGAL_PROVISION_EFFECT"}) SET p.label = "LEGAL_PROVISION_EFFECT", p.comment = "Bir kanun maddesinin doğurduğu normatif işlevlerin (yükümlülük, hak veya hukuki sebep) üst ilişkisi.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#MUST_COMPLY_WITH"}) SET p.label = "MUST_COMPLY_WITH", p.comment = "[Inferred - Stage 1] RDFS PersonalData/SpecialCategoryData kalıtımı ve yurt dışı aktarım kuralıyla türetilen zorunlu yükümlülük.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) SET p.label = "NORMATIVE_DEPENDENCY", p.comment = "İki hukuk normu arasındaki her türlü dayanak, anayasal temel, değişiklik, yorum veya atıf bağımlılığının üst ilişkisi.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PART_OF"}) SET p.label = "PART_OF", p.comment = "Bir maddenin ait olduğu mevzuat belgesine bağını gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PROCESSES"}) SET p.label = "PROCESSES", p.comment = "Bir kurumsal faaliyetin işlediği kişisel veri kategorisini gösterir (SpecialCategoryData alt sınıfı geçerlidir).";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REFERS_TO"}) SET p.label = "REFERS_TO", p.comment = "Bir mevzuat maddesinin başka bir maddeye açık hukuki atfını gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#RELIES_ON"}) SET p.label = "RELIES_ON", p.comment = "Bir faaliyetin dayandığı hukuki işleme sebebini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REVIEWS_APPEALS_AGAINST"}) SET p.label = "REVIEWS_APPEALS_AGAINST", p.comment = "Yargı organının bir idari otoritenin kararlarına karşı yapılan itiraz/iptal davalarını incelemesini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}) SET p.label = "SANCTION_LINK", p.comment = "Bir madde, yükümlülük veya faaliyetin yaptırımla bağlantısını temsil eden üst ilişki.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SUBJECT_TO_ENFORCEMENT_BY"}) SET p.label = "SUBJECT_TO_ENFORCEMENT_BY", p.comment = "[Inferred - Stage 3 Chained] Uyum açığı bulunan bir sürecin maruz kaldığı yaptırıma göre yetkili denetim/yargı merciine bağlanması.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#TRIGGERS_SANCTION"}) SET p.label = "TRIGGERS_SANCTION", p.comment = "Bir yaptırım maddesinin öngördüğü cezayı veya güvenlik tedbirini gösterir.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_APPLIES_TO_JURISDICTION"}) SET p.label = "WD_APPLIES_TO_JURISDICTION", p.comment = "[Wikidata P1001/P17] Bir mevzuat veya kurumun Wikidata'da tanımlı yetki/ülke alanı.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_HEADQUARTERED_IN"}) SET p.label = "WD_HEADQUARTERED_IN", p.comment = "[Wikidata P159] Bir kamu veya uluslararası kurumun Wikidata'daki merkez şehri.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_PART_OF"}) SET p.label = "WD_PART_OF", p.comment = "[Wikidata P361/P279] Bir kurumun veya hukuki kavramın Wikidata'daki üst sınıfı veya parçası olduğu yapı.";
MERGE (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_REPLACES"}) SET p.label = "WD_REPLACES", p.comment = "[Wikidata P1365] Bir yasal düzenlemenin Wikidata'ya göre yürürlükten kaldırdığı/yerine geçtiği önceki düzenleme.";

// --- RDFS Property Hierarchy (subPropertyOf), Domain & Range ---
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ADJUDICATES"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AFFILIATED_WITH"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AGGRAVATED_PENALTY_APPLIES"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AMENDS"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BASED_ON"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DEFINES_OBLIGATION"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#LEGAL_PROVISION_EFFECT"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DERIVES_AUTHORITY_FROM"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENFORCED_BY"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ESTABLISHES_BASIS"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#LEGAL_PROVISION_EFFECT"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXPOSED_TO_SANCTION"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GRANTS_RIGHT"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#LEGAL_PROVISION_EFFECT"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GROUNDED_IN"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HARMONIZED_WITH"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPACTS_IF_AMENDED"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPOSES"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#INTERPRETS"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REFERS_TO"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REVIEWS_APPEALS_AGAINST"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#TRIGGERS_SANCTION"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_APPLIES_TO_JURISDICTION"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXTERNAL_KB_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_HEADQUARTERED_IN"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXTERNAL_KB_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_PART_OF"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXTERNAL_KB_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (a:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_REPLACES"}), (b:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXTERNAL_KB_LINK"}) MERGE (a)-[:subPropertyOf]->(b);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ACTS_ON_BEHALF_OF"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataProcessor"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ADJUDICATES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#JudicialBody"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AFFILIATED_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AGGRAVATED_PENALTY_APPLIES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AMENDS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AmendmentLaw"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#APPLIES_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BASED_ON"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BOUND_BY_PRECEDENT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#COMPLAINS_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DEFINES_OBLIGATION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DERIVES_AUTHORITY_FROM"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SecondaryLegislation"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENACTED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENFORCED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ESTABLISHES_BASIS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXPOSED_TO_SANCTION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#FULFILLS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GOVERNANCE_LINK"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GRANTS_RIGHT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GROUNDED_IN"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Statute"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HARMONIZED_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HAS_RIGHT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProtectedParty"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPACTS_IF_AMENDED"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPOSES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SupervisoryAuthority"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#INTERPRETS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#BoardDecision"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ISSUED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#JOINTLY_LIABLE_FOR"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataProcessor"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#LEGAL_PROVISION_EFFECT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#MUST_COMPLY_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PART_OF"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PROCESSES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REFERS_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#RELIES_ON"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REVIEWS_APPEALS_AGAINST"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#JudicialBody"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SUBJECT_TO_ENFORCEMENT_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ProcessingActivity"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#TRIGGERS_SANCTION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_HEADQUARTERED_IN"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_REPLACES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (p)-[:domain]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ACTS_ON_BEHALF_OF"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataController"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ADJUDICATES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AFFILIATED_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AGGRAVATED_PENALTY_APPLIES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#CriminalPenalty"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#AMENDS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#APPLIES_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataController"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BASED_ON"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PrimaryLegislation"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#BOUND_BY_PRECEDENT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#BoardDecision"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#COMPLAINS_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#SupervisoryAuthority"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DEFINES_OBLIGATION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#DERIVES_AUTHORITY_FROM"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Constitution"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENACTED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegislativeBody"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ENFORCED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ESTABLISHES_BASIS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#EXPOSED_TO_SANCTION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#FULFILLS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GRANTS_RIGHT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataSubjectRight"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#GROUNDED_IN"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Constitution"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HARMONIZED_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#HAS_RIGHT"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#DataSubjectRight"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPACTS_IF_AMENDED"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#IMPOSES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#AdministrativeFine"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#INTERPRETS"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#ISSUED_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#JOINTLY_LIABLE_FOR"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#MUST_COMPLY_WITH"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Obligation"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#NORMATIVE_DEPENDENCY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalNorm"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PART_OF"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalDocument"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#PROCESSES"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PersonalData"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REFERS_TO"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Article"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#RELIES_ON"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#LegalBasis"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#REVIEWS_APPEALS_AGAINST"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SANCTION_LINK"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#SUBJECT_TO_ENFORCEMENT_BY"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#PublicAuthority"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#TRIGGERS_SANCTION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#Sanction"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_APPLIES_TO_JURISDICTION"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ExternalEntity"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_HEADQUARTERED_IN"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ExternalEntity"}) MERGE (p)-[:range]->(c);
MATCH (p:Resource:Property {uri: "http://example.org/turkish-law/kvkk#WD_PART_OF"}), (c:Resource:Class {uri: "http://example.org/turkish-law/kvkk#ExternalEntity"}) MERGE (p)-[:range]->(c);

// ==================== SECTION C: INSTANCE_OF & CHAINED INFERENCE ====================
// ============================================================================
// INF 528 - Final Project - Task 2: INSTANCE_OF Links & 8 Chained Cypher Inference Rules
// Prerequisite:
//   1. cypher/01_lpg_create.cypher executed (105 domain nodes, 224 explicit rels)
//   2. ontology/load_ontology.py executed via rdflib-neo4j (kvkk_ontology.ttl)
//
// Chained Inference Pipeline (4 stages, all marked with inferred: true):
//   Stage 1 -> Rule 1 (MUST_COMPLY_WITH via RDFS subClassOf* inheritance)
//   Stage 2 -> Rule 2 (EXPOSED_TO_SANCTION chained on Rule 1)
//           -> Rule 7 (BOUND_BY_PRECEDENT chained on Rule 1 + BoardDecision)
//   Stage 3 -> Rule 3 (AGGRAVATED_PENALTY_APPLIES chained on Rule 2)
//           -> Rule 8 (SUBJECT_TO_ENFORCEMENT_BY chained on Rule 2 + Authority/Court)
//   Plus    -> Rule 4 (JOINTLY_LIABLE_FOR), Rule 5 (IMPACTS_IF_AMENDED 2..5 hops),
//              Rule 6 (DERIVES_AUTHORITY_FROM transitive constitutional grounding)
// ============================================================================

// --- PART 1: Connect every non-Resource node to its RDFS ontology class (INSTANCE_OF) ---
MATCH (n)
WHERE NOT n:Resource
MATCH (c:Resource:Class)
WHERE c.label IN labels(n)
MERGE (n)-[:INSTANCE_OF]->(c);

// --- PART 2: 8 Chained & Transitive Cypher Inference Rules (all marked inferred: true) ---

// Rule 1 [STAGE 1] (MUST_COMPLY_WITH): Derive mandatory obligations via RDFS
// PersonalData / SpecialCategoryData inheritance (subClassOf*0..) and cross-border flag.
MATCH (act:ProcessingActivity)-[:PROCESSES]->(d)-[:INSTANCE_OF]->(dClass:Resource:Class)
MATCH (dClass)-[:subClassOf*0..]->(targetClass:Resource:Class)
MATCH (ob)-[:INSTANCE_OF]->(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: "Obligation"})
WHERE ob.appliesToClass = targetClass.label
  AND coalesce(ob.conditionalOnly, false) = false
  AND (coalesce(ob.crossBorderOnly, false) = false OR coalesce(act.crossBorderTransfer, false) = true)
WITH act, ob,
     collect(DISTINCT d.name) AS triggerData,
     collect(DISTINCT targetClass.label) AS matchedClasses
MERGE (act)-[r:MUST_COMPLY_WITH]->(ob)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "RDFS_DataCategory_Inheritance_Rule",
    r.viaData = triggerData,
    r.viaOntologyClass = matchedClasses;

// Rule 2 [STAGE 2 — CHAINED ON RULE 1] (EXPOSED_TO_SANCTION): Derive sanction exposure
// whenever an inferred MUST_COMPLY_WITH obligation is not covered by an observed FULFILLS edge.
MATCH (act:ProcessingActivity)-[:MUST_COMPLY_WITH {inferred: true}]->(ob)-[:ENFORCED_BY]->(s)
WHERE NOT EXISTS { MATCH (act)-[:FULFILLS]->(ob) }
WITH act, s, collect(DISTINCT ob.name) AS missingObligations
MERGE (act)-[r:EXPOSED_TO_SANCTION]->(s)
SET r.inferred = true,
    r.chainStage = 2,
    r.rule = "Chained_Compliance_Gap_Sanction_Rule",
    r.dueToMissingObligations = missingObligations;

// Rule 3 [STAGE 3 — CHAINED ON RULE 2] (AGGRAVATED_PENALTY_APPLIES): TCK m. 135/2 (+50%
// prison increase -> 1.5-4.5 years) applies when an activity processes SpecialCategoryData
// AND is exposed via Rule 2 to TCK m. 135.
MATCH (act:ProcessingActivity)-[:PROCESSES]->(d)-[:INSTANCE_OF]->(:Resource:Class {label: "SpecialCategoryData"})
MATCH (act)-[:EXPOSED_TO_SANCTION {inferred: true}]->(s:CriminalPenalty {id: "sanc_tck_135"})
WITH act, s, collect(DISTINCT d.name) AS sensitiveData
MERGE (act)-[r:AGGRAVATED_PENALTY_APPLIES]->(s)
SET r.inferred = true,
    r.chainStage = 3,
    r.rule = "Chained_TCK_135_2_Aggravated_Penalty_Rule",
    r.legalBasis = "TCK m. 135/2 (+50% artırım)",
    r.adjustedMinYears = 1.5,
    r.adjustedMaxYears = 4.5,
    r.triggeredByData = sensitiveData;

// Rule 4 (JOINTLY_LIABLE_FOR): KVKK m. 12/2 joint liability of DataProcessor
// acting on behalf of DataController strictly for technical/administrative security measures.
MATCH (dp:DataProcessor)-[:ACTS_ON_BEHALF_OF]->(:DataController)
MATCH (ob:RemedialObligation {id: "ob_veri_guvenligi"})
MERGE (dp)-[r:JOINTLY_LIABLE_FOR]->(ob)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "KVKK_12_2_Joint_Liability_Rule",
    r.scopeNote = "KVKK m. 12/2 müşterek sorumluluğu yalnızca teknik ve idari veri güvenliği tedbirleri içindir; 72 saatlik ihlal bildirimi m. 12/5 uyarınca veri sorumlusuna aittir.",
    r.legalBasis = "KVKK m. 12/2 (Teknik ve idari güvenlik tedbirlerinde müşterek sorumluluk)";

// Rule 5 [TRANSITIVE 2..5 HOPS] (IMPACTS_IF_AMENDED): Normative amendment ripple effect
// across multi-hop REFERS_TO citation chains (2 to 5 hops, excluding direct 1-hop references).
MATCH path = (downstream:Article)-[:REFERS_TO*2..5]->(upstream:Article)
WHERE downstream <> upstream
  AND NOT EXISTS { MATCH (downstream)-[:REFERS_TO]->(upstream) }
WITH upstream, downstream, min(length(path)) AS hops
MERGE (upstream)-[r:IMPACTS_IF_AMENDED]->(downstream)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "Transitive_Normative_Impact_Rule",
    r.hopDistance = hops;

// Rule 6 [TRANSITIVE HIERARCHY] (DERIVES_AUTHORITY_FROM): Constitutional grounding of all
// SecondaryLegislation (Regulation, Communique, BoardDecision) via BASED_ON + GROUNDED_IN.
MATCH (sec)-[:INSTANCE_OF]->(:Resource:Class)-[:subClassOf*0..]->(:Resource:Class {label: "SecondaryLegislation"})
MATCH (sec)-[:BASED_ON]->(stat:Statute)-[:GROUNDED_IN]->(con:Constitution)
MERGE (sec)-[r:DERIVES_AUTHORITY_FROM]->(con)
SET r.inferred = true,
    r.chainStage = 1,
    r.rule = "Normative_Hierarchy_Transitivity_Rule",
    r.viaStatute = stat.name;

// Rule 7 [STAGE 2 — CHAINED ON RULE 1] (BOUND_BY_PRECEDENT): Whenever a ProcessingActivity
// MUST_COMPLY_WITH (inferred) an obligation defined by an Article interpreted by a KVKK
// BoardDecision, the activity is automatically bound by that Board precedent decision.
MATCH (act:ProcessingActivity)-[:MUST_COMPLY_WITH {inferred: true}]->(ob)<-[:DEFINES_OBLIGATION]-(art:Article)<-[:INTERPRETS]-(dec:BoardDecision)
WITH act, dec, collect(DISTINCT ob.name) AS viaObligations, collect(DISTINCT art.name) AS viaArticles
MERGE (act)-[r:BOUND_BY_PRECEDENT]->(dec)
SET r.inferred = true,
    r.chainStage = 2,
    r.rule = "Chained_Board_Precedent_Binding_Rule",
    r.viaObligations = viaObligations,
    r.viaArticles = viaArticles;

// Rule 8 [STAGE 3 — CHAINED ON RULE 2] (SUBJECT_TO_ENFORCEMENT_BY): Whenever an activity is
// EXPOSED_TO_SANCTION (inferred), link it to the competent enforcement authority (KVKK Board
// for AdministrativeFines via IMPOSES; Turkish Criminal Courts for CriminalPenalties via ADJUDICATES).
MATCH (act:ProcessingActivity)-[:EXPOSED_TO_SANCTION {inferred: true}]->(s)<-[:IMPOSES|ADJUDICATES]-(auth)
WHERE auth:SupervisoryAuthority OR auth:JudicialBody
WITH act, auth, collect(DISTINCT s.name) AS viaSanctions
MERGE (act)-[r:SUBJECT_TO_ENFORCEMENT_BY]->(auth)
SET r.inferred = true,
    r.chainStage = 3,
    r.rule = "Chained_Enforcement_Jurisdiction_Rule",
    r.viaSanctions = viaSanctions;


// ==================== SECTION D: WIKIDATA EXTERNAL KB ENRICHMENT ====================
// ============================================================================
// INF 528 - Final Project - Task 6: Wikidata External Knowledge Base Enrichment
// Retrieved live from https://query.wikidata.org/sparql at 2026-12-22T00:53:03Z
// Provenance tagging: all Wikidata edges carry `source: "wikidata"`
// ============================================================================

MATCH (n:Constitution {id: "doc_anayasa"}) SET n.wikidata_id = "Q646519", n.wd_uri = "https://www.wikidata.org/entity/Q646519", n.wd_source = "wikidata", n.wd_label_en = "Constitution of Turkey", n.wd_description_en = "constitution", n.wd_description_tr = "1982 yılından beri yürürlükte olan Türkiye Anayasası", n.wd_inception = "1982-11-07", n.wd_instance_of = ["constitution"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:Constitution {id: "doc_anayasa"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P17", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q847801"}) SET e.wikidata_id = "Q847801", e.name = "1961-1982 TC Anayasası", e.name_en = "Turkish Constitution of 1961", e.wd_type = 'PredecessorLegislation', e.source = 'wikidata';
MATCH (n:Constitution {id: "doc_anayasa"}), (e:ExternalEntity {id: "wd_Q847801"}) MERGE (n)-[r:WD_REPLACES]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1365", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:Statute {id: "doc_kvkk"}) SET n.wikidata_id = "Q12808674", n.wd_uri = "https://www.wikidata.org/entity/Q12808674", n.wd_source = "wikidata", n.wd_label_en = "Law on the Protection of Personal Data", n.wd_description_en = "legislation in Turkey", n.wd_description_tr = "Türkiye'de bir kanun", n.wd_publication_date = "2016-04-07", n.wd_instance_of = ["statute"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:Statute {id: "doc_kvkk"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:Statute {id: "doc_tck"}) SET n.wikidata_id = "Q1747281", n.wd_uri = "https://www.wikidata.org/entity/Q1747281", n.wd_source = "wikidata", n.wd_label_en = "Turkish Penal Code", n.wd_description_en = "document regulating the core matter of criminal law in Turkey", n.wd_description_tr = "Türkiye'de yürürlükte bulunan ceza yasası", n.wd_publication_date = "2004-10-12", n.wd_instance_of = ["criminal code"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:Statute {id: "doc_tck"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:InternationalInstrument {id: "doc_gdpr"}) SET n.wikidata_id = "Q1172506", n.wd_uri = "https://www.wikidata.org/entity/Q1172506", n.wd_source = "wikidata", n.wd_label_en = "General Data Protection Regulation", n.wd_description_en = "European Union regulation on the processing of personal data", n.wd_publication_date = "2016-05-04", n.wd_effective_date = "2018-05-25", n.wd_short_names = ["GDPR"], n.wd_instance_of = ["regulation of the European Union", "cyber-security regulation"];
MERGE (e:ExternalEntity {id: "wd_Q8932"}) SET e.wikidata_id = "Q8932", e.name = "Avrupa Ekonomik Alanı", e.name_en = "European Economic Area", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:InternationalInstrument {id: "doc_gdpr"}), (e:ExternalEntity {id: "wd_Q8932"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:InternationalInstrument {id: "doc_coe_108"}) SET n.wikidata_id = "Q2996334", n.wd_uri = "https://www.wikidata.org/entity/Q2996334", n.wd_source = "wikidata", n.wd_label_en = "Convention for the Protection of Individuals with regard to Automatic Processing of Personal Data", n.wd_description_en = "1981 Council of Europe treaty", n.wd_publication_date = "1981-01-28", n.wd_effective_date = "1985-10-01", n.wd_instance_of = ["Council of Europe treaty"];
MERGE (e:ExternalEntity {id: "wd_Q25230"}) SET e.wikidata_id = "Q25230", e.name = "Guernsey Kraliyet Muhafızlığı", e.name_en = "Guernsey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:InternationalInstrument {id: "doc_coe_108"}), (e:ExternalEntity {id: "wd_Q25230"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:InternationalInstrument {id: "doc_eu_dir_95_46"}) SET n.wikidata_id = "Q911488", n.wd_uri = "https://www.wikidata.org/entity/Q911488", n.wd_source = "wikidata", n.wd_label_en = "Data Protection Directive", n.wd_description_en = "directive", n.wd_publication_date = "1995-01-01", n.wd_instance_of = ["directive of the European Union"];
MERGE (e:ExternalEntity {id: "wd_Q458"}) SET e.wikidata_id = "Q458", e.name = "Avrupa Birliği", e.name_en = "European Union", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:InternationalInstrument {id: "doc_eu_dir_95_46"}), (e:ExternalEntity {id: "wd_Q458"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:SupervisoryAuthority {id: "actor_kurul"}) SET n.wikidata_id = "Q61072436", n.wd_uri = "https://www.wikidata.org/entity/Q61072436", n.wd_source = "wikidata", n.wd_label_en = "Personal Data Protection Authority", n.wd_description_en = "Turkish Data Protection Authority", n.wd_official_website = "https://www.kvkk.gov.tr/", n.wd_instance_of = ["data protection authority"];
MATCH (n:LegislativeBody {id: "actor_tbmm"}) SET n.wikidata_id = "Q274918", n.wd_uri = "https://www.wikidata.org/entity/Q274918", n.wd_source = "wikidata", n.wd_label_en = "Grand National Assembly of Turkey", n.wd_description_en = "Parliament of the Republic of Turkey", n.wd_description_tr = "Türkiye Cumhuriyeti'nin parlamentosu", n.wd_inception = "1920-04-23", n.wd_official_website = "https://www.tbmm.gov.tr/", n.wd_short_names = ["GNAT", "TBMM"], n.wd_seats = 600, n.wd_instance_of = ["unicameral legislature"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:LegislativeBody {id: "actor_tbmm"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q25907014"}) SET e.wikidata_id = "Q25907014", e.name = "III. TBMM Binası", e.name_en = "Third building of the Grand National Assembly of Turkey", e.wd_type = 'HeadquartersCity', e.source = 'wikidata';
MATCH (n:LegislativeBody {id: "actor_tbmm"}), (e:ExternalEntity {id: "wd_Q25907014"}) MERGE (n)-[r:WD_HEADQUARTERED_IN]->(e) SET r.source = 'wikidata', r.wikidataProperty = 'P159', r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:JudicialBody {id: "actor_aym"}) SET n.wikidata_id = "Q2037815", n.wd_uri = "https://www.wikidata.org/entity/Q2037815", n.wd_source = "wikidata", n.wd_label_en = "Constitutional Court of Turkey", n.wd_description_en = "lawyer to appeal and the State Council of Higher Courts and the Supreme Military", n.wd_description_tr = "Türkiye'deki en yüksek yargısal devlet organı", n.wd_inception = "1961-01-01", n.wd_official_website = "https://www.anayasa.gov.tr/", n.wd_instance_of = ["constitutional court", "supreme court"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:JudicialBody {id: "actor_aym"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q1020646"}) SET e.wikidata_id = "Q1020646", e.name = "Çankaya", e.name_en = "Çankaya", e.wd_type = 'HeadquartersCity', e.source = 'wikidata';
MATCH (n:JudicialBody {id: "actor_aym"}), (e:ExternalEntity {id: "wd_Q1020646"}) MERGE (n)-[r:WD_HEADQUARTERED_IN]->(e) SET r.source = 'wikidata', r.wikidataProperty = 'P159', r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:Ministry {id: "actor_adalet_bak"}) SET n.wikidata_id = "Q4294877", n.wd_uri = "https://www.wikidata.org/entity/Q4294877", n.wd_source = "wikidata", n.wd_label_en = "Ministry of Justice", n.wd_description_en = "justice ministry of Turkey", n.wd_description_tr = "Türkiye'de bir bakanlık", n.wd_inception = "1920-01-01", n.wd_official_website = "http://www.justice.gov.tr/", n.wd_instance_of = ["justice ministry"];
MERGE (e:ExternalEntity {id: "wd_Q43"}) SET e.wikidata_id = "Q43", e.name = "Türkiye", e.name_en = "Turkey", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:Ministry {id: "actor_adalet_bak"}), (e:ExternalEntity {id: "wd_Q43"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P1001", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q3640"}) SET e.wikidata_id = "Q3640", e.name = "Ankara", e.name_en = "Ankara", e.wd_type = 'HeadquartersCity', e.source = 'wikidata';
MATCH (n:Ministry {id: "actor_adalet_bak"}), (e:ExternalEntity {id: "wd_Q3640"}) MERGE (n)-[r:WD_HEADQUARTERED_IN]->(e) SET r.source = 'wikidata', r.wikidataProperty = 'P159', r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:InternationalOrganization {id: "actor_coe"}) SET n.wikidata_id = "Q8908", n.wd_uri = "https://www.wikidata.org/entity/Q8908", n.wd_source = "wikidata", n.wd_label_en = "Council of Europe", n.wd_description_en = "International organisation founded in 1949", n.wd_description_tr = "devletler arası kuruluş", n.wd_inception = "1949-05-05", n.wd_official_website = "https://www.coe.int", n.wd_short_names = ["CoE"], n.wd_instance_of = ["organization", "intergovernmental organization"];
MERGE (e:ExternalEntity {id: "wd_Q142"}) SET e.wikidata_id = "Q142", e.name = "Fransa", e.name_en = "France", e.wd_type = 'Jurisdiction/Country', e.source = 'wikidata';
MATCH (n:InternationalOrganization {id: "actor_coe"}), (e:ExternalEntity {id: "wd_Q142"}) MERGE (n)-[r:WD_APPLIES_TO_JURISDICTION]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P17", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q465591"}) SET e.wikidata_id = "Q465591", e.name = "Palace of Europe", e.name_en = "Palace of Europe", e.wd_type = 'HeadquartersCity', e.source = 'wikidata';
MATCH (n:InternationalOrganization {id: "actor_coe"}), (e:ExternalEntity {id: "wd_Q465591"}) MERGE (n)-[r:WD_HEADQUARTERED_IN]->(e) SET r.source = 'wikidata', r.wikidataProperty = 'P159', r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:SpecialCategoryData {id: "data_biyometrik"}) SET n.wikidata_id = "Q177765", n.wd_uri = "https://www.wikidata.org/entity/Q177765", n.wd_source = "wikidata", n.wd_label_en = "biometrics", n.wd_description_en = "metrics related to an individual's characteristics", n.wd_instance_of = ["science"];
MERGE (e:ExternalEntity {id: "wd_Q12453"}) SET e.wikidata_id = "Q12453", e.name = "ölçme", e.name_en = "measurement", e.wd_type = 'WikidataConcept', e.source = 'wikidata';
MATCH (n:SpecialCategoryData {id: "data_biyometrik"}), (e:ExternalEntity {id: "wd_Q12453"}) MERGE (n)-[r:WD_PART_OF]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P279", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:SpecialCategoryData {id: "data_saglik"}) SET n.wikidata_id = "Q1324077", n.wd_uri = "https://www.wikidata.org/entity/Q1324077", n.wd_source = "wikidata", n.wd_label_en = "medical record", n.wd_description_en = "systematic documentation of a single patient's medical history and care across time", n.wd_instance_of = ["personal data"];
MERGE (e:ExternalEntity {id: "wd_Q49848"}) SET e.wikidata_id = "Q49848", e.name = "belge", e.name_en = "document", e.wd_type = 'WikidataConcept', e.source = 'wikidata';
MATCH (n:SpecialCategoryData {id: "data_saglik"}), (e:ExternalEntity {id: "wd_Q49848"}) MERGE (n)-[r:WD_PART_OF]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P279", r.retrievedAt = "2026-12-22T00:53:03Z";
MERGE (e:ExternalEntity {id: "wd_Q70332289"}) SET e.wikidata_id = "Q70332289", e.name = "record", e.name_en = "record", e.wd_type = 'WikidataConcept', e.source = 'wikidata';
MATCH (n:SpecialCategoryData {id: "data_saglik"}), (e:ExternalEntity {id: "wd_Q70332289"}) MERGE (n)-[r:WD_PART_OF]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P279", r.retrievedAt = "2026-12-22T00:53:03Z";
MATCH (n:SpecialCategoryData {id: "data_genetik"}) SET n.wikidata_id = "Q25636934", n.wd_uri = "https://www.wikidata.org/entity/Q25636934", n.wd_source = "wikidata", n.wd_label_en = "genetic data", n.wd_instance_of = ["Digital sequence information"];
MATCH (n:ConsentBasedBasis {id: "basis_acik_riza"}) SET n.wikidata_id = "Q764527", n.wd_uri = "https://www.wikidata.org/entity/Q764527", n.wd_source = "wikidata", n.wd_label_en = "informed consent", n.wd_description_en = "process by means of which a participant agrees to be the subject", n.wd_instance_of = ["legal term or legal concept"];
MERGE (e:ExternalEntity {id: "wd_Q99439927"}) SET e.wikidata_id = "Q99439927", e.name = "declaration of consent", e.name_en = "declaration of consent", e.wd_type = 'WikidataConcept', e.source = 'wikidata';
MATCH (n:ConsentBasedBasis {id: "basis_acik_riza"}), (e:ExternalEntity {id: "wd_Q99439927"}) MERGE (n)-[r:WD_PART_OF]->(e) SET r.source = 'wikidata', r.wikidataProperty = "P279", r.retrievedAt = "2026-12-22T00:53:03Z";

// Connect all Wikidata :ExternalEntity nodes to the RDFS ontology class
MATCH (e:ExternalEntity), (c:Resource:Class {label: 'ExternalEntity'})
MERGE (e)-[:INSTANCE_OF]->(c);


// ==================== SECTION E: PERFORMANCE RANGE INDEXES ====================
// ============================================================================
// INF 528 - Final Project - Task 5 (Part A): Performance Optimization — Range Indexes
// Creates Neo4j Range Indexes on the most frequently queried domain, ontology,
// and Wikidata labels/properties for fast NodeIndexSeek / NodeIndexRangeSeek plans.
// ============================================================================

CREATE RANGE INDEX idx_article_id IF NOT EXISTS FOR (n:Article) ON (n.id);
CREATE RANGE INDEX idx_article_name IF NOT EXISTS FOR (n:Article) ON (n.name);
CREATE RANGE INDEX idx_article_no IF NOT EXISTS FOR (n:Article) ON (n.articleNo);

CREATE RANGE INDEX idx_activity_id IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.id);
CREATE RANGE INDEX idx_activity_name IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.name);
CREATE RANGE INDEX idx_activity_sector IF NOT EXISTS FOR (n:ProcessingActivity) ON (n.sector);

CREATE RANGE INDEX idx_statute_lawno IF NOT EXISTS FOR (n:Statute) ON (n.lawNo);
CREATE RANGE INDEX idx_statute_id IF NOT EXISTS FOR (n:Statute) ON (n.id);
CREATE RANGE INDEX idx_constitution_id IF NOT EXISTS FOR (n:Constitution) ON (n.id);
CREATE RANGE INDEX idx_regulation_id IF NOT EXISTS FOR (n:Regulation) ON (n.id);
CREATE RANGE INDEX idx_communique_id IF NOT EXISTS FOR (n:Communique) ON (n.id);
CREATE RANGE INDEX idx_boarddecision_id IF NOT EXISTS FOR (n:BoardDecision) ON (n.id);
CREATE RANGE INDEX idx_intl_id IF NOT EXISTS FOR (n:InternationalInstrument) ON (n.id);

CREATE RANGE INDEX idx_prev_ob_id IF NOT EXISTS FOR (n:PreventiveObligation) ON (n.id);
CREATE RANGE INDEX idx_rem_ob_id IF NOT EXISTS FOR (n:RemedialObligation) ON (n.id);
CREATE RANGE INDEX idx_admin_fine_id IF NOT EXISTS FOR (n:AdministrativeFine) ON (n.id);
CREATE RANGE INDEX idx_crim_pen_id IF NOT EXISTS FOR (n:CriminalPenalty) ON (n.id);

CREATE RANGE INDEX idx_pdata_name IF NOT EXISTS FOR (n:PersonalData) ON (n.name);
CREATE RANGE INDEX idx_sdata_name IF NOT EXISTS FOR (n:SpecialCategoryData) ON (n.name);

CREATE RANGE INDEX idx_ontology_class_label IF NOT EXISTS FOR (n:Class) ON (n.label);
CREATE RANGE INDEX idx_ontology_prop_label IF NOT EXISTS FOR (n:Property) ON (n.label);
CREATE RANGE INDEX idx_external_wikidata_id IF NOT EXISTS FOR (n:ExternalEntity) ON (n.wikidata_id);


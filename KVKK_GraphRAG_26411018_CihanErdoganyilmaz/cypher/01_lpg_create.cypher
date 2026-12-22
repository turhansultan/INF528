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

"""Turkish display text and lexical hints for deterministic schema pruning."""
import re

EXAMPLES = [
("Luna Lovegood hangi binada ve Hogwarts’a hangi yıl başladı?", "Luna Lovegood, Ravenclaw binasında ve Hogwarts’a 1992’de başladı."),
("Severus Snape hangi dersleri verdi?", "Severus Snape İksir ve Karanlık Sanatlara Karşı Savunma derslerini verdi."),
("Harry Potter’ı hangi oyuncu canlandırdı?", "Wikidata’ya göre Harry Potter’ı Daniel Radcliffe canlandırdı."),
("Draco Malfoy ile Nymphadora Tonks akraba mı?", "Evet, kuzenler. Anneleri Narcissa Malfoy ile Andromeda Tonks kardeş olduğu için R2 kuralı uygulanır."),
("Bill Weasley’nin kardeşleri kimler?", "Ortak ebeveynlerden R1 kuralıyla çıkarılan kardeşler Charlie, Percy, Fred, George, Ron ve Ginny Weasley."),
("Cedric Diggory’nin binasının başkanı kim?", "Cedric Diggory’nin binası Hufflepuff, başkanı Pomona Sprout."),
("Yalnızca ebeveyn-çocuk bağlarıyla Teddy Lupin ile Draco Malfoy nasıl bağlantılı?", "Teddy Lupin → Nymphadora Tonks → Andromeda Tonks → Cygnus Black ← Narcissa Malfoy ← Draco Malfoy (5 CHILD_OF bağı)."),
("Gregory Goyle ile Remus Lupin arasındaki en kısa yol yalnızca FRIEND_OF, CHILD_OF, SIBLING_OF ve MARRIED_TO kullanıldığında nedir?", "Gregory Goyle – FRIEND_OF – Draco Malfoy – CHILD_OF – Narcissa Malfoy – SIBLING_OF (R1 çıkarımı) – Andromeda Tonks – CHILD_OF – Nymphadora Tonks – MARRIED_TO – Remus Lupin (5 bağ)."),
("Ginny Weasley ile Lily Potter arasındaki en kısa arkadaşlık, evlilik ve vaftiz babalığı zinciri nedir?", "Ginny Weasley – MARRIED_TO – Harry Potter – GODFATHER_OF – Sirius Black – FRIEND_OF – James Potter – MARRIED_TO – Lily Potter (4 bağ)."),
("Zenginleştirilmiş grafta Karanlık Sanatlara Karşı Savunma dersini kimler verdi?", "Gilderoy Lockhart, Quirinus Quirrell, Remus Lupin, Severus Snape ve Dolores Umbridge."),
("Grafta Dumbledore’un Ordusu üyelerinden hangileri Ravenclaw binasında?", "Cho Chang, Luna Lovegood, Padma Patil ve Terry Boot."),
("Grafta Zümrüdüanka Yoldaşlığı üyelerinden kimler aynı zamanda Ölüm Yiyen?", "Severus Snape ve Peter Pettigrew."),
("Grafta Dumbledore’un Ordusu’na hangi binadan daha çok üye katıldı, Gryffindor mu Hufflepuff mı?", "Gryffindor’dan 11, Hufflepuff’tan 5 üye var. Nymphadora Tonks’un üyeliği Wikidata’dan geliyor."),
("Hogwarts’a önce kim başladı, Cho Chang mi Cedric Diggory mi?", "Cedric Diggory (1989), Cho Chang’den (1990) önce başladı."),
("Grafta Slytherin ve Gryffindor binalarında kaçar Ölüm Yiyen var?", "Slytherin’de 7, Gryffindor’da 1 (Peter Pettigrew). Lord Voldemort ve Narcissa Malfoy’un örgüt üyelikleri Wikidata’dan geliyor.")
]

HINTS = {
'bina|hane|evinde|evine':'house', 'üye|ordu|yoldaş|yiyen|katıl':'member',
'oyuncu|oyna|canlandır|aktör|aktris|rolü':'actor', 'öğret|ders|hoca':'teach',
'kardeş|abla|ağabey':'sibling', 'kuzen':'cousin', 'akraba':'related parent married',
'anne|baba|ebeveyn|çocu|oğlu|kızı|aile':'parent', 'torun|büyükanne|büyükbaba|ata':'ancestor',
'arkadaş|dost':'friend', 'evli|evlen|eş':'marriage', 'vaftiz':'godfather',
'başka[n]|yönetic':'head of house','müdür':'headmaster','kurucu|kurdu':'founder',
'öğrenci':'student','hayalet':'ghost','rakip':'rival','düşman':'enemy',
'başla|yıl|sene':'year','önce|erken':'earlier','doğum|doğdu':'birth',
'cinsiyet':'gender','mevki|pozisyon':'position','açıklama':'description',
'yol(?!daş)|bağlantı|zincir|bağlar':'path','yalnız|sadece|zincir':'only'
}

def hints(question):
    q=question.lower().replace('i̇','i').replace('vaftiz baba','vaftiz')
    return q+' '+' '.join(v for k,v in HINTS.items() if re.search(r'\b(?:'+k+')',q))

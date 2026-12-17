# Şablonlar

- `notlar/`: Depodaki not türlerinin boş hâlleri (dosya, kronoloji, yapılacaklar, masraf defteri, müvekkil, emsal, mevzuat, konu, görüşme, duruşma, araştırma, belge özeti, kapanış, müvekkil bilgilendirmesi).
- `dilekceler/`: Dilekçe iskeletleri. Bölüm başlıklarını, doldurulacak alanları ve kullanımdan önce doğrulanacak mevzuat notlarını içerir.
- `sozlesmeler/`: Sözleşme iskeletleri. `/sozlesme-sihirbazi` bu şablonları soru formuna çevirir; kendi şablonunuzu eklerken [sihirbaz rehberindeki](../docs/sozlesme-sihirbazi.md) başlık düzenine uyun.

Doldurulacak alanlar `[köşeli parantez]` içindedir; nota çevrilirken bilinmeyen alan boş bırakılır, yer tutucu notta kalmaz. Şablonların başındaki `tur: sablon` ön bilgisi şablonun kendisine aittir; üretilen belgeye taşınmaz. Şablonlardaki madde atıflarını kullanmadan önce güncel mevzuattan doğrulayın. Büronuzun kendi metinlerini bu klasöre ekleyin; ajan taslak hazırlarken önce buraya bakar.

## Ceza dilekçeleri

`/yeni-dosya` ile açılan ceza işlerinde `is_turu: ceza` kullanılır. `/dilekce-taslak` için evreyi, müvekkilin sıfatını ve hangi karara karşı ne istediğinizi belirtin.

| Amaç | Şablon | Mevzuat notları veya resmî metin |
|---|---|---|
| Savcılığa şikâyette bulunmak | [Şikâyet](dilekceler/sikayet-dilekcesi.md) | [CMK m. 158](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+158), [TCK m. 73](https://mevzuat.adalet.gov.tr/mevzuat/103228?query=Madde+73) |
| Kovuşturmaya yer olmadığına dair karara itiraz etmek | [KYOK itirazı](dilekceler/kyok-itiraz.md) | [CMK metni, m. 171–173](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+173) |
| Kamu davasının açılmasının ertelenmesine itiraz etmek | [KDAE itirazı](dilekceler/kdae-itiraz.md) | [CMK metni, m. 171 ve 173](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+171), [TCK m. 191/2](https://mevzuat.adalet.gov.tr/mevzuat/103228?query=Madde+191) |
| İsnada veya esas hakkındaki mütalaaya yanıt vermek | [Sanık savunması](dilekceler/ceza-savunma-dilekcesi.md) | [CMK m. 216–217](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+216), [CMK m. 225–226](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+225) |
| Belirli bir tutuklama veya tutukluluğun devamı kararına itiraz etmek | [Tutuklamaya itiraz](dilekceler/tutuklamaya-itiraz.md) | 100, 101, 104, 267, 268, [CMK m. 270/2](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+270) |
| Güncel koşullara dayanarak salıverilme istemek | [Tahliye talebi](dilekceler/tahliye-talebi.md) | 100, [CMK m. 102](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+102), 104, 108 |
| Belirli bir adli kontrol kararına itiraz etmek | [Adli kontrole itiraz](dilekceler/adli-kontrole-itiraz.md) | 109, 111, 267, 268 |
| Kaldırma, değişiklik veya geçici muafiyet istemek | [Adli kontrol değişikliği](dilekceler/adli-kontrol-degisiklik-talebi.md) | 109, 110, [CMK m. 110/A](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+110%2FA), 111 |
| HAGB kararında veya sonradan açıklanan hükümde kanun yolunu seçmek | [HAGB seçim tablosu](#hagb) | CMK geçici m. 6/2, m. 231/11–12 |
| Özel usulü bulunmayan başka bir hâkim veya mahkeme kararına itiraz etmek | [Genel itiraz](dilekceler/ceza-itiraz-dilekcesi.md) | 267, 268 |
| İlk derece ceza hükmünü istinaf etmek | [Ceza istinafı](dilekceler/ceza-istinaf-dilekcesi.md) | 272, 273 |
| Bölge adliye mahkemesi ceza dairesinin hükmünü temyiz etmek | [Ceza temyizi](dilekceler/ceza-temyiz-dilekcesi.md) | 286, 288, 289, 291, 294, [CMK m. 298–299](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+298) |

Bağlantısız madde numaraları `30-bilgi/dizin.md` içindeki notları bulmaya yardımcı olur. Kanun yoluna başvuru hakkı için 260 ve 261 numaralı notlara da bakın. Somut karar için başvuru yolunu, mercii, süreyi ve varsa özel usulü [güncel CMK metninden](https://mevzuat.adalet.gov.tr/mevzuat/102946) ve ilgili özel mevzuattan doğrulayın. Savcılık kararlarında genel itiraz şablonunu kullanmayın.

### HAGB

Hükmün açıklanmasının geri bırakılmasında (HAGB) kararın türüne göre aşağıdaki tabloyu kullanın.

İlk HAGB kararının tarihini ve kararı veren mahkemenin hangi sıfatla hareket ettiğini belirleyin. Sonraki hükmün tarihini ayrı kaydedin.

| İlk HAGB kararı ve başvuru konusu | İncelenecek yol |
|---|---|
| 01.06.2024 öncesi | İlk karara eski usulle itiraz edilir. Sonradan açıklanan veya yeniden kurulan hüküm için de önceki kanun yolu hükümlerini inceleyin ([CMK geçici m. 6/2](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y2/KanunMetni/48c107c3-a4dc-468e-bcf2-f7c8c24af1b0.htm)). |
| 01.06.2024 ve sonrası, ilk derece mahkemesinin HAGB kararı | CMK m. 272/3 saklı kalmak üzere istinafı değerlendirin. İlk derece sıfatıyla bölge adliye mahkemesi veya Yargıtay karar vermişse aynı saklı hükümle temyizi kontrol edin. |
| 01.06.2024 ve sonrası verilen HAGB kararının ardından m. 231/11 uyarınca açıklanan veya yeni kurulan hüküm | İtiraz incelemesi bu fıkranın koşullarıyla sınırlıdır. İhlal iddiasını, dayanak belgeyi ve itiraz edilen koşulu belirtin. |

[CMK m. 231/11–12](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+231) ve [7589 sayılı Kanun m. 15 ve 26](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y4/KanunMetni/b074aa2a-c1eb-4bd5-b5d9-4b61a9ac3924.htm) uyarınca karar tarihinde geçerli metni kontrol edin. İstinaf incelemesi sonucunda verilen kararda ayrıca CMK m. 286 uygulanır.

### Taslağa başlamadan önce

- **Başvuru hakkı ve süre.** Müvekkilin sıfatını ve açık iradesini kontrol edin. Tutuklu bizzat başvurmuşsa kayıt tarihi ve tutanağı inceleyin ([CMK m. 260–261](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+260), [CMK m. 263](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+263)). Karar tarihi ile süreyi başlatan olayı ayırın. KYOK için tebliği, genel itirazda özel hüküm yoksa öğrenmeyi, müdafi veya vekilin olağan istinaf ve temyiz başvurusunda gerekçeli hükmün tebliğini belgeleyin. 01.06.2024 öncesi kararlar için [CMK geçici m. 6](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y2/KanunMetni/48c107c3-a4dc-468e-bcf2-f7c8c24af1b0.htm) kapsamını kontrol edin.
- **Şikâyet.** [TCK m. 73](https://mevzuat.adalet.gov.tr/mevzuat/103228?query=Madde+73) kapsamındaki altı aylık süre için hak sahibinin hem fiili hem faili bildiği tarihi ve dava zaman aşımını kontrol edin. Şikâyete bağlı hakarette fiil tarihinden başlayan iki yıllık üst sınır, düzenleme yürürlüğe girdiğinde soruşturma veya kovuşturma evresine geçilmiş dosyalara uygulanmaz ([7531 sayılı Kanun m. 14 ve 18](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y2/KanunMetni/d63f99d8-ec68-4423-ba16-66b82c96ed01.htm)).
- **Savunma.** [CMK m. 226/4](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+226) kapsamındaki bildirimi sanık ve varsa müdafi yönünden ayrı inceleyin. Son adrese bildirim yapılamaması veya bildirime rağmen duruşmaya gelinmemesiyle ilgili üçüncü cümle için [AYM iptal kararının](https://www.resmigazete.gov.tr/eskiler/2026/07/20260716.pdf#page=180) yürürlük tarihi 16.04.2027’dir. İşlem tarihindeki metni yeniden doğrulayın.
- **Savcılık kararları.** KYOK ve genel KDAE itirazında kararı veren savcının görev yaptığı yargı çevresini belirleyin. İlgili ağır ceza mahkemesinin bulunduğu yerdeki sulh ceza hâkimliğine başvuruyu ve ret hâlindeki gider riskini kontrol edin ([CMK m. 173/1 ve 3](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+173)). KYOK itirazı reddedilmişse aynı fiil için yeterli şüphe oluşturan yeni delil ve sulh ceza hâkimliği kararı koşullarını ayrıca inceleyin ([CMK m. 172/2](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+172), m. 173/6).
- **Ertelemenin kapsamı.** Genel ertelemede CMK m. 171/6 uyarınca örgüt suçlarını, kamu görevlisinin göreviyle bağlantılı suçları, asker kişilerin askerî suçlarını ve cinsel dokunulmazlığa karşı suçları ilgili bentle karşılaştırın. TCK m. 191/2 kapsamındaki özel ertelemede CMK m. 171 koşullarını aramayın.
- **Soruşturma yapılmasına yer olmadığı kararı (SYOK).** Soyut veya genel bir şikâyet SYOK ile sonuçlanabilir. Olayları ve delilleri somutlaştırın. SYOK itirazında şikâyet edilene şüpheli sıfatı vermeyin. Kabul hâlinde soruşturma başlatılmasını isteyin ([CMK m. 158/6](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+158)).
- **Tutuklama ve adli kontrol.** Sulh ceza hâkimliğinin bu kararlarını kural olarak yargı çevresindeki asliye ceza hâkimi inceler. Sulh ceza işlerine asliye ceza hâkimi bakıyorsa inceleme ağır ceza mahkemesi başkanına aittir ([CMK m. 268/3-b](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+268)). İtirazın icraya etkisini [CMK m. 269](https://mevzuat.adalet.gov.tr/mevzuat/102946?query=Madde+269) uyarınca ayrıca değerlendirin.

**Örnek istek**

“Sanık müdafiiyiz. Son adli kontrol kararına itiraz taslağı hazırla. Her yükümlülüğü ayrı değerlendir. Öğrenme tarihi belgede yoksa açık soru bırak.”

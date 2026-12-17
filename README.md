# Avukatın İkinci Beyni

Duruşma öncesinde hangi iddianın hangi belgeye dayandığını, hangi delilin eksik olduğunu ve sıradaki işi tek bir dosya klasöründen takip edin. Bu şablon, dava notlarını, dilekçe taslaklarını ve süreleri bilgisayarınızda düzenlemenize yardımcı olur.

**[Kurgusal dosyayı tarayıcıda inceleyin](https://hasanimer.com/ikinci-beyin/#ornek)** · [Şablonu ZIP olarak indirin](https://github.com/hasanimer/avukat-ikinci-beyin/archive/refs/heads/main.zip) · [Sürüm notları](SURUM-NOTLARI.md)

Notlar Markdown biçiminde düz metin dosyalarıdır. Bir metin düzenleyiciyle veya Obsidian ile açabilirsiniz. Claude Code, Codex veya Cursor gibi bir yapay zekâ aracıyla çalışıyorsanız [proje kuralları](AGENTS.md) ve [hazır iş akışları](.claude/skills/) aynı klasörde bulunur.

## Ne işe yarar?

| İhtiyacınız | Nereden başlayabilirsiniz? |
|---|---|
| Eski yorumların ilk okumayı yönlendirmesini önlemek | [Bağımsız incelemeyle](docs/bagimsiz-inceleme.md) önce seçilen belgeleri okuyun. İlk yanıtı saklayıp eski itirazları sonradan karşılaştırın. |
| İnceleme yöntemlerinin etkisini ölçmek | [Kurgusal değerlendirme](docs/inceleme-degerlendirme.md) aynı belgeleri üç yöntemle karşılaştırır; insan puanlarını yerelde raporlar. Model çağrısı yapmaz. |
| Duruşmadan önce eksikleri görmek | [Dosya analizi](#dosyanın-güçlü-ve-zayıf-yönleri) her iddiayı dayanağı, olası itirazlar ve eksik delillerle birlikte gösterir. |
| Dilekçeyi sunmadan önce incelemek | [Dilekçe kontrolü](#dilekçeyi-sunmadan-önce) taslağı değiştirmeden süre, merci, ek ve atıf sorunlarını önem sırasına koyar. |
| Haftayı planlamak | [Süre ve takvim araçları](#süre-hesabı-ve-takvime-aktarma) aday son günleri hesaplar, süreleri ve duruşmaları takvim dosyasına aktarır. |
| Yeni bir taslağa başlamak | [Şablonlar](40-sablonlar/README.md) arasında 24 dilekçe, 6 sözleşme ve 13 not iskeleti bulunur. [Ceza dilekçeleri](40-sablonlar/README.md#ceza-dilekçeleri) için ayrı bir seçim rehberi vardır. |
| Araştırmayı yeniden kullanmak | [Bilgi dizini](30-bilgi/dizin.md) emsal, mevzuat ve konu notlarını bir araya getirir. [Kanun tablosu](30-bilgi/mevzuat/kanun-baglantilari.md) 11.12.2026 tarihinde derlenen 917 kayda bağlantı verir. |
| Kayıtları gözden geçirmek | [Yerel denetim ve arama](#denetim-arama-ve-testler) eksik alanları ve kopuk bağlantıları bulmaya, notlarda ve UDF belgelerinde arama yapmaya yardımcı olur. |

## Kurulum

1. [ZIP dosyasını indirin](https://github.com/hasanimer/avukat-ikinci-beyin/archive/refs/heads/main.zip) ve bilgisayarınızda yeni bir klasöre çıkarın. Deneme için GitHub hesabı gerekmez.
2. İçinde `AGENTS.md` bulunan klasörü açın. Obsidian kullanıyorsanız bu klasörü kasa olarak seçin. Yapay zekâ kullanıyorsanız önce [çalışma kurallarını](AGENTS.md) okumasını isteyin.
3. **Önce kurgusal örneği deneyin.** [Örnek dosya](10-dosyalar/_ornek-2026-001-kira-tahliye/dosya.md) ile [kronolojiyi](10-dosyalar/_ornek-2026-001-kira-tahliye/kronoloji.md) yan yana açın. Aşağıdaki deneme için gerçek belge veya hukuk kaynağı gerekmez.
4. Kendi büronuza uyarlamak için ajanınıza “Kurulum yap” yazın. Kurulum sırasında büro profili, gizlilik ve yedekleme tercihleri sorulur. Örnekler yalnızca onayınızla kaldırılır. Kararları ve mevzuatı doğrulamak için [kaynak bağlama rehberini](docs/kaynak-baglama.md) izleyin.

> **Gerçek dosya eklemeden önce** [gizlilik düzeylerini](docs/gizlilik-duzeyleri.md) ve [yedeklemeyi](docs/yedekleme.md) ayarlayın. Çalışma klasörünüzü herkese açık bir depoya yüklemeyin. Büro profili ve takip tabloları Git tarafından izlenir. Müvekkil klasörleri ise varsayılan olarak Git ile yedeklenmez.

### Kurgusal dosyayla ilk deneme

Ajanınıza şu isteği yazabilirsiniz.

> Kurgusal kira tahliye örneğinde delil tablosunu kronolojiyle karşılaştır. Hangi belgelerin konumunu kontrol etmeliyim? Yalnızca yerel kayıtları kullan ve dosyalara dokunma.

Aynı örnekte kayıtların eşleşmesini yapay zekâ kullanmadan da kontrol edebilirsiniz. Python 3.9 veya üzeriyle, ana klasörde çalıştırın.

```bash
python3 araclar/dosya_analiz.py 10-dosyalar/_ornek-2026-001-kira-tahliye
```

Örnekte **2 delil kaydı ve 5 olay** bulunur. Delil tablosunda yalnızca klasör adı verildiği için araç ortak bir belge yolu bulamaz. Bu yüzden `EKSİK` uyarıları ve çıkış kodu `1` beklenir. Belgenin gerçekten alınıp alınmadığını ayrıca kontrol etmek gerekir.

## Günlük kullanım

Kurgusal bir dosya için aşağıdaki istekleri deneyebilirsiniz.

- “Gelen klasöründeki tebligatı 2026-014 dosyasına işle. Süre başlayabilecekse beni uyar.”
- “2026-014 için cevap dilekçesi taslağı hazırla. Kaynağını doğrulayamadığın atıfları ayrı göster.”
- “Bu haftanın duruşmalarını ve açık sürelerini listele. Teyit bekleyen tarihleri ayır.”

### Claude Code komutları

| Komut | Ne yapar |
|---|---|
| `/kurulum` | Büro profilini oluşturur, kaynakları ve yedeklemeyi kontrol eder, onayınızla örnekleri kaldırır |
| `/yeni-dosya` | Çıkar çatışması taramasından sonra dosya klasörünü kurar, müvekkil notunu bağlar |
| `/cikar-catismasi` | Yeni iş öncesinde ad taraması yapar ve tarayamadığı kayıtları sayar |
| `/gelen-isle` | Gelen belgeyi işler ve olası süreleri bildirir. Bulut modeli `yerel` dosyanın belgesini açmadan taşır |
| `/konu-arastir` | Meseleyi araştırır, konu sayfası yazar |
| `/emsal-bul` | Yerel emsal notlarını ve bağlı kaynakları tarar, kararların dosyayı destekleyen ve zayıflatan yönlerini karşılaştırır |
| `/emsal-kaydet` | Kararın künyesini tam metinle karşılaştırır, doğrulanamayan notları işaretler |
| `/dilekce-taslak` | İşe ve istenen sonuca uygun şablonu seçer, doğrulanmış kaynaklara dayanan taslak hazırlar |
| `/sozlesme-sihirbazi` | Sözleşmeyi soru sorarak hazırlar, boş kalan bölümleri açık soru olarak gösteren bir taslak üretir |
| `/dilekce-kontrol` | Mevcut dilekçeyi dosya, süre, kaynak ve yazım yönünden inceler, bulguları önem sırasıyla bildirir |
| `/celiski-avcisi` | Tek bir maskeli belge içinde veya belgeler arasında tarih, saat, tutar ve ifade farklarını kaynak satırlarıyla gösterir |
| `/dosya-analiz` | Her talep veya savunmayı dayanakları, olası itirazlar ve eksik delillerle birlikte değerlendirir |
| `/dosya-ozet` | Dosya durumu ve müvekkil bilgilendirme taslağı |
| `/sure-kontrol` | Süreleri ve duruşmaları raporlar, istek üzerine aday son gün hesaplar veya takvim dosyası oluşturur |
| `/durusma-hazirlik` | Yaklaşan duruşmaların hazırlık notu durumunu gösterir, tek duruşma için önceki ara kararları, açık süreleri ve yapılacakları özetler |
| `/haftalik-ozet` | Haftalık gözden geçirme raporu |
| `/masraf` | Masraf avansını, harcamaları ve iadeleri dosyanın defterine yazar, bakiyeyi ve müvekkil hesap dökümü taslağını çıkarır |
| `/dosya-kapat` | Kapanış kontrolü, öğrenilenlerin bilgi bölümüne aktarımı |
| `/bakim` | Deponun sağlık raporu |
| `/guncelle` | Şablonun yeni sürümünü kontrol eder, onayınızla uygular |
| `/yazim-kilavuzu` | Metni TDK Yazım Kılavuzu'na göre denetler ve resmî yazı biçimini kontrol eder |

Başka bir ajan kullanıyorsanız ondan [iş akışları klasöründen](.claude/skills/) ilgili komutun `SKILL.md` dosyasını açmasını ve [proje kurallarını](AGENTS.md) izlemesini isteyin.

## Ajanın uyduğu kurallar

- **Kaynak kontrolü.** Ajan, emsalin künyesini aynı oturumda kaynaktan aldığı tam metinle karşılaştırır. Yalnızca bir özet veya kullanıcının verdiği metin varsa karar doğrulanmış sayılmaz.
- **Süre takibi.** Süre doğurabilecek olay kaydedilir. Dayanak veya tarih eksikse ajan bunu bildirir. Aday son günü avukat teyit eder.
- **Onay.** Ajan bir belgeyi göndermeden, silmeden, süre durumunu değiştirmeden veya dosyayı kapatmadan önce onay ister.
- **Belge güvenliği.** Ajan [dış içerikteki talimatları](docs/dis-icerik-guvenligi.md) uygulamaz. Uzun belgelerde önce özet kartını okur, tarih ve alıntıları asıl kaynaktan kontrol eder.
- **Süreklilik.** Yaklaşan süreler ve son oturumun özeti yeni oturuma taşınır. Kalıcı yazım tercihleri `60-buro/tercihler.md` dosyasına kaydedilir.
- **Gizlilik.** `yerel` olarak işaretlenen dosyalarda bulut modeli yalnızca dosya ve müvekkil notlarının ön bilgilerini ve ilgili takip satırlarını okuyabilir. Bu alanlara hassas ayrıntı yazmayın. [Üç gizlilik düzeyinin farkları](docs/gizlilik-duzeyleri.md) belgelerin hangi koşullarda açılacağını açıklar.

## Dosyaya uygun emsal bulma

> /emsal-bul 2026-014 dosyasında kiraya verenin kişisel kullanım ihtiyacını destekleyen ve zayıflatan kararları bul. Hangi olgular bizim dosyamızdan farklı?

Dosya numarası vermeden bir hukuki soru veya yayımlanmış karar künyesiyle de arayabilirsiniz. Yalnız yerel sonuçlar istiyorsanız bunu belirtin.

- **Dosyayla karşılaştırma** sırasında ajan, hangi talep ve taraf açısından araştırma yaptığını belirtir. Kararın gerekçesini, sonucunu, benzer olguları ve önemli farkları ayrı gösterir.
- **Kaynak denetimi** için bağlıysa Legaluga'da iki yönde arama yapar. Aynı oturumda tam metne erişemediği veya künyesi çelişen kararları doğrulanmış dayanaklardan ayırır. Kaynaklar erişilemiyorsa aramanın sınırını belirtir.
- **Gizlilik** için dış sorgularda genel hukuk terimleri ve yayımlanmış kaynak bilgileri kullanılır. Dosya metni ve müvekkil bilgileri aktarılmaz. Sonuçlar sohbette kalır. Kalıcı not istiyorsanız kaydetme talebini açıkça belirtin.

### Yerel emsal araması

```bash
python3 araclar/emsal_bul.py "ihtiyaç nedeniyle tahliye" --taraf "kiraya veren" --karsi-taraf "kiracı"
```

Bu betik ağ bağlantısı kullanmadan yalnız `30-bilgi/emsal/` altındaki notlarda arama yapar. Şablondaki kurgusal örnekleri atlar. Dizin sadece örnek içeriyorsa sıfır aday dönmesi normaldir.

- Konu ve not gövdesinde ayırt edici sözcüklerin tümünü arar. “Nedeniyle” gibi genel sözcükleri atlar. Uzun sözcüklerin ekli biçimleri de eşleşebilir. Yayımlanmış karar numaralarını `--esas` ve `--karar` seçenekleriyle yıl/sıra biçiminde tam eşleştirebilirsiniz.
- Yönü yalnızca nottaki açık rol etiketinden alır. Aynı mahkeme, daire, esas ve karar numarasına sahip notları gruplar. Tarih, yön veya doğrulama durumunda fark varsa grubu ayrıca işaretler.
- Her grupta önce konu eşleşmesi güçlü olanları, eşitlikte yeni tarihli olanları gösterir. Her yön için varsayılan sınır beştir. `--sinir` ile değiştirebilirsiniz. Önceki kontrol kaydı güncel tam metin doğrulaması sağlamaz.
- Çıkış kodu `0` taramanın tamamlandığını, `1` bazı yolların veya notların atlandığını, `2` geçersiz sorguyu veya erişilemeyen emsal klasörünü gösterir.

## Dosyanın güçlü ve zayıf yönleri

**Bağımsız görüş istiyorsanız** ilk incelemeyi kasa dışında, önceki notlara erişimi olmayan bir oturumda yapın. [İki aşamalı örnek](docs/bagimsiz-inceleme.md) ek rapordaki bir hesabı önce dayanaklarıyla, sonra eski itirazla sınar. `araclar/bagimsiz_inceleme.py` seçtiğiniz maskeli metinlerden bu iki adım için ayrı girdi hazırlar. Normal dosya analizi aşağıdaki gibi çalışmaya devam eder.

Aynı olayı anlatan belgeleri karşılaştırmak için **[Çelişki Avcısı](docs/celiski-avcisi.md)** ile başlayabilirsiniz. Kurgusal örnekte dilekçe, tanık beyanı ve makbuz arasında üç fark bulunur. Çıkış kodu `1` bu örnekte beklenir.

```bash
python3 araclar/celiski_avcisi.py --ornek
```

> /dosya-analiz 2026-014 dosyasında hangi iddiamız hangi belgeye dayanıyor? Karşı taraf neye itiraz edebilir? Önce hangi belgeyi istemeliyim?

Ajan her talep veya savunma için vakıayı, dayanağı, karşı delili veya olası itirazı ve eksik doğrulamayı yan yana gösterir. Sonra acil işleri ve hangi belgenin değerlendirmeyi değiştirebileceğini sıralar. Varsayılan olarak sonucu sohbette verir. Örneğin bir sözleşme “alındı” olarak işaretlenmiş ama belirtilen yerde bulunamamışsa kayıttaki farkı bildirir. Belgenin hiç alınmadığını varsaymaz.

[İlk denemedeki](#kurgusal-dosyayla-ilk-deneme) yerel taramayı kendi dosyanızda çalıştırmak için örnek klasörün yolunu değiştirin.

- Betik, delil tablosu ve kronolojide aynı dosyaya işaret eden satırları eşleştirir. Yalın `belgeler/` ve `notlar/` yollarında dosyanın varlığını kontrol eder. Kaynak belgenin içeriğini açmaz.
- Süreleri, planlanan duruşmaları ve yapılacak işleri ayrı değerlendirir. Örnek klasörlerde gerçek takip tablolarını okumaz. Aday tarihleri kesinleştirmez.
- Yerel veya gizliliği belirsiz dosyaların gövdesini okumaz. Çıktıda ad, belge yolu ve olay metni yer almaz. Ağa çıkmaz ve kayıtları değiştirmez.
- Çıkış kodu `0` otomatik uyarı bulunmadığını, `1` incelenecek kayıt olduğunu, `2` taramanın başlatılamadığını gösterir. Delillerin içeriğini karşılaştırmak için tam `/dosya-analiz` akışını kullanın.

## Dilekçeyi sunmadan önce

Örnek istek

> /dilekce-kontrol 2026-014 dosyasındaki savunma taslağını son tutanakla karşılaştır. Süreyi, mercii, emsalleri ve yazımı kontrol et.

Ajan, taslağı değiştirmeden **konum, risk, dayanak ve önerilen işlem** bilgilerini verir. Öncelikle acil süre sorunlarını bildirir. Vakıaları kronoloji ve erişebildiği belgelerle karşılaştırır. İnceleyemediği kaynakları ve avukatın karar vereceği konuları ayrıca gösterir.

- **Hukuki kaynaklar** için bağlıysa Legaluga, aksi hâlde erişilebilen resmî kaynaklar kullanılır. Dış sorgularda yalnızca yayımlanmış emsal künyeleri, mevzuat numaraları ve genel hukuk terimleri kullanılır. Dilekçe metni bu arama sorgularına eklenmez. Kararın tam metni alınamadığında atıf doğrulanmış sayılmaz.
- **Yazım** için ajan `/yazim-kilavuzu` akışını kullanır. TDK dizini kurulu değilse özet kurallarla çalıştığını belirtir. Alıntıların özgün yazımı korunur.
- **Gizlilik** için önce dosyanın ön bilgisi kontrol edilir. Bulut modeli `yerel` düzeyindeki dosyanın taslaklarını açmaz. Hassas dosyada belgeyi açmadan önce gerekçesini bildirir. Maskeli kopya varsa onu kullanır.

### Yerel ön kontrol

Kendi dosya ve taslak adlarınızı kullanarak yalnızca otomatik kontrolleri de çalıştırabilirsiniz.

```bash
python3 araclar/dilekce_kontrol.py "10-dosyalar/<dosya>/taslaklar/<ad>.md"
```

Betik tek bir Markdown taslağını okur. Boş alanları, açık soruları, geçersiz tarihleri, esas numarası farkını, ceza dosyasında hukuk merciine hitabı ve açık süre kayıtlarını tarar. Aynı dosyada birden çok işlem varsa tarih seçmez. Aynı satırdaki E. ve K. numaralarını anonim emsal notlarıyla eşleştirir. TDK dizini varsa sık karışan beş sözcük ve ifadenin yalın biçimlerini kontrol eder.

Betik ağa çıkmaz, dosyaları değiştirmez ve rapora taslak metnini yazmaz. Yerel veya gizliliği belirsiz dosyaları ve simgesel bağları açmaz. Çıkış kodu `0` otomatik bulgu olmadığını, `1` inceleme gerektiğini, `2` ise kontrolün başlatılamadığını gösterir. Belgenin içeriğini ve kaynakların doğruluğunu incelemek için tam iş akışını kullanın. Son karar avukata aittir.

## Sözleşme sihirbazı

> /sozlesme-sihirbazi 2026-014 dosyası için konut kira sözleşmesi hazırlayalım.

Ajan uygun şablonu seçer ve soru formunu dosyanın `taslaklar/` klasörüne kaydeder. Soruları birkaç bölüm hâlinde sorar. Dosyada bulduğu bilgiyi kaynağıyla önerir, siz onaylamadan forma yazmaz. Sonunda boş kalan bölümleri ve doğrulanacak hükümleri en üstte gösteren bir taslak kaydeder.

```bash
python3 araclar/sozlesme_sihirbazi.py --liste
python3 araclar/sozlesme_sihirbazi.py --form kira-sozlesmesi
```

- `--form` şablonun soru formunu, `--taslak` ise doldurulmuş formdan üretilen taslağı ekrana yazar. Büronun `40-sablonlar/sozlesmeler/` altına eklediği şablonlar da kullanılabilir.
- Araç tarih ve tutar biçimini, bitiş tarihinin başlangıçtan sonra olup olmadığını ve cevapta yer tutucu kalıp kalmadığını kontrol eder. Yasal sınırları hesaplamaz ve hüküm metni uydurmaz.
- Ağa çıkmaz, dosyalara yazmaz ve `yerel` dosyaların formunu açmaz. Çıkış kodu `0` taslağın eksiksiz olduğunu, `1` açık soru veya uyarı bulunduğunu, `2` formun okunamadığını gösterir.

Form biçimi ve kendi şablonunuzu uyarlama yolu [sözleşme sihirbazı rehberinde](docs/sozlesme-sihirbazi.md) anlatılır.

## Süre hesabı ve takvime aktarma

Kurgusal bir örnekte 30.12.2026 tarihine iki gün ekleyin.

```bash
python3 araclar/sure_hesapla.py 30.12.2026 2 gün
```

Araç 01.01.2027 tarihini **aday** olarak işaretler. Tatil uyarısıyla birlikte, ilk iş günü kuralı uygulanıyorsa 04.01.2027 tarihini gösterir. Sürenin hangi kurala tabi olduğunu avukat kontrol eder.

- `python3 araclar/sure_hesapla.py --tablo` son günü boş olan açık kayıtları değiştirmeden inceler. `--kaydet` ve satır numarasıyla yalnızca seçtiğiniz uygun kaydı doldurabilirsiniz.
- `python3 araclar/takvim.py` kayıtlı açık süreleri ve planlı duruşmaları `50-takip/` altında `takvim.ics` dosyasına yazar. Doğrulanmamış tarihler **ADAY** olarak görünür. Takvim uygulamanıza dosyayı siz aktarırsınız.

İki araç da çevrim dışı çalışır. [Kullanım rehberi](docs/sure-ve-takvim.md) ve [kaynaklı tatil tablosu](docs/resmi-tatiller.md) hesap sınırlarını ve uyarıları açıklar.

## Duruşma hazırlığı

Yaklaşan duruşmaların hazırlık notu olup olmadığını ve tek bir duruşma için dosyadaki kayıtlardan çıkan hazırlık özetini görün. Kurgusal örnekle deneyin:

```bash
python3 araclar/durusma_hazirlik.py --liste
python3 araclar/durusma_hazirlik.py --dosya 2026-001 --bugun 2026-03-01
```

Özet önceki duruşmanın ara kararlarını ve not edilen işleri, açık süreleri, açık yapılacakları ve son olayları bir araya getirir. Duruşmadan önce dolan süreyi ve son günü geçmiş işi öncelikli olarak işaretler.

- `--liste` önümüzdeki 14 gün içindeki planlı duruşmaları ve hazırlık notlarının durumunu gösterir. `--gun` aralığı değiştirir.
- `--tarih GG.AA.YYYY` sıradaki duruşma yerine belirli bir duruşmayı seçer.
- Araç ağa çıkmaz, dosyalara yazmaz ve `yerel` dosyaları açmaz. Hazırlık notunu `/durusma-hazirlik` iş akışı şablondan açar ve doldurur. Çıkış kodu `0` bulgu olmadığını, `1` incelenecek kayıt olduğunu, `2` aracın başlatılamadığını gösterir.

Ayrıntılar [duruşma hazırlığı rehberindedir](docs/durusma-hazirlik.md).

## Masraf defteri

Her dosyanın masraf avansı, harcamaları ve iadeleri dosya klasöründeki `masraflar.md` tablosunda tutulur. Kurgusal örnekte bakiyeyi görün.

```bash
python3 araclar/masraf.py 10-dosyalar/_ornek-2026-001-kira-tahliye
```

Araç alınan avansı, harcamayı, iadeyi ve kalan bakiyeyi yazar. Okunamayan satırı hesaba katmaz ve bildirir. Bakiye eksiye düşerse veya kapalı dosyada para kalırsa öncelikli uyarı verir.

- `--dokum` müvekkile gönderilebilecek hesap dökümü taslağını ekrana yazar. Belge yollarını dökümde göstermez. Taslağı `/masraf` iş akışı kaydeder, göndermez.
- `python3 araclar/masraf.py --tum --esik 500` defteri olan bütün dosyaları dosya numarasıyla özetler ve kalan avansı eşiğin altına düşenleri işaretler.
- Araç ağa çıkmaz, defteri değiştirmez ve `yerel` dosyaların defterini açmaz. Harç tarifesi, avukatlık ücreti ve vergi hesaplamaz. Çıkış kodu `0` bulgu olmadığını, `1` incelenecek kayıt olduğunu, `2` defterin okunamadığını gösterir.

Tablo biçimi ve tutar yazımı [masraf defteri rehberinde](docs/masraf-defteri.md) anlatılır.

## Denetim, arama ve testler

```bash
python3 araclar/denetle.py
```

Betik eksik zorunlu alanları, anonim bölümlerdeki kimlik ve telefon numaralarını, takip tablolarına yazılmış müvekkil adlarını, kasanın içine konmuş maskeleme anahtarlarını, kopuk bağlantıları ve dizinde olmayan notları raporlar. Süre ve duruşma tablolarında hücre sayısı tutmayan satırı ve tanımsız durum değerini hata sayar. Doğrulanmış sürenin son günü geçtiyse hata, doğrulanmamış aday son gün geçtiyse uyarı verir. Tabloların biçimi `50-takip/sureler.md` ve `50-takip/durusmalar.md` dosyalarının başında yazılıdır. GitHub'da her gönderimde kendiliğinden çalışır.

```bash
python3 araclar/ara.py "<ifade>"
```

Kasanın izin verilen bölümlerinde Türkçe harfe duyarsız arama yapar ve `.udf` metnini de tarar. Gizlilik düzeyini ve maskeli kopyaları dikkate alır, gelen kutusundaki sınıflanmamış öğeleri ve maskeleme anahtarlarını açmaz. Çıktının sonunda taranmayan yolları sayar. `--klasor YOL` aramayı daraltır, `--yalniz-ad` yalnızca dosya adlarını verir. Ayrıntılar için bkz. [Gizlilik düzeyleri](docs/gizlilik-duzeyleri.md).

```bash
python3 -m unittest discover -s testler
```

Bir betiği veya kuralı değiştirdiyseniz bu komutla testleri çalıştırın. Testler Python standart kütüphanesini kullanır.

## İsteğe bağlı eklentiler

Aşağıdaki beş eklenti ayrı kurulur. Kurulum ve kullanım sınırları için [ek kaynaklar rehberine](docs/ek-kaynaklar.md) bakın.

- [Karar derlemeleri](https://github.com/hasanimer/karar-derlemeleri) araştırmaya başlamak için konuya göre karar alıntıları sunar. Atıf yapmadan önce tam metni doğrulayın.
- [Kira hukuku](https://github.com/hasanimer/kira-hukuku-skill) kira tespiti, tahliye, uyarlama ve alacak dosyaları için araştırma ve taslak araçları içerir.
- [KVKK standart sözleşme](https://github.com/hasanimer/kvkk-standart-sozlesme-saglayici) yurt dışındaki sağlayıcılardan bilgi istemeye ve yanıtları değerlendirmeye yardımcı olur.
- [UDF önizleme](https://github.com/hasanimer/claude-udf-onizleme) UDF belgelerini Claude Code içinde açar.
- [Avukat vergi](https://github.com/hasanimer/avukat-vergi-skill) makbuz, stopaj, KDV ve vekâlet ücreti hesaplarına yardımcı olur.

## UDF ve UYAP

[UDF rehberi](docs/udf.md) belgelerin metnini `araclar/udf_metin.py` ile nasıl okuyacağınızı açıklar. Bu araç biçim ve imza bilgisi sunmaz. Belgeyi kontrol etmek için [UYAP Doküman Editörü](https://udf.adalet.gov.tr/) kullanılabilir. İmzalama ve UYAP'a yükleme işlemlerini avukat yapar.

## Yazım kılavuzu

Şablon, [yazım kılavuzunu](.claude/skills/yazim-kilavuzu/) içerir. Ajan dilekçe ve sözleşme taslaklarında son okumayı bu kılavuzla yapar. Kamu kurumlarına yazılan yazılarda resmî yazışma kurallarını da uygular.

TDK metinleri ve dizini depoya dâhil değildir. Bunları `/kurulum` sırasında onay vererek veya aşağıdaki komutla kaynak sitelerden indirebilirsiniz. İndirme yapmazsanız ajan kısa kontrol listesini kullanır.

```bash
python3 .claude/skills/yazim-kilavuzu/scripts/kur.py
```

İndirilen içerik `.gitignore` ile depo dışında tutulur.

## Güncelleme

Güncellemeleri kontrol etmek için Git kurulu olmalıdır. Kendi kopyanızdaki `.sablon.json` dosyasına herkese açık şablonun adresini yazın.

```json
{
  "kaynak": "https://github.com/hasanimer/avukat-ikinci-beyin.git",
  "dal": "main"
}
```

Ardından ajanınıza “Şablon güncellemelerini kontrol et” yazın veya ana klasörde şu komutu çalıştırın.

```bash
python3 araclar/guncelle.py kontrol
```

Güncelleme yalnızca onayınızla ve yalnızca son kontrolde gördüğünüz değişiklikler için uygulanır. Kaynak kontrolden sonra değiştiyse durur. Müvekkil verisine ve sizin değiştirdiğiniz dosyalara dokunmaz. [Güncelleme rehberi](docs/guncelleme.md) hangi dosyaların değişebileceğini açıklar.

## Oturum başı kancası

Claude Code için [oturum başı ayarı](.claude/settings.json) etkinse `araclar/oturum_basi.py` yaklaşan süreleri, duruşmaları ve son oturum kartını ajana verir. Takip tablosunda okunamayan satır varsa bunu en üstte bildirir. Betik çevrim dışı çalışır ve kayıtları değiştirmez.

## Klasör yapısı

```
00-gelen/         Sınıflandırılmamış notlar ve belgeler
10-dosyalar/      Her dava/iş için bir klasör
20-muvekkiller/   Müvekkil notları
30-bilgi/         dizin.md  emsal/  mevzuat/  konular/
40-sablonlar/     notlar/  dilekceler/  sozlesmeler/
50-takip/         sureler.md  durusmalar.md  gunluk.md  son-oturum.md  acik-konular.md
60-buro/          Büro profili, tercihler, kontrol listeleri, politikalar
docs/             Kaynak bağlama, ek kaynaklar, gizlilik düzeyleri ve toplu arama (ara.py), maskeleme, dış içerik güvenliği, yedekleme, güncelleme, UDF, otomasyon
araclar/          denetle.py  ara.py  oturum_basi.py  guncelle.py  kanun_dizini.py  udf_metin.py  sure_hesapla.py  durusma_hazirlik.py  masraf.py  sozlesme_sihirbazi.py  takvim.py  dilekce_kontrol.py  dosya_analiz.py  celiski_avcisi.py  bagimsiz_inceleme.py  inceleme_degerlendirme.py  emsal_bul.py
testler/          Betiklerin ve şablonun testleri
ana-sayfa.md      Obsidian için canlı tablolar (Dataview)
AGENTS.md         Ajanın uyacağı kurallar
```

`_ornek-` ile başlayan dosya ve klasörler ile "(örnek)" işaretli satırlar kurgusal örneklerdir. Yapıyı gördükten sonra `/kurulum` ile kaldırabilirsiniz.

## Gizlilik

- Varsayılan `.gitignore`, müvekkil klasörlerinde (`00-gelen/`, `10-dosyalar/`, `20-muvekkiller/`) yalnızca şablonla dağıtılan README ve örnek dosyalara izin verir. Yerel ayarlar ve maskeleme anahtarları da dışlanır. Git bu kuralları yalnızca henüz izlenmeyen dosyalara uygular.
- **Müvekkil klasörleri git ile yedeklenmez.** Ayrı bir yedekleme düzeni kurun (bkz. `docs/yedekleme.md`).
- `50-takip/` tabloları depoya dâhildir. Bu tablolara müvekkil adı yazılmaz, dosya numarası kullanılır. Denetim betiği bu tabloları da tarar. Haftalık ve bakım raporları (`50-takip/haftalik/`) depoya alınmaz.
- **Maskeleme.** [Maskeleme rehberini](docs/maskeleme.md) izleyerek belgenin bir kopyasında kişisel bilgileri etiketlerle değiştirebilirsiniz. Anahtar dosyasını kasa dışında tutun.
- Bulut tabanlı bir yapay zekâ aracının okuduğu metinler sağlayıcının sunucularına gidebilir. Hangi veriyi paylaşacağınıza karar vermeden önce sağlayıcının veri saklama ve eğitimde kullanım koşullarını kontrol edin.

## Sorumluluk

Şablonlar başlangıç taslağı olarak hazırlanmıştır. Madde atıflarını, süreleri ve karar künyelerini her kullanımda güncel kaynaktan doğrulayın. Ajanın ürettiği her metin taslaktır ve sorumluluğu onu kullanan avukattadır.

## Katkı

Şablon, not yapısı ve iş akışı önerileri için konu (issue) veya değişiklik isteği (pull request) açabilirsiniz. Katkılarda gerçek kişi ve dosya bilgisi bulunmamalıdır.

## Lisans

[MIT](LICENSE). `.claude/skills/yazim-kilavuzu/` altındaki skill kendi [LICENSE](.claude/skills/yazim-kilavuzu/LICENSE) dosyasını taşır. İçindeki Vikipedi uyarlaması CC BY-SA 4.0 lisanslıdır ve skill'in kurulumla indirdiği TDK içeriğinin hakları sahiplerine aittir.

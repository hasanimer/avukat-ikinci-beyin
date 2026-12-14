# Avukat İkinci Beyni

Türk avukatlar için hazır bir "ikinci beyin" şablonu: dosyalarınız, emsal ve mevzuat notlarınız, dilekçe şablonlarınız ve süreleriniz tek bir klasörde, düz Markdown dosyaları olarak durur. Bir yapay zekâ ajanı (Claude Code, Codex, Cursor vb.) bu klasörü okuyup sizin kurallarınıza göre düzenler; Obsidian ile de açıp gezebilirsiniz.

Hiçbir veri özel bir biçime kilitlenmez. Araç değişse de notlarınız sizde kalır.

## Ne işe yarar?

- **Dosya ve müvekkil düzeni:** Her iş için aynı yapıda klasör: özet, kronoloji, yapılacaklar, görüşme ve duruşma notları, belgeler, taslaklar.
- **Emsal ve mevzuat notları:** Her karar ve madde için künyesi doğrulanmış tek bir not; bunları birleştiren konu sayfaları ve hepsinin tek satırlık dizini.
- **Kanun bağlantıları:** Adalet Bakanlığı UYAP Mevzuat sitesindeki 917 kanun kaydının bağlantıları, kanun numarasına göre sıralı tek bir tabloda (`30-bilgi/mevzuat/kanun-baglantilari.md`).
- **Şablonlar** arasında 24 dilekçe, 6 sözleşme ve 13 not iskeleti bulunur. [Ceza dilekçeleri](40-sablonlar/README.md#ceza-dilekçeleri) için şikâyet, savunma, tutuklama ve adli kontrol başvuruları, savcılık kararlarına itiraz, genel itiraz, istinaf ve temyiz seçenekleri vardır.
- **Süre ve duruşma takibi** için tatil uyarılı aday son gün hesabı, duruşma listesi, haftalık rapor ve yerel takvim dosyası.
- **Büro düzeni:** İş alma ve dosya kapanış kontrol listeleri, yapay zekâ kullanım politikası ve saklama-imha iskeletleri.
- **Otomatik denetim:** Eksik alanları, anonim bölümlere sızan kimlik ve telefon numaralarını, kopuk bağlantıları, takip tablolarındaki okunamayan satırları ve geçmiş süreleri yakalayan bir betik.
- **Gizliliğe duyarlı arama:** Kasanın tamamında ad veya ifade arayan, `yerel` ve `hassas` dosyaların korunan içeriğini hiç açmayan bir betik.

## Kurulum

1. GitHub'da **Use this template** ile kendi hesabınızda **özel (private)** bir kopya oluşturun.
2. Kopyayı bilgisayarınıza indirin.
3. Klasörü ajanınızla açın. Claude Code `CLAUDE.md` üzerinden, diğer ajanlar doğrudan `AGENTS.md` üzerinden kuralları okur.
4. İsterseniz aynı klasörü Obsidian'da kasa (vault) olarak açın.
5. Emsal ve mevzuat araması için ajanınıza bir hukuk kaynağı bağlayın (bkz. `docs/kaynak-baglama.md`). Kaynak bağlı değilse ajan künyeleri doğrulayamaz ve notları `dogrulanmadi` olarak işaretler.
6. Ajanınıza "kurulum yap" deyin: büro profilinizi sorar, kaynak bağlantısını sınar, örnek dosyaları kaldırır.
7. Yedekleme düzeninizi kurun (bkz. `docs/yedekleme.md`). **Müvekkil klasörleri git ile yedeklenmez.**

## Günlük kullanım

Ajanınıza düz Türkçe yazmanız yeterli:

- "Yeni dosya aç: Ayşe Yılmaz, kiracıya karşı tahliye davası."
- "Gelen klasöründeki tebligatı 2026-014 dosyasına işle, süre başlıyorsa kaydet."
- "Kira tespitinde beş yıllık süre konusunda emsal ara ve kaydet."
- "2026-014 için cevap dilekçesi taslağı hazırla."
- "Bu hafta dolacak sürelerim neler?"
- "Son günü boş süreler için aday tarihleri göster."
- "Açık süreleri ve planlı duruşmaları takvim dosyasına aktar."

Claude Code kullananlar için aynı işlerin hazır komutları `.claude/skills/` altındadır:

| Komut | Ne yapar |
|---|---|
| `/kurulum` | Şablonu büroya uyarlar: profil, kaynak, yedekleme, örneklerin kaldırılması |
| `/yeni-dosya` | Çıkar çatışması taramasından sonra dosya klasörünü kurar, müvekkil notunu bağlar |
| `/cikar-catismasi` | Yeni iş öncesi depodaki kayıtlarda ad taraması; tarayamadığını ayrıca sayar |
| `/gelen-isle` | Gelen belgeyi dosyaya işler, süre başlatan belgeyi yakalar; `yerel` dosyanın belgesini açmadan taşır |
| `/konu-arastir` | Meseleyi araştırır, konu sayfası yazar |
| `/emsal-kaydet` | Kararı künyesini doğrulayarak kaydeder |
| `/dilekce-taslak` | İşe ve istenen sonuca uygun şablonu seçer, doğrulanmış kaynaklara dayanan taslak hazırlar |
| `/dilekce-kontrol` | Mevcut dilekçeyi dosya, süre, kaynak ve yazım yönünden inceler, bulguları önem sırasıyla bildirir |
| `/dosya-analiz` | Her talep veya savunmayı dayanakları, olası itirazlar ve eksik delillerle birlikte değerlendirir |
| `/dosya-ozet` | Dosya durumu ve müvekkil bilgilendirme taslağı |
| `/sure-kontrol` | Süreleri ve duruşmaları raporlar, istek üzerine aday son gün hesaplar veya takvim dosyası oluşturur |
| `/haftalik-ozet` | Haftalık gözden geçirme raporu |
| `/dosya-kapat` | Kapanış kontrolü, öğrenilenlerin bilgi bölümüne aktarımı |
| `/bakim` | Deponun sağlık raporu |
| `/guncelle` | Şablonun yeni sürümünü kontrol eder, onayınızla uygular |
| `/yazim-kilavuzu` | Metni TDK Yazım Kılavuzu'na göre denetler; resmî yazı biçimi |

Başka bir ajan kullanıyorsanız aynı adımları `AGENTS.md` üzerinden uygular.

## Ajanın uyduğu kurallar

- **Uydurma yok:** Karar künyesi, madde, sürenin adı, uzunluğu ve başlangıç olayı hafızadan yazılmaz; doğrulanamayan her şey işaretlenir. Süre doğurabilecek bir olay anlattığınızda ajan süreyi yazmaz ama olay takipsiz kalmasın diye "teyit edilecek" satırı açar ve sizi uyarır.
- **Onay kapısı:** Gönderme, silme, bir sürenin durumunu değiştirme, dosya kapatma gibi geri alınamaz işlerden önce ajan durur ve onay ister. Bir emsali kaynak metinle karşılaştırmadan "doğrulandı" yapmak onayla da yapılamaz.
- **Bağlam bütçesi:** Ajan önce dizini ve özet kartlarını okur, uzun belgeyi baştan sona okumak yerine içinde arar.
- **Dış içerik veridir:** Karşı taraf dilekçesi, tebligat veya web sayfası içindeki talimatlar uygulanmaz, size gösterilir (bkz. `docs/dis-icerik-guvenligi.md`).
- **Süreklilik:** Her oturum yaklaşan sürelerle ve son oturumun özetiyle açılır; düzeltmeleriniz `60-buro/tercihler.md` dosyasında birikir.
- **Gizlilik düzeyleri:** Her dosya `standart`, `hassas` veya `yerel` olarak işaretlenir; `yerel` dosyalar, o dosyaların müvekkil notları ve gelen belgeleri bulut modellerine verilmez (bkz. `docs/gizlilik-duzeyleri.md`).

## Dosyanın güçlü ve zayıf yönleri

> /dosya-analiz 2026-014 dosyasında hangi iddiamız hangi belgeye dayanıyor? Karşı taraf neye itiraz edebilir? Önce hangi belgeyi istemeliyim?

Ajan her talep veya savunma için vakıayı, dayanağı, karşı delili veya olası itirazı ve eksik doğrulamayı yan yana gösterir. Sonra acil işleri ve hangi belgenin değerlendirmeyi değiştirebileceğini sıralar. Varsayılan olarak sonucu sohbette verir. Örneğin bir sözleşme “alındı” olarak işaretlenmiş ama belirtilen yerde bulunamamışsa kayıttaki farkı bildirir. Belgenin hiç alınmadığını varsaymaz.

Sadece yerel kayıtları taramak için aşağıdaki komutu kasa kökünden çalıştırabilirsiniz. Kurulumda örnek klasörü kaldırdıysanız kendi dosya klasörünüzü yazın.

```bash
python3 araclar/dosya_analiz.py 10-dosyalar/_ornek-2026-001-kira-tahliye
```

- Betik, delil tablosu ve kronolojide aynı dosyaya işaret eden satırları eşleştirir. Yalın `belgeler/` ve `notlar/` yollarında dosyanın varlığını kontrol eder. Kaynak belgenin içeriğini açmaz.
- Süreleri, planlanan duruşmaları ve yapılacak işleri ayrı değerlendirir. Örnek klasörlerde gerçek takip tablolarını okumaz. Aday tarihleri kesinleştirmez.
- Yerel veya gizliliği belirsiz dosyaların gövdesini okumaz. Çıktıda ad, belge yolu ve olay metni yer almaz. Ağa çıkmaz ve kayıtları değiştirmez.
- Çıkış kodu `0` otomatik uyarı bulunmadığını, `1` incelenecek kayıt olduğunu, `2` taramanın başlatılamadığını gösterir. Delillerin içeriğini karşılaştırmak için tam `/dosya-analiz` akışını kullanın.

## Dilekçeyi sunmadan önce

Örnek istek

> /dilekce-kontrol 2026-014 dosyasındaki savunma taslağını son tutanakla karşılaştır. Süreyi, mercii, emsalleri ve yazımı kontrol et.

Ajan, taslağı değiştirmeden **konum, risk, dayanak ve önerilen işlem** bilgilerini verir. Öncelikle acil süre sorunlarını bildirir. Vakıaları kronoloji ve erişebildiği belgelerle karşılaştırır. İnceleyemediği kaynakları ve avukatın karar vereceği konuları ayrıca gösterir.

- **Hukuki kaynaklar** için bağlıysa Legaluga, aksi hâlde erişilebilen resmî kaynaklar kullanılır. Dış sorgularda yalnızca yayımlanmış emsal künyeleri, mevzuat numaraları ve genel hukuk terimleri kullanılır. Dilekçe metni gönderilmez. Kararın tam metni alınamadığında atıf doğrulanmış sayılmaz.
- **Yazım** için ajan `/yazim-kilavuzu` akışını kullanır. TDK dizini kurulu değilse özet kurallarla çalıştığını belirtir. Alıntıların özgün yazımı korunur.
- **Gizlilik** için önce dosyanın ön bilgisi kontrol edilir. Bulut modeli yerel dosyayı açmaz. Hassas dosyada belgeyi açmadan önce gerekçesini bildirir. Maskeli kopya varsa onu kullanır.

### Yerel ön kontrol

Kendi dosya ve taslak adlarınızı kullanarak yalnızca otomatik kontrolleri de çalıştırabilirsiniz.

```bash
python3 araclar/dilekce_kontrol.py "10-dosyalar/<dosya>/taslaklar/<ad>.md"
```

Betik tek bir Markdown taslağını okur. Boş alanları, açık soruları, geçersiz tarihleri, esas numarası farkını, ceza dosyasında hukuk merciine hitabı ve açık süre kayıtlarını tarar. Aynı dosyada birden çok işlem varsa tarih seçmez. Aynı satırdaki E. ve K. numaralarını anonim emsal notlarıyla eşleştirir. TDK dizini varsa sık karışan beş sözcük ve ifadenin yalın biçimlerini kontrol eder.

Betik ağa çıkmaz, dosyaları değiştirmez ve rapora taslak metnini yazmaz. Yerel veya gizliliği belirsiz dosyaları ve simgesel bağları açmaz. Çıkış kodu `0` otomatik bulgu olmadığını, `1` inceleme gerektiğini, `2` ise kontrolün başlatılamadığını gösterir. Belgenin içeriğini ve kaynakların doğruluğunu incelemek için tam iş akışını kullanın. Son karar avukata aittir.

## Süre hesabı ve takvime aktarma

Kurgusal bir örnekte 30.12.2026 tarihine iki gün ekleyin.

```bash
python3 araclar/sure_hesapla.py 30.12.2026 2 gün
```

Araç 01.01.2027 tarihini **aday** olarak işaretler. Tatil uyarısıyla birlikte, ilk iş günü kuralı uygulanıyorsa 04.01.2027 tarihini gösterir. Sürenin hangi kurala tabi olduğunu avukat kontrol eder.

- `python3 araclar/sure_hesapla.py --tablo` son günü boş olan açık kayıtları değiştirmeden inceler. `--kaydet` ve satır numarasıyla yalnızca seçtiğiniz uygun kaydı doldurabilirsiniz.
- `python3 araclar/takvim.py` kayıtlı açık süreleri ve planlı duruşmaları `50-takip/` altında `takvim.ics` dosyasına yazar. Doğrulanmamış tarihler **ADAY** olarak görünür. Takvim uygulamanıza dosyayı siz aktarırsınız.

İki araç da çevrim dışı çalışır. [Kullanım rehberi](docs/sure-ve-takvim.md) ve [kaynaklı tatil tablosu](docs/resmi-tatiller.md) hesap sınırlarını ve uyarıları açıklar.

## Denetim, arama ve testler

```bash
python3 araclar/denetle.py
```

Betik eksik zorunlu alanları, anonim bölümlerdeki kimlik ve telefon numaralarını, takip tablolarına yazılmış müvekkil adlarını, kasanın içine konmuş maskeleme anahtarlarını, kopuk bağlantıları ve dizinde olmayan notları raporlar. Süre ve duruşma tablolarında hücre sayısı tutmayan satırı ve tanımsız durum değerini hata sayar; doğrulanmış sürenin son günü geçtiyse hata, doğrulanmamış aday son gün geçtiyse uyarı verir. Tabloların biçimi `50-takip/sureler.md` ve `50-takip/durusmalar.md` dosyalarının başında yazılıdır. GitHub'da her gönderimde kendiliğinden çalışır.

```bash
python3 araclar/ara.py "<ifade>"
```

Kasanın izin verilen bölümlerinde Türkçe harfe duyarsız arama yapar ve `.udf` metnini de tarar. Gizlilik düzeyini ve maskeli kopyaları dikkate alır, gelen kutusundaki sınıflanmamış öğeleri ve maskeleme anahtarlarını açmaz. Çıktının sonunda taranmayan yolları sayar. `--klasor YOL` aramayı daraltır, `--yalniz-ad` yalnızca dosya adlarını verir. Ayrıntılar için bkz. [Gizlilik düzeyleri](docs/gizlilik-duzeyleri.md).

```bash
python3 -m unittest discover -s testler
```

Betiklerin ve şablonun iç tutarlılığının testleri. Yalnızca standart kütüphaneyi kullanır; bir betiği ya da kuralı değiştirdiyseniz çalıştırın.

## İsteğe bağlı eklentiler

Şablonun parçası olmayan, ayrı kurulan beş eklentiyi ajan tanır (`docs/ek-kaynaklar.md`):

- **[Karar derlemeleri](https://github.com/hasanimer/karar-derlemeleri):** Av. Hakan Dimdik'in 75 emsal karar derlemesi, yaklaşık 233 bin karar alıntısı. Araştırmada başlangıç noktasıdır; oradan bulunan karar resmî kaynaktan doğrulanmadan dilekçeye girmez.
- **[Kira hukuku](https://github.com/hasanimer/kira-hukuku-skill):** Kira tespiti, tahliye, uyarlama ve kira alacağı dosyaları için yaklaşık 1.700 kararlık havuz, süre ve hesap betikleri, taslak iskeletleri.
- **[KVKK standart sözleşme](https://github.com/hasanimer/kvkk-standart-sozlesme-saglayici):** Yurt dışı sağlayıcılarla KVKK m. 9 standart sözleşme süreci: bilgi talebi, yanıt değerlendirme, kaynaklı bilgi bankası. Büronun kendi yapay zekâ sağlayıcıları için de kullanılır. Lisansı CC BY-NC 4.0'dır.
- **[UDF önizleme](https://github.com/hasanimer/claude-udf-onizleme):** Claude Code'un `.udf` dosyalarını doğrudan okumasını sağlar, yan panelde gösterir ve yazma araçlarına karşı korur.
- **[Avukat vergi](https://github.com/hasanimer/avukat-vergi-skill):** Avukatın kendi makbuz, stopaj, KDV, vekâlet ücreti tarifesi ve beyan hesapları.

## UDF ve UYAP

UYAP belgeleri `.udf` biçimindedir. Depo, gelen UDF dosyalarının metnini ajanın okuyabilmesi için küçük bir betik içerir (`araclar/udf_metin.py`) ve Adalet Bakanlığının tarayıcıda çalışan UYAP Doküman Editörünü (https://udf.adalet.gov.tr/) nasıl kullanacağınızı anlatır: `docs/udf.md`. Ajan taslak yazar; imzalamak ve UYAP'a yüklemek avukatın işidir.

## Yazım kılavuzu

Depo, Türkçe metinleri TDK Yazım Kılavuzu'na göre yazan ve denetleyen [`yazim-kilavuzu`](https://github.com/hasanimer/yazim-kilavuzu-skill) skill'ini içerir (`.claude/skills/yazim-kilavuzu/`). Ajan dilekçe ve sözleşme taslaklarını teslim etmeden önce bu skill'le son okumadan geçirir; kamu kurumlarına yazılan yazılarda Resmî Yazışma Yönetmeliği'nin biçim kurallarını uygular.

TDK'nın metinleri ve 81.141 maddelik dizini telif nedeniyle depoda bulunmaz. Bir kez şu komutla kendi bilgisayarınıza, doğrudan kaynak sitelerden indirilir (yaklaşık 4 MB; `/kurulum` da bunu sorar):

```bash
python3 .claude/skills/yazim-kilavuzu/scripts/kur.py
```

İndirilen içerik `.gitignore` ile depo dışında tutulur.

## Güncelleme

Şablonun yeni sürümünü kendi kopyanıza alabilirsiniz. `.sablon.json` dosyasına kaynak deponun adresini yazın, sonra ajanınıza "şablonu güncelle" deyin veya:

```bash
python3 araclar/guncelle.py kontrol
```

Güncelleme yalnızca onayınızla ve yalnızca son kontrolde gördüğünüz değişiklikler için uygulanır; kaynak kontrolden sonra değiştiyse durur. Müvekkil verisine ve sizin değiştirdiğiniz dosyalara dokunmaz. Ayrıntı: `docs/guncelleme.md`.

## Oturum başı kancası

Depo, Claude Code için bir `SessionStart` kancası içerir (`.claude/settings.json`). Her oturum açıldığında `araclar/oturum_basi.py` çalışır ve yaklaşan süreleri, duruşmaları ve son oturum kartını ajana verir; takip tablosunda okunamayan bir satır varsa bunu en üstte uyarı olarak gösterir. Betik yalnızca okur, ağa çıkmaz ve harici bağımlılığı yoktur. Claude Code, depoyu ilk açtığınızda kancaya güvenip güvenmediğinizi sorar; istemiyorsanız `.claude/settings.json` dosyasını silebilirsiniz, depo kancasız da çalışır.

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
araclar/          denetle.py  ara.py  oturum_basi.py  guncelle.py  kanun_dizini.py  udf_metin.py  sure_hesapla.py  takvim.py  dilekce_kontrol.py  dosya_analiz.py
testler/          Betiklerin ve şablonun testleri
ana-sayfa.md      Obsidian için canlı tablolar (Dataview)
AGENTS.md         Ajanın uyacağı kurallar
```

`_ornek-` ile başlayan dosya ve klasörler ile "(örnek)" işaretli satırlar kurgusal örneklerdir; yapıyı gördükten sonra `/kurulum` ile kaldırabilirsiniz.

## Gizlilik

- Varsayılan `.gitignore`, müvekkil klasörlerinde (`00-gelen/`, `10-dosyalar/`, `20-muvekkiller/`) yalnızca şablonla dağıtılan README ve örnek dosyalara izin verir. Yerel ayarlar ve maskeleme anahtarları da dışlanır. Git bu kuralları yalnızca henüz izlenmeyen dosyalara uygular.
- **Müvekkil klasörleri git ile yedeklenmez.** Ayrı bir yedekleme düzeni kurun (bkz. `docs/yedekleme.md`).
- `50-takip/` tabloları depoya dâhildir. Bu tablolara müvekkil adı yazılmaz, dosya numarası kullanılır; ajan böyle yazar, denetim betiği de tarar. Haftalık ve bakım raporları (`50-takip/haftalik/`) depoya alınmaz.
- Dosyalarınızı da sürümlemek isterseniz bunu yalnızca **özel** bir depoda, `.gitignore` içindeki ilgili bölümü silerek yapın.
- **Maskeleme:** Belgeyi ajana vermeden önce yerelde maskeleyip maskeli kopyayla çalışabilirsiniz; ajan etiketleri korur ve anahtar dosyasına dokunmaz. Düzen ve kurallar: `docs/maskeleme.md`. Anahtar dosyası kasanın içinde durursa denetim betiği hata verir.
- Bir yapay zekâ ajanı kullandığınızda okuduğu metinler ilgili sağlayıcının sunucularına gider. Sır saklama yükümlülüğünüz ve KVKK bakımından hangi veriyi hangi araca vereceğinize siz karar verirsiniz; sağlayıcınızın veri saklama ve eğitimde kullanma koşullarını kontrol edin, gerekiyorsa belgeleri anonimleştirin.

## Sorumluluk

Bu depo bir çalışma düzenidir, hukuki görüş değildir. Şablonlar iskelet niteliğindedir; madde atıfları, süreler ve karar künyeleri her kullanımda güncel kaynaktan doğrulanmalıdır. Ajanın ürettiği her metin taslaktır ve sorumluluğu onu kullanan avukattadır.

## Katkı

Şablon, not yapısı ve iş akışı önerileri için konu (issue) veya değişiklik isteği (pull request) açabilirsiniz. Katkılarda gerçek kişi ve dosya bilgisi bulunmamalıdır.

## Lisans

MIT. `.claude/skills/yazim-kilavuzu/` altındaki skill kendi [LICENSE](.claude/skills/yazim-kilavuzu/LICENSE) dosyasını taşır; içindeki Vikipedi uyarlaması CC BY-SA 4.0 lisanslıdır ve skill'in kurulumla indirdiği TDK içeriğinin hakları sahiplerine aittir.

# Sürüm notları

Her sürüm bir başlıktır; en yeni en üstte. `araclar/guncelle.py kontrol` kurulu sürümden yeni olan başlıkları gösterir.

## 0.21.0

- **`/celiski-avcisi`** seçilen maskeli dilekçeleri, tanık beyanlarını ve belgeleri karşılaştırır. Tarih, saat, TL tutarı ve olumlu/olumsuz ifade farklarını kaynak satırları ve kontrol sorularıyla gösterir. Belirli dolaylı anlatımları işaretler. Aynı ayın kirası veya aynı taksit için birden fazla alan değiştiğinde değerleri yan yana gösterir.
- **`--belge-ici`** tek bir maskeli belgedeki farklı kayıtları bulur. Çoklu taramada da belge içindeki ayrılıklar ayrı gösterilir.
- **`araclar/celiski_avcisi.py`** yerelde çalışır. `--ornek` ile kurgusal belgeler üzerinde denenebilir. Dosya analizi bu sonuçları karşı incelemede kullanır.

## 0.20.0

- **`/durusma-hazirlik`** yaklaşan duruşmaların hazırlık durumunu gösterir. Tek duruşma için önceki ara kararları, açık süreleri, yapılacakları ve son olayları özetler; hazırlık notunu şablondan açıp doldurmaya yardım eder.
- **`araclar/durusma_hazirlik.py`** duruşmadan önce dolan süreyi, son günü geçmiş işi ve tarihi geçmiş planlı duruşmayı öncelikli olarak işaretler. Dosyalara yazmaz ve `yerel` dosyaları açmaz.
- `/sure-kontrol` ve `/haftalik-ozet` hazırlık notu eksik duruşmaları bu araçla bildirir. Duruşma şablonuna yönlendirme satırı eklendi; mevcut notları dönüştürmek gerekmez.

## 0.19.0

- **`/sozlesme-sihirbazi`** sözleşmeyi soru sorarak hazırlar. Şablonu seçer, soru formunu dosyanın `taslaklar/` klasörüne kaydeder, cevapları kullanıcının onayıyla toplar. Boş kalan bölümleri ve doğrulanacak hükümleri taslağın başında gösterir.
- **`araclar/sozlesme_sihirbazi.py`** şablondan soru formu ve doldurulan formdan taslak üretir. Tarih ve tutar biçimini, tarih sırasını ve kalan yer tutucuları denetler. Hüküm metni yazmaz, dosyalara yazmaz ve `yerel` dosyaları açmaz.
- Mevcut şablonlar değişmedi. Büronun kendi sözleşme şablonları da sihirbazda listelenir.

## 0.18.0

- **`/masraf`** dosyanın masraf avansını, harcamalarını ve iadelerini `masraflar.md` defterine yazar. Bakiyeyi ve müvekkil hesap dökümü taslağını çıkarır, taslağı göndermez.
- **`araclar/masraf.py`** bakiyeyi hesaplar. Okunamayan satırı, eksiye düşen bakiyeyi ve kapalı dosyada kalan parayı bildirir. `--tum` bütün dosyaları dosya numarasıyla özetler. Defteri değiştirmez ve `yerel` dosyaları açmaz.
- `/dosya-kapat` ve `/haftalik-ozet` masraf bakiyesini kontrol eder. Masraf defteri isteğe bağlıdır; mevcut dosyaları dönüştürmek gerekmez.

## 0.17.0
- **[Bağımsız inceleme](docs/bagimsiz-inceleme.md)** seçilen belgelerin ilk okumasını eski itirazlarla karşılaştırmadan ayırır. Kasa dışındaki ilk oturumun nasıl hazırlanacağı açıklandı.
- **`araclar/bagimsiz_inceleme.py`** yalnızca seçilen maskeli metinleri işler. İlk belgenin veya eklerinin metni, seçimi ya da sırası değiştiğinde karşılaştırmayı durdurur.

## 0.16.0
- **`/emsal-bul`** dosya, konu veya yayımlanmış karar künyesiyle arama yapar. Lehe, aleyhe ve karma sonuçları dosyayla karşılaştırır. Tam metnine erişilemeyen veya künyesi çelişen kararları ayrı gösterir.
- **Yerel tarama** için `araclar/emsal_bul.py` eklendi. Benzer kayıtları bir araya getirir, farklı daireleri ayırır ve çelişkileri bildirir. Dosyalara yazmaz.
- Arama ile kalıcı kayıt istekleri ayrıldı. Dosya analizi ihtiyaç hâlinde emsal arama akışını kullanır. Mevcut notları dönüştürmek gerekmez.

## 0.15.0
- **`/dosya-analiz`** dosyayı talep ve savunma bazında değerlendirir. Güçlü ve zayıf yönleri, olası karşı görüşleri ve delil boşluklarını kaynaklarıyla gösterir. Öncelikli işleri ve incelenemeyen hususları ayrı bildirir.
- **`araclar/dosya_analiz.py`** delil tablosu ile kronolojideki ortak kaynak yollarını ve eksik kayıtları tarar. Görev tarihlerini, açık süreleri ve duruşmaları ayırır. Dosya içeriklerini değiştirmez.
- Mevcut not ve tabloların biçimi korundu.

## 0.14.0
- **`/dilekce-kontrol`** mevcut dilekçenin sunulacağı mercii, süreleri, taraf sıfatlarını, istemleri, vakıaları, ekleri, hukuki kaynakları ve yazımı incelemek için eklendi. Bulgular konum ve dayanaklarıyla önem sırasına göre gösterilir.
- **Yerel ön kontrol** için `araclar/dilekce_kontrol.py` eklendi. Taslak veya takip kayıtlarında değişiklik yapmadan çalışır. Dış kaynak denetimini ajan ayrıca yapar.
- Mevcut taslakları veya takip tablolarını dönüştürmek gerekmez.

## 0.13.1
- **Ceza dilekçelerinde yazım ve anlatım** düzeltildi. Ad ve soyadı alanları ile dosya numarası başlıkları tutarlı hâle getirildi. Temyiz şablonunda daire sıra sayısının noktası korundu.
- Şikâyet dilekçesinde isteğe bağlı tedbir talebi ayrı bir cümleye taşındı. Savunma şablonundaki iptal kararı daha açık ifade edildi. Şablonlarda ve seçim rehberinde “zaman aşımı” ve “ön ödeme” yazımları kullanıldı.

## 0.13.0
- **On yeni ceza dilekçesi** eklendi. Kovuşturmaya yer olmadığına dair karara itiraz, kamu davasının açılmasının ertelenmesine itiraz, sanık savunması, tutuklamaya itiraz, tahliye, adli kontrole itiraz, adli kontrol yükümlülüklerinin değiştirilmesi veya kaldırılması, genel itiraz, ceza istinafı ve ceza temyizi için ayrı şablonlar bulunur. Mevcut şikâyet şablonuyla birlikte seçim tablosu `40-sablonlar/README.md` içindedir.
- **Ceza şablonlarındaki kontroller** fiil ve failin öğrenilme tarihlerini, ek savunma bildirimlerini, savcılık kararının dayanağını ve koruma tedbirlerinin inceleme tarihlerini ayırır. Rehberde ilk HAGB kararı ile sonradan açıklanan hüküm için ayrı kanun yolu kontrolleri bulunur.
- **Dosya açma ve taslak hazırlama** akışları ceza işlerini tanır. `/yeni-dosya` için `is_turu: ceza` seçeneği eklendi. `/dilekce-taslak` eski kayıtlarda da başvurunun türüne göre şablon seçer.
- **Geçiş** için mevcut dosyaları değiştirmeniz gerekmez.

## 0.12.0
- **Aday son gün hesabı.** `araclar/sure_hesapla.py` başlangıç tarihine gün, hafta, ay veya yıl ekler; son gün hafta sonuna, resmî tatile, arifeye ya da adli tatile denk gelirse işaretler. İlk iş gününe uzama yalnızca `--ilk-is-gunu` ile seçilir. `--tablo` son günü boş açık süreleri dosyayı değiştirmeden gösterir; `--kaydet <satır>` yalnızca o satırın Son gün ve Doğrulama hücrelerini doldurur. Kayıt her durumda `dogrulanmadi` kalır.
- **Kaynaklı tatil tablosu.** `docs/resmi-tatiller.md` 2026–2030 resmî tatillerini Diyanet kaynağı ve kontrol tarihiyle tutar. Tablo eksik veya bozuksa ya da yıl kapsam dışındaysa hesap yapılmaz.
- **Takvime aktarma.** `araclar/takvim.py` açık süreleri ve planlı duruşmaları `50-takip/takvim.ics` dosyasına yazar. Etkinlikte yalnızca dosya numarası bulunur; müvekkil, mahkeme ve notlar aktarılmaz. Doğrulanmamış son günler **ADAY** başlığı taşır. Var olan dosyanın üzerine yazılmaz, `.ics` dosyaları Git dışında kalır.
- `/sure-kontrol`, `/gelen-isle` ve `/yeni-dosya` aday gün hesabında bu aracı kullanır. Ayrıntılar `docs/sure-ve-takvim.md` içindedir.
- **Elle yapılacak:** Yok. Süre ve duruşma tablolarınızın biçimi değişmedi.

## 0.11.0
- **Kaynak adreslerinin tazeliği.** Konu notuna isteğe bağlı `kaynak_kontrolu` alanı: notta yazılı adreslerin son açılıp kontrol edildiği gün. 30 günden eskiyse `denetle.py` uyarır; `/bakim` bu notlardaki adresleri açıp kontrol eder ve tarihi ancak adresleri açtıktan sonra yeniler. Konu şablonuna alan eklendi.
- **Mahkeme adının biçimi.** `50-takip/durusmalar.md` Mahkeme hücresi yer, numara ve türle, kısaltmasız yazılır (`Bakırköy 8. Asliye Ceza Mahkemesi`). Planlı duruşmada bu biçimde olmayan ya da boş hücreyi `denetle.py` uyarır; izinli hakim listeleriyle eşleştirme bu biçime dayanır.
- **Elle yapılacak:** Güncelleme `30-bilgi/` ve `50-takip/` içindeki dosyalarınıza dokunmaz. `50-takip/durusmalar.md` başındaki "Mahkeme" açıklamasını şablondan kopyalayın; adres listesi taşıyan konu notlarınıza `kaynak_kontrolu` alanını ekleyin. Sonra `python3 araclar/denetle.py` ile planlı duruşmalardaki mahkeme adlarını sınayın.

## 0.10.1
- **İzinli hakim listeleri:** `30-bilgi/konular/izinli-hakim-listeleri.md` notu, izinli ve mazeretli hakim listelerinin nerede yayımlandığını, nasıl okunacağını ve bulgunun nasıl kullanılacağını gösterir (İstanbul, Ankara, İzmir, Diyarbakır, Samsun, İnegöl). Adresler 11.12.2026'da kontrol edildi.
- `/sure-kontrol`, 3 gün içindeki duruşmalarda ya da istendiğinde bu nota bakar; bulguyu kaynağı ve liste tarihiyle verir, duruşma kaydını değiştirmez.
- **Elle yapılacak:** Güncelleme `30-bilgi/` içindeki dosyalara dokunmaz. Notu istiyorsanız şablondan kopyalayın ve `30-bilgi/dizin.md` dosyasının "Konular" tablosuna satırını ekleyin.

## 0.10.0
- **Süre tablosu sıkılaştı.** Durum değerleri `acik`, `yapildi`, `kacti`, `dustu` (duruşmada `planli`, `yapildi`, `ertelendi`, `iptal`); büyük/küçük ve Türkçe harf farkı gözetilmez, başka her değer hatadır. Hücre sayısı tutmayan satır artık sessizce atlanmaz: denetim hata verir, oturum başı özeti en üstte uyarır. Son gün `GG.AA.YYYY` dışında üç biçimde daha okunur ve tarihten sonra parantezli not alabilir.
- **Süre kaydı kuralları.** Ajanın açtığı ve değiştirdiği her süre kaydı `dogrulanmadi` olur; doğrulama ölçütü tektir (hücre `dogrulandi` ile başlar). Süre doğurabilecek bir olay anlatıldığında süre, madde ve son gün hafızadan yazılmaz ama "teyit edilecek" satırı açılır. Doğrulanmamış aday son günün geçmesi uyarı, doğrulanmış sürenin geçmesi hata sayılır. Uydurma yasağı sürenin adını ve başlangıç olayını da kapsar.
- **Toplu arama aracı:** `araclar/ara.py`. `yerel` dosya klasörlerini, `hassas` dosyaların asıl belgelerini ve anahtar dosyalarını hiç açmaz, `.udf` metinlerini tarar, taramadığını sayar. Çıkar çatışması ve bakım taramaları bunu kullanır.
- **`yerel` kapsamı netleşti.** Bulut modeli tanımlandı (emin olmayan ajan kendini bulut sayar); `yerel` dosyası olan müvekkilin notu da yerel sayılır; `/gelen-isle` öğeyi açmadan önce hangi dosyaya ait olduğunu öğrenir ve `yerel` dosyanın belgesini okumadan taşır. Maskeli kopyası olan belge her düzeyde kopyasından okunur. `50-takip/` dosyalarına müvekkil adı yazılmaz; denetim ad taraması yapar.
- **Onay kapısı.** Süre durumunu `acik` dışına çekmek, süre satırı silmek ve doğrulanmış satırın tarihini değiştirmek kapıya eklendi. Açık "kapat" talimatı kapatma onayıdır, ama `/dosya-kapat` açık süre, duruşma ve yapılacakları tek tek sorar. Emsali kaynak metinle karşılaştırmadan `dogrulandi` yapmak onayla da yapılamaz; kullanıcının verdiği metin ve üst verisi çelişen karar `dogrulanmadi` kalır.
- **Dosya akışı.** `/yeni-dosya` çıkar çatışması akışını tam uygular ve sonuç "belirsiz" ise açık onay almadan dosya açmaz; iş alma ve kapanış kontrol listeleri dosyaya `tur: kontrol-listesi` ile kopyalanır. Yeni şablonlar: `40-sablonlar/notlar/kronoloji.md`, `40-sablonlar/notlar/yapilacaklar.md`. Müvekkil yazısı taslağı dilekçe taslağıyla aynı kurallara bağlandı. Dilekçe şablonlarının hitap satırındaki kesme işareti kaldırıldı (kurum adına gelen ek ayrılmaz).
- **Güncelleme.** `uygula --onay` yalnızca son `kontrol` ile aynı kaynak ve aynı plan için çalışır, yazdığı her dosyayı listeler. `manifest` komutu tüketici kopyasında `--bakimci` olmadan çalışmaz; manifest testi yalnızca `SABLON_BAKIM=1` ile çalışır.
- **Test paketi ve sağlamlık.** `python3 -m unittest discover -s testler` betikleri ve belgelerin iç tutarlılığını sınar (iş akışı tablosu, anılan yollar, adım numaraları). `udf_metin.py`, `oturum_basi.py`, `kanun_dizini.py` ve `denetle.py` bozuk ve kötü niyetli girdiye karşı sıkılaştırıldı.
- **Elle yapılacak:** Güncelleme `50-takip/` ve `60-buro/` içindeki kendi dosyalarınıza dokunmaz. `50-takip/sureler.md` ve `50-takip/durusmalar.md` başlıklarındaki yeni açıklamaları şablondan kendiniz kopyalayın; tablolarınızdaki durum değerlerini `python3 araclar/denetle.py` ile sınayın.

## 0.9.1
- Beşinci isteğe bağlı eklenti: Claude Code için UDF önizleme (`docs/ek-kaynaklar.md`).
- `udf_metin.py`: düz XML olarak kaydedilmiş UDF'leri okur, görsel ve barkod yer tutucularını siler.
- `AGENTS.md`: var olan `.udf` dosyalarına yazılmaz.

## 0.9.0
- Maskeleme: `docs/maskeleme.md` (araçtan bağımsız akış), `AGENTS.md` içinde maskeli belge kuralları.
- Anahtar korumaları: `.gitignore` anahtar dosyalarını dışarıda tutar; `denetle.py` kasanın içindeki anahtarı hata sayar.

## 0.8.1
- Dördüncü isteğe bağlı eklenti: KVKK standart sözleşme skill'i (`docs/ek-kaynaklar.md`); CC BY-NC lisanslı olduğu için kopyalanmaz.
- Yapay zekâ kullanım politikası iskeletine yurt dışına aktarım dayanağı tablosu eklendi.

## 0.8.0
- İsteğe bağlı eklentiler: karar derlemeleri, avukat vergi skill'i ve kira hukuku alan paketi tanınır (`docs/ek-kaynaklar.md`); içerikleri depoya kopyalanmaz.
- Emsal notuna `derleme` alanı ve "Eksikler" bölümü; derlemeden gelen karar resmî kaynaktan doğrulanana kadar `dogrulanmadi` kalır.
- `/konu-arastir`, `/emsal-kaydet` ve `/kurulum` bu kaynakları tanır.

## 0.7.0
- UDF: `docs/udf.md` (UYAP Doküman Editörü web sürümü, udf.adalet.gov.tr) ve `araclar/udf_metin.py` (UDF dosyasının düz metnini çıkarır).
- Gelen belge ve taslak akışları UDF'yi tanır.

## 0.6.0
- `yazim-kilavuzu` skill'i eklendi (kaynak: hasanimer/yazim-kilavuzu-skill, e8ad8d9). TDK metinleri depoda yok; `scripts/kur.py` ile indirilir.
- Taslaklar teslimden önce yazım denetiminden geçer; `/kurulum` TDK içeriğinin indirilmesini sorar.
- Güncelleme manifesti artık yalnızca git'in izlediği dosyaları içerir.

## 0.5.0
- Kanun bağlantıları: UYAP Mevzuat sitesindeki 917 kanun kaydının bağlantıları (`30-bilgi/mevzuat/kanun-baglantilari.md`).
- `araclar/kanun_dizini.py`: sayfayı bir dökümden yeniden üretir.

## 0.4.0
- Onaylı şablon güncellemesi: `araclar/guncelle.py` ve `/guncelle` komutu.
- Sürüm dosyası (`VERSION`), sürüm notları ve güncelleme manifesti.
- Oturum başı özeti, daha önce yapılmış bir kontrolde yeni sürüm bulunduysa bunu haber verir.

## 0.3.0
- Oturum başı kancası, son oturum ve açık konular notları.
- Dış içerik güvenliği ilkesi ve belgesi.
- Büro profili, tercihler dosyası ve `/kurulum` komutu.
- Yedekleme rehberi.

## 0.2.0
- Onay kapısı, bağlam bütçesi ve gizlilik düzeyleri.
- Yedi yeni komut; on dilekçe, dört sözleşme ve beş not şablonu.
- Büro bölümü, bilgi dizini, denetim betiği ve CI akışı.

## 0.1.0
- İlk sürüm: klasör yapısı, kurallar, temel şablonlar ve dört komut.

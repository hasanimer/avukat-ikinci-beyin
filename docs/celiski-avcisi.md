# Çelişki Avcısı

Aynı olay için iki ayrı tarih veya saat mi verilmiş? Makbuzdaki tutarla dilekçedeki tutar uyuşuyor mu? Bir tanık tutanağın imzalandığını söylerken diğeri bunu reddediyor mu?

## Kurgusal deneme

```bash
python3 araclar/celiski_avcisi.py --ornek
```

Bu komut kasadaki belgelere erişmeden üç kurgusal metni karşılaştırır.

| İncelenecek konu | İlk kayıt | Diğer kayıt |
|---|---|---|
| Anahtar teslimi | B1 dilekçe, satır 2 · 12.03.2026 | B2 tanık beyanı, satır 2 · 14.03.2026 |
| Depozito | B1, satır 3 · 15.000,00 TL | B3 makbuz, satır 2 · 12.500,50 TL |
| Teslim tutanağı | B1, satır 4 · imzalandı | B2, satır 3 · imzalanmadı |

Örneğin makbuz bir taksite ait olabilir. Aynı dönemi ve aynı ödemeyi karşıladığını doğrulamadan tutar farkından sonuç çıkarmayın.

## Kendi dosyanızda

Ajanınıza “`/celiski-avcisi` ile seçtiğim dilekçeyi, tanık beyanını ve makbuzu depozito açısından karşılaştır” diyebilirsiniz. Ajan, sayısal taramanın ardından kaynakların bağlamını ve farklı sözcüklerle anlatılan olayları ayrıca inceler. Ajanla paylaşılan içerik için [gizlilik düzeyleri](gizlilik-duzeyleri.md) geçerlidir.

Yalnız yerel tarama için proje kökünde aşağıdaki örnek adları kendi seçimlerinizle değiştirin.

```bash
python3 araclar/celiski_avcisi.py "10-dosyalar/2026-014-kira" -- "dilekce.md" "tanik.txt" "makbuz.udf"
```

Yalnızca bir tutanağın kendi içindeki farklı beyanları görmek için tek belge seçin.

```bash
python3 araclar/celiski_avcisi.py --belge-ici "10-dosyalar/2026-014-kira" -- "tutanak.udf"
```

Çoklu tarama da her belgenin içini ayrıca kontrol eder. Örneğin B1'de aynı alan için iki ayrı tutar varsa ikisini de satırlarıyla gösterir. Bunlardan birini doğru kabul etmez. B2 ve B3 kendi aralarında karşılaştırılabilir. Belgeler arası aday sayısı, belge içi grupları içermez.

- **Kapsam.** Aynı dosyanın `belgeler/maskeli/` klasöründen tek belge modunda bir, karşılaştırmada 2–12 farklı TXT, Markdown veya UDF metni seçin. Alt klasör, bağlantı, ham asıl, PDF ve görsel açılmaz. Maskeyi önce kontrol edin. Betik kendisi maskeleme yapmaz.
- **Kaynak.** B1, B2, B3 komuttaki sıradır. Satırlar 1’den başlar. UDF satırı [UDF okuyucusunun](udf.md) ürettiği metne aittir. Art arda boş satırlar birleşebilir. Görsel, imza ve sayfa düzeni incelenmez. Tekrarlanan aynı değer için ilk konum gösterilir.
- **Gizlilik.** Betik ağ kullanmaz, belge yazmaz ve çıktıdaki kaynaklara adları yerine sıra verir. Standart ve hassas dosyalarda yalnız maskeli kopyaları açar. Yerel, belirsiz veya numarası uyuşmayan dosyada durur. Bir seçim okunamazsa kısmi rapor üretmez. Toplam sınır 200.000 karakterdir.
- **Çıkış kodu.** `0` otomatik aday bulunmadı, `1` incelenecek fark veya çok değerli alan var, `2` seçim hatası. En çok 50 belgeler arası aday ve 50 belge içi grup gösterilir. Her belge içi grupta ilk beş farklı değer listelenir.

## Hangi farklar bulunabilir?

Aşağıdaki eşleştirmeler kurgusaldır.

| İlk metin | İkinci metin | Beklenen işlem |
|---|---|---|
| 1. taksit 500 TL | 2. taksit 600 TL | Ayrı taksitleri birleştirmez |
| Mart ayına ait kira bedeli 12.03.2026 tarihinde 9.000 TL olarak ödenmiştir | Mart kirası 14 Mart 2026 tarihinde 8.000 TL ödendi | Tarih ve tutarı birlikte gösterir |
| Anahtar saat 09.15’te teslim edildi | Anahtar saat 10:30’da teslim edildi | İki saati karşılaştırır |
| Tanık, anahtarın teslim edildiğini söyledi | Anahtar teslim edilmedi | İlk beyanı aktarım olarak işaretler |
| Senet imzalandı | Senet imzalanmadı | Aynı belgedeyse iki konumu belge içi incelemeye ayırır |

## Eşleştirmenin sınırları

Betik büyük/küçük harf ve Türkçe karakter farklarını sadeleştirir. Konuyu, yüklem kökünü ve diğer alanları koruyarak tek bir değişkeni karşılaştırır. Tek başına bir sonraki satıra taşan küçük harfle başlayan tanıdık yüklemi önceki satıra bağlayabilir. Bu durumda iki satırın aralığını gösterir.

- **Tarih ve saat.** Gün önce yazılan noktalı, eğik çizgili ve tireli tarihler, yıl önce yazılan ISO biçimi ve Türkçe ay adları desteklenir. Saat için `09:15` veya `saat 09.15` yazımı tanınır. Tek başına `09.15` saat sayılmaz. Cihaz saatleri ve saat dilimleri otomatik düzeltilmez.
- **Tutar ve dönem.** `1.500,5 TL` ve `₺1500,50` eşittir. Yabancı para çevrilmez. Birinci ile onuncu arasındaki yazıyla belirtilen taksitler numaralarıyla eşleştirilebilir. Açık bir ay adıyla belirtilen kira veya numaralı taksitte tarih ve tutar birlikte yazılıysa birden fazla değişen alan ayrıca gösterilebilir. Eksik değerler tahmin edilmez.
- **İfade.** “Ödendi / ödenmedi” gibi tanımlı çiftlerle çalışır. Tanık, davacı veya davalının teslim, imza, ödeme ya da tebliğe ilişkin belirli sözlerini aktaran cümleleri tanır. Aktarım bir kişinin beyanıdır. Olayı kimin gördüğünü veya hangi beyanın doğru olduğunu belirlemez.
- **Kapsam dışı.** Sorular, bazı belirsizlik ifadeleri ve bir cümlede aynı türden birden fazla tarih, saat veya tutar otomatik taramada atlanabilir. Örtük inkârlar, farklı anlatımlar ve uzun cümleler gözden kaçabilir. Benzer sözler ayrı olaylara ait olabilir. Her kaydın bağlamını kontrol edin. Ortak alan bulunamaması belgelerin tutarlı olduğunu göstermez.

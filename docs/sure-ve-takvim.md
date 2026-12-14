# Süre hesabı ve takvime aktarma

Hesaplayıcı **aday son gün** önerir. Takvim aracı yalnızca tabloya kaydedilmiş tarihleri okur. İki araç da Python 3.9 veya daha yeni bir sürümle çevrim dışı çalışır. Komutları kasa kökünde çalıştırın.

## Bir tarihi hesaplayın

Aşağıdaki örnekteki süre kurgusaldır. Somut işlemde başlangıç olayını, tarihi, süreyi ve uygulanacak kuralı belgeden veya güncel mevzuattan doğrulayın.

```bash
python3 araclar/sure_hesapla.py 30.12.2026 2 gün
```

| Bu örnekte | Sonuç |
|---|---|
| Takvim hesabı | 01.01.2027, resmî tatil |
| Sonraki iki gün | Cumartesi ve pazar |
| İlk iş günü kuralı geçerliyse | 04.01.2027, pazartesi |

Araç normalde ilk tarihi aday olarak tutar. İşleme ilk iş gününe uzama kuralının uygulandığını doğruladıysanız komuta `--ilk-is-gunu` ekleyin. Bu seçenek yalnızca hafta sonunu ve tam gün tatilleri atlar. Komut tek başına tabloya yazmaz.

- Başlangıç için `GG.AA.YYYY`, `G.A.YYYY`, `GG/AA/YYYY` veya `YYYY-AA-GG` kullanın. Süre, pozitif tam sayı ve `gün`, `hafta`, `ay` veya `yıl` biriminden oluşur.
- Gün hesabında başlangıç sayılmaz. Aradaki tatiller sayılır. Haftada aynı gün, ay ve yılda karşılık gelen gün esas alınır. O gün yoksa hedef ayın son günü seçilir.
- Yarım günler ve adli tatil ayrıca işaretlenir. Bunların hukuki etkisi, bitiş saati, elektronik tebligatın başlangıcı, idari izinler ve özel durma veya uzama kuralları hesaplanmaz. İş günü sayısı verilen süreyi takvim günü olarak girmeyin.
- [Tatil tablosu ve resmî kaynaklar](resmi-tatiller.md) 2026–2030 yıllarını kapsar. Son gün veya bakılması gereken sonraki gün kapsam dışındaysa araç uyarır ve kayıt yapmaz.

## Tabloyu inceleyin ve bir adayı kaydedin

```bash
python3 araclar/sure_hesapla.py --tablo
```

Ön izleme `50-takip/sureler.md` dosyasındaki satır numaralarını ve hesapları gösterir. Dosyayı değiştirmez. Örnekler, kapanmış süreler ve son günü dolu kayıtlar hesaba katılmaz.

Kayıt için büronun dosya numarası, işlem ve dayanak bulunmalıdır. Başlangıç hücresi tek bir açık tarih, Süre hücresi örneğin `2 gün` içermelidir. Son gün boş veya `[hesaplanacak]`, Doğrulama yalnızca `dogrulanmadi`, Durum `acik` olmalıdır. Önceki doğrulama notlarına dokunulmaz.

Ön izlemedeki satırı dosyada tekrar kontrol edin. Aşağıdaki kurgusal örnekte `21` dosyadaki satır numarasıdır. Tabloyu düzenlediyseniz ön izlemeyi yenileyin.

```bash
python3 araclar/sure_hesapla.py --kaydet 21
```

Komut yalnızca seçilen satırın **Son gün** ve **Doğrulama** hücrelerini doldurur. İlk iş gününü seçmeniz gerekiyorsa hem ön izlemeye hem de kayıt komutuna `--ilk-is-gunu` ekleyin. Tarih her durumda aday kalır. Avukat kontrol ettikten sonra doğrulamayı ayrıca kaydeder.

## Takvim dosyasını oluşturun

```bash
python3 araclar/takvim.py
```

Araç `50-takip/` klasöründe `takvim.ics` oluşturur. Aynı adlı dosyanın üzerine yazmaz. Başka bir adla kaydetmek için kasa kökünde veya `50-takip/` içinde yeni bir dosya seçin.

```bash
python3 araclar/takvim.py --cikti 50-takip/yeni.ics
```

- **Süreler** için `acik` satırların kayıtlı son günü tam gün etkinlik olur. Doğrulanmamış olanlar **ADAY** başlığını taşır. Tam gün gösterimi işlemin son saatini belirtmez.
- **Duruşmalar** için `50-takip/durusmalar.md` içindeki `planli` satırların tarihi ve Türkiye saati kullanılır. Saat `10.00` veya `10:00` biçiminde olmalıdır. Dosyada saat UTC olarak saklanır. Takvim uygulaması kendi saat dilimine çevirir. Bitiş saati eklenmez.
- **Kapsam** geçmişte kalmış açık ve planlı kayıtları da içerir. Örnekler, kapanmış süreler ve iptal edilmiş, ertelenmiş veya yapılmış duruşmalar aktarılmaz.
- **Uyarı** çıkarsa bildirilen satırları kontrol edin. Eksik tarih, geçersiz saat veya hatalı dosya numarası olan kayıt atlanır. Anlaşılamayan doğrulama değeri aday sayılır. Sağlam kayıtlar aktarılır, uyarı varsa araç 1 koduyla çıkar. Tablo okunamıyorsa, başlık hatalıysa veya hiç aktarılabilir kayıt yoksa yeni dosya oluşmaz.
- **Gizlilik** için etkinlikte yalnızca genel başlık, büro dosya numarası, zaman ve takvim biçiminin gerektirdiği alanlar bulunur. Müvekkil, mahkeme, işlem, dayanak ve notlar aktarılmaz. Dosyalar Git dışında tutulur.

Dosyayı istediğiniz takvim uygulamasında açıp hedef takvimi seçin. Paylaşılan takvimlerde dosya numaraları da görünür. Bu tek seferlik bir kopyadır. Sonradan değişen veya iptal edilen kayıtlar takvimde kendiliğinden güncellenmez. Yeni dosyayı içe aktarmadan önce eski kayıtları ve olası tekrarları kontrol edin.

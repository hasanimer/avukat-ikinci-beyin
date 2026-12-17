# Sözleşme sihirbazı

Sihirbaz, `40-sablonlar/sozlesmeler/` altındaki bir şablonu soru formuna çevirir. Doldurulan formdan, eksikleri en üstte listelenen bir sözleşme taslağı üretir. Ajan bu akışı `/sozlesme-sihirbazi` komutuyla soru sorarak yürütür.

## Üç adım

```bash
python3 araclar/sozlesme_sihirbazi.py --liste
python3 araclar/sozlesme_sihirbazi.py --form kira-sozlesmesi > 10-dosyalar/<dosya>/taslaklar/<tarih>-kira-sozlesmesi-cevaplar.md
python3 araclar/sozlesme_sihirbazi.py --taslak 10-dosyalar/<dosya>/taslaklar/<tarih>-kira-sozlesmesi-cevaplar.md
```

1. `--liste` kullanılabilir şablonları ve soru sayılarını gösterir. Büronun bu klasöre eklediği şablonlar da listelenir.
2. `--form` boş soru formunu ekrana yazar. Formu dosyanın `taslaklar/` klasörüne kaydedin.
3. `--taslak` formu okur ve sözleşme taslağını ekrana yazar. Taslağı ayrı bir dosyaya kaydedin.

## Form

- **Temel bilgiler** tablosu yer, imza tarihi ve taraf adlarını sorar. Bilinen şablonlarda süre, kira bedeli, ücret veya ödeme tarihi gibi bilgiler de bu tabloda yer alır. Tarihler `GG.AA.YYYY`, tutarlar `1.250,50` biçiminde yazılır.
- Şablonda yer tutucusu (`[...]`) olan her bölüm bir sorudur. `>` ile başlayan satırlar sorunun açıklamasıdır ve taslağa geçmez. Cevabı bu satırların altına yazın.
- Boş bıraktığınız bölümde şablondaki yer tutucu kalır ve taslağın başında **açık soru** olarak listelenir.

Kendi şablonunuzu sihirbaza uygun hâle getirmek için başına `tur: sablon` ön bilgisini, bir `# Başlık` satırını ve `## 1. Bölüm` biçiminde başlıkları koyun. Son bölümün ilk paragrafından sonraki kısım imza bölümü sayılır. Bu kısımdaki `[Yer]`, `[gg.aa.yyyy]`, `[Taraf 1]` ve `[Taraf 2]` alanları Temel bilgiler tablosundan doldurulur.

## Taslak

Taslağın başında şu blok bulunur:

```
> TASLAK. Avukat onayı olmadan kullanılamaz.
> Şablon: `40-sablonlar/sozlesmeler/kira-sozlesmesi.md`
> Doğrulanacaklar: şablonun not alanı
> Açık sorular: boş kalan alan ve bölümler
> Kontrol: biçim ve tutarlılık uyarıları
```

Araç tarih ve tutar biçimini, bitiş tarihinin başlangıçtan sonra olup olmadığını, formda şablonda olmayan başlık veya alan bulunup bulunmadığını ve cevapta yer tutucu kalıp kalmadığını kontrol eder. Çıkış kodu `0` taslağın eksiksiz olduğunu, `1` açık soru veya uyarı bulunduğunu, `2` formun ya da şablonun okunamadığını gösterir.

## Sınırlar

- Araç hüküm metni yazmaz. Bölümleri sizin veya ajanın forma yazdığı cevaplardan oluşturur.
- Kira artışı, güvence, cezai şart veya avukatlık ücreti gibi yasal sınırları hesaplamaz. Bu hükümleri güncel mevzuattan doğrulayın.
- Ağa çıkmaz ve hiçbir dosyaya yazmaz. Formu yalnızca `10-dosyalar/<dosya>/taslaklar/` altında okur. `yerel` veya gizlilik düzeyi okunamayan dosyaların formunu açmaz.
- Taslak imzaya sunulmadan önce avukat tarafından okunur. Ajan taslağı göndermez.

# Masraf defteri

Her dosyanın masraf avansı, harcamaları ve iadeleri dosya klasöründeki `masraflar.md` tablosunda tutulur. `araclar/masraf.py` bu tabloyu okuyarak bakiyeyi hesaplar, eksik ve hatalı satırları bildirir ve müvekkil için döküm taslağı üretir.

## Tablo

Şablon `40-sablonlar/notlar/masraflar.md` dosyasındadır. Dosyaya kopyalarken ön bilgi bloğu silinir.

| Sütun | Ne yazılır |
|---|---|
| Tarih | `GG.AA.YYYY` |
| Tür | `avans`, `masraf` veya `iade` |
| Açıklama | Kısa açıklama; kişisel veri yazılmaz |
| Tutar | TL, binlik nokta ve kuruş virgülüyle: `1.250,50`. `₺` veya `TL` eki kabul edilir |
| Belge | Makbuz veya dekontun yeri (`belgeler/...`); yoksa boş |

Bakiye, alınan avanstan harcama ve iadeler düşülerek bulunur. `1250.50` gibi noktayla kuruş yazımı belirsiz sayılır ve satır hesaba katılmaz. Eksi tutar yazılmaz; müvekkile geri ödenen para `iade` satırıyla girilir.

## Komutlar

```bash
python3 araclar/masraf.py 10-dosyalar/_ornek-2026-001-kira-tahliye
python3 araclar/masraf.py 10-dosyalar/_ornek-2026-001-kira-tahliye --dokum
python3 araclar/masraf.py --tum --esik 500
```

- Tek dosyada alınan avansı, harcamayı, iadeyi ve bakiyeyi yazar.
- `--dokum` müvekkile gönderilebilecek bir Markdown tablosunu ekrana yazar. Belge yollarını dökümde göstermez. Okunamayan satır varsa döküm üretmez.
- `--tum` defteri olan bütün dosyaları dosya numarasıyla özetler. `--esik` kalan avansı verilen tutarın altına düşen dosyaları işaretler.
- `--bugun YYYY-AA-GG` ileri tarihli kayıt kontrolünü verilen güne göre yapar.

Çıkış kodu `0` bulgu olmadığını, `1` incelenecek kayıt olduğunu, `2` defterin veya klasörün okunamadığını gösterir.

## Uyarılar

| Etiket | Ne zaman |
|---|---|
| `ÖNCELİKLİ` | Bakiye eksiye düştü, kapalı dosyada bakiye kaldı veya okunamayan satır yüzünden hesap eksik |
| `EKSİK` | Satırın tarihi, türü, tutarı veya açıklaması okunamadı; satır hesaba katılmadı |
| `İNCELE` | İleri tarihli kayıt, defterde hiç kayıt yok veya kalan avans eşiğin altında |

## Sınırlar

- Betik ağa çıkmaz ve hiçbir dosyaya yazmaz. Dökümü `taslaklar/` altına `/masraf` iş akışı kaydeder.
- Harç ve gider tarifesi, avukatlık ücreti, stopaj ve KDV hesaplanmaz. Bu tutarlar kaynaktan doğrulanır.
- `yerel` veya gizlilik düzeyi okunamayan dosyaların defteri açılmaz; `--tum` bunları yalnızca sayar.
- Defter müvekkil klasöründe durduğu için Git ile yedeklenmez. Yedekleme için [yedekleme rehberine](yedekleme.md) bakın.
- Hesap taslaktır. Tutarları makbuz ve dekontlarla avukat karşılaştırır.

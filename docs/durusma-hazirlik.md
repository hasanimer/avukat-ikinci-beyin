# Duruşma hazırlığı

`araclar/durusma_hazirlik.py` yaklaşan duruşmaların hazırlık notu olup olmadığını gösterir ve tek bir duruşma için dosyadaki kayıtlardan hazırlık özeti çıkarır. Hiçbir dosyaya yazmaz; özeti `/durusma-hazirlik` akışı hazırlık notuna taşır.

## Komutlar

```bash
python3 araclar/durusma_hazirlik.py --liste
python3 araclar/durusma_hazirlik.py --liste --gun 7
python3 araclar/durusma_hazirlik.py --dosya 2026-001 --tarih 12.03.2026
```

- `--liste` önümüzdeki 14 gün (ya da `--gun` ile verilen süre) içindeki `planli` duruşmaları sıralar ve her birinin hazırlık notunun durumunu yazar: hazır, boş, yok, okunamadı veya yol geçersiz. Tarihi geçmiş ama hâlâ `planli` görünen duruşmaları ayrıca bildirir.
- `--dosya` dosyanın sıradaki planlı duruşması için özet yazar. `--tarih` belirli bir duruşmayı seçer; geçmiş duruşmalar da seçilebilir.
- `--bugun YYYY-AA-GG` hesapları verilen güne göre yapar.

Çıkış kodu `0` bulgu olmadığını, `1` incelenecek bulgu olduğunu, `2` aracın başlatılamadığını (tablo okunamadı, dosya bulunamadı, yerel dosya) gösterir.

## Hazırlık notu

Hazırlık notunun yolu `50-takip/durusmalar.md` tablosunun "Hazırlık notu" hücresinde, dosya klasörüne göre yazılır: `notlar/2026-03-12-durusma.md`. Hücre boşsa araç bu adı kendisi dener. Not, `40-sablonlar/notlar/durusma.md` şablonundaki "Hazırlık" bölümüne şablon etiketleri dışında en az bir şey yazıldığında hazır sayılır.

## Özet neleri içerir

| Bölüm | Kaynak |
|---|---|
| Önceki duruşma | `notlar/` altında `tur: durusma` olan en son not: ara kararlar, sonraki duruşma için yapılacaklar, verilen süre sayısı |
| Açık süreler | `50-takip/sureler.md` içinde bu dosyaya ait `acik` kayıtlar |
| Açık yapılacaklar | `yapilacaklar.md` içinde işaretlenmemiş maddeler |
| Son olaylar | `kronoloji.md` içindeki son beş tarihli olay |
| Hazırlık notuna aktarılacaklar | Şablonun "Hazırlık" maddeleri; beklenen işlem tablodan gelir |

## Uyarılar

| Etiket | Ne zaman |
|---|---|
| `ÖNCELİKLİ` | Açık süre duruşmadan önce doluyor veya geçmiş, yapılacak işin son günü geçmiş, duruşma tarihi geçtiği hâlde `planli`, önceki duruşmada verilen süreler `sureler.md` tablosunda hiç yok |
| `EKSİK` | Hazırlık notu yok veya boş, tablo satırı okunamadı, dosya klasörü bulunamadı |
| `İNCELE` | Sürenin son günü yok, önceki notta ara karar yazılmamış, tanımsız durum |

## Sınırlar

- Yerel veya gizliliği belirsiz dosyaları açmaz; listede yalnız sayısını verir.
- Şablonla gelen "(örnek)" satırlarını listeye katmaz. Kurgusal örnek dosya `--dosya` ile denenebilir.
- Ara kararın yerine getirilip getirilmediğine, sürenin doğruluğuna veya hukuki dayanağa karar vermez. Bunları avukat belgeyle kontrol eder.

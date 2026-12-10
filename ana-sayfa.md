# Ana sayfa

Obsidian'da [Dataview](https://github.com/blacksmithgu/obsidian-dataview) eklentisi kuruluysa aşağıdaki sorgular canlı tablo olarak görünür. Eklenti yoksa aynı bilgiyi ajanınıza sorabilirsiniz: "açık dosyalarımı listele".

## Açık dosyalar
```dataview
TABLE dosya_no AS "No", is_turu AS "Tür", sonraki_islem AS "Sıradaki işlem", sonraki_islem_tarihi AS "Tarih"
FROM "10-dosyalar"
WHERE tur = "dosya" AND durum = "acik"
SORT sonraki_islem_tarihi ASC
```

## Bu ay hareketsiz kalan dosyalar
```dataview
TABLE dosya_no AS "No", file.mtime AS "Son değişiklik"
FROM "10-dosyalar"
WHERE tur = "dosya" AND durum = "acik" AND file.mtime < date(today) - dur(30 days)
SORT file.mtime ASC
```

## Doğrulanmamış emsaller
```dataview
TABLE mahkeme, daire, esas_no, karar_no, konu
FROM "30-bilgi/emsal"
WHERE dogrulama = "dogrulanmadi"
```

## Son güncellenen konu sayfaları
```dataview
TABLE alan, guncelleme
FROM "30-bilgi/konular"
SORT guncelleme DESC
LIMIT 10
```

## Hızlı erişim
- [[sureler]] · [[durusmalar]] · [[gunluk]]
- [[dizin]]: bilgi notlarının dizini

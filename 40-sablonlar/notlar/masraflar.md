---
tur: sablon
belge: masraflar
not: "Dosyaya kopyalarken bu ön bilgi bloğunu silin; masraflar.md ön bilgisizdir."
---

# Masraflar: [YYYY-NNN]

Her satır tek para hareketidir. Tür `avans` (müvekkilden alınan masraf avansı), `masraf` (dosya için yapılan harcama) veya `iade` (müvekkile geri ödenen avans) olur. Tutar TL olarak, binlik nokta ve kuruş virgülüyle yazılır: `1.250,50`. Belge sütunu makbuz veya dekontun yerini gösterir; yoksa boş kalır. Avukatlık ücreti, vergi ve makbuz hesabı bu tabloya yazılmaz. Bakiye için `python3 araclar/masraf.py` kullanılır.

| Tarih | Tür | Açıklama | Tutar | Belge |
|---|---|---|---|---|
| [gg.aa.yyyy] | [avans, masraf veya iade] | [Açıklama] | [1.250,50] | [`belgeler/...` veya boş] |

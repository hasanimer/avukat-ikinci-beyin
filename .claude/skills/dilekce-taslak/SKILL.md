---
name: dilekce-taslak
description: Bir dosya için dilekçe, ihtarname veya sözleşme taslağı hazırlar; yalnızca doğrulanmış emsal ve mevzuat notlarına dayanır. Kullanıcı "dilekçe yaz", "cevap dilekçesi hazırla", "taslak hazırla", "istinaf yaz", "ihtarname çek", "sözleşme taslağı" dediğinde kullan.
---

# Taslak hazırlama

1. Dosyanın `dosya.md`, `kronoloji.md`, son duruşma notu ve cevap verilecek belgeyi (karşı taraf dilekçesi, karar) oku.
2. `60-buro/tercihler.md` ve `60-buro/buro-profili.md` dosyalarını oku; üslup, başlık ve imza bloğu buradan gelir.
3. `40-sablonlar/` altından uygun şablonu seç. Büronun kendi şablonu varsa onu tercih et. Uygun şablon yoksa en yakın iskeleti uyarlayıp bunu belirt.
4. İlgili konu sayfalarını `30-bilgi/konular/` altında bul. Konu sayfası yoksa önce `konu-arastir` iş akışını öner.
5. Yazarken:
   - Her vakıa cümlesi kronolojideki bir satıra dayanır. Kronolojide olmayan olguyu yazma; kullanıcıya sor.
   - Her karar atfı `dogrulama: dogrulandi` olan bir emsal notuna dayanır. Doğrulanmamış kararı metne koyma; taslağın başındaki listeye yaz.
   - Her madde atfı bir mevzuat notuna veya bağlı kaynaktan o an yapılan kontrole dayanır.
   - Alıntılar yalnızca emsal notunun "Alıntı" bölümünden birebir alınır.
   - Türkçe yazım için TDK kurallarına uy; taslağı kaydetmeden önce `yazim-kilavuzu` skill'iyle son okumadan geçir (yalnızca yazım ve noktalama; içeriğe dokunma).
6. Taslağı `taslaklar/YYYY-AA-GG-belge-adi.md` olarak kaydet. En başa şu bloğu koy:

   ```
   > TASLAK. Avukat onayı olmadan kullanılamaz.
   > Doğrulanmayanlar: [liste veya "yok"]
   > Açık sorular: [liste veya "yok"]
   > Süre: [bu belgenin son günü ve dayanağı, biliniyorsa]
   ```
7. `yapilacaklar.md` dosyasına "taslağı gözden geçir" maddesi ekle; `50-takip/gunluk.md` dosyasına satır yaz.
8. Kullanıcıya taslağın yolunu, dayandığı emsalleri ve zayıf gördüğün noktaları bildir.

Kullanıcı UDF isterse `docs/udf.md` içindeki yolu izle: bağlı bir dönüştürme aracı varsa imzasız UDF taslağı üret, yoksa metni UYAP Doküman Editörüne (https://udf.adalet.gov.tr/) nasıl aktaracağını söyle.

Taslağı hiçbir yere gönderme, hiçbir sisteme yükleme, imzalama.

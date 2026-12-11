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
   - Her vakıa cümlesi kronolojideki bir satıra dayanır. Kronolojide olmayan olguyu yazma; kullanıcıya sor. Soramıyorsan ya da cevap gelmediyse taslağı yine yaz ama eksik olguyu `[köşeli parantez]` yer tutucusuyla bırak ve baştaki "Açık sorular" listesine ekle.
   - İstenen belge dosyanın türüyle uyuşmuyorsa (örneğin ihtiyaç nedeniyle tahliye dosyasında ödememe ihtarı) bunu yazmadan önce kullanıcıya söyle; soramıyorsan taslağın başına yaz.
   - İhtarname ve müvekkil yazılarına karar atfı yalnızca kullanıcı isterse konur; dilekçelerde olağandır.
   - Her karar atfı `dogrulama: dogrulandi` olan bir emsal notuna dayanır. Doğrulanmamış kararı metne koyma; taslağın başındaki listeye yaz.
   - Her madde atfı bir mevzuat notuna veya bağlı kaynaktan o an yapılan kontrole dayanır.
   - Alıntılar yalnızca emsal notunun "Alıntı" bölümünden birebir alınır. Emsal notunun "Değerlendirme" bölümünde kararı bu dosyadan ayıran bir olgu ya da çekince yazıyorsa baştaki "Zayıf noktalar" satırına taşı.
   - Süre uzunluğu ve son gün yalnızca `50-takip/sureler.md` satırından ya da bağlı kaynaktan alınır; satır doğrulanmamışsa bunu baştaki "Süre" satırında belirt.
   - Türkçe yazım için TDK kurallarına uy; taslağı kaydetmeden önce `yazim-kilavuzu` skill'iyle son okumadan geçir (yalnızca yazım ve noktalama; içeriğe dokunma). TDK dizini kurulu değilse skill'in hızlı kontrol listesiyle yap ve baştaki bloğa "yazım denetimi dizinsiz yapıldı" satırını ekle.
6. Taslağı `taslaklar/YYYY-AA-GG-belge-adi.md` olarak kaydet. En başa şu bloğu koy:

   ```
   > TASLAK. Avukat onayı olmadan kullanılamaz.
   > Doğrulanmayanlar: [liste veya "yok"]
   > Açık sorular: [liste veya "yok"]
   > Zayıf noktalar: [atıf yapılan kararların bu dosyadan ayrılan olguları ve diğer çekinceler; yoksa "yok"]
   > Süre: [bu belgenin son günü, dayanağı ve doğrulama durumu; bilinmiyorsa "bilinmiyor"]
   ```
7. `yapilacaklar.md` dosyasına "taslağı gözden geçir" maddesi ekle; `50-takip/gunluk.md` dosyasına satır yaz.
8. Kullanıcıya taslağın yolunu, dayandığı emsalleri ve zayıf gördüğün noktaları bildir.

Kullanıcı UDF isterse `docs/udf.md` içindeki yolu izle: bağlı bir dönüştürme aracı varsa imzasız UDF taslağı üret, yoksa metni UYAP Doküman Editörüne (https://udf.adalet.gov.tr/) nasıl aktaracağını söyle.

Taslağı hiçbir yere gönderme, hiçbir sisteme yükleme, imzalama.

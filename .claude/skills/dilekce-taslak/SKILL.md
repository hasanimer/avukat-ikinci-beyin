---
name: dilekce-taslak
description: Doğrulanmış kaynaklara dayanarak dilekçe, ihtarname veya sözleşme taslağı hazırlar. Kullanıcı "dilekçe yaz", "cevap dilekçesi hazırla", "taslak hazırla", "istinaf yaz", "ihtarname çek", "sözleşme taslağı" dediğinde kullan. Ceza savunması, tutuklamaya veya adli kontrole itiraz, tahliye, adli kontrol değişikliği ve temyiz dilekçelerini de kapsar.
---

# Taslak hazırlama

1. Dosyanın `dosya.md`, `kronoloji.md`, son duruşma notu ve cevap verilecek belgeyi (karşı taraf dilekçesi, karar) oku.
2. `60-buro/tercihler.md` ve `60-buro/buro-profili.md` dosyalarını oku; üslup, başlık ve imza bloğu buradan gelir.
3. `40-sablonlar/` altından uygun şablonu seç. Büronun kendi şablonu varsa onu tercih et. Uygun şablon yoksa en yakın iskeleti uyarlayıp bunu belirt.
   - Sözleşmeyi kullanıcıyla soru sorarak hazırlamak daha uygunsa `sozlesme-sihirbazi` akışını öner.
   - Ceza işlerinde (eski kayıtlarda `is_turu: dava` olabilir) `40-sablonlar/README.md` içindeki seçim tablosunu kullan. Evreyi, sıfatı, varsa kararın türünü ve istenen sonucu kontrol et. Ceza istinafı ve temyizinde hukuk dairesine hitap eden şablonları kullanma.
   - Şikâyette fiil tarihini, fiilin ve failin kimliğinin öğrenildiği tarihleri ayrı kaydet. Bilinmeyen tarihi tahmin etme. Şikâyete bağlı hakarette üst sınırı ve geçiş hükmünü incele.
   - Savunmada iddianameyi, duruşma tutanağını ve varsa mütalaayı karşılaştır. CMK m. 226 söz konusuysa bildirimleri, süre talebini ve ara kararı denetle. Gerekmiyorsa ek savunma bölümünü çıkar.
   - HAGB için ilk kararın tarihini, mahkemenin sıfatını ve itiraz edilen işlemi rehberdeki tabloyla karşılaştır. İlk kararı ve sonradan açıklanan veya yeni kurulan hükmü ayır. Karar türü belirsizse kanun yolunu açık soru bırak.
   - Savcılık kararlarında gerekçeyi ve hüküm bölümünü oku. SYOK için KYOK şablonunu aynen kullanma. CMK m. 171/1 kapsamındaki KYOK için m. 173/5 engelini kontrol et. KDAE için önce genel veya özel hükmü belirle. TCK m. 191/2 kapsamında genel erteleme koşullarını uygulama. Müvekkilin sıfatına göre yalnız ilgili bölümü kullan. Şüpheli adına kamu davası açılmasını kendiliğinden isteme. KYOK ve KDAE için tebliğ belgesini, yetkili mercii ve gider riskini kontrol et. Genel itiraz şablonunu uygulama.
   - Belirli bir karara itiraz ile bağımsız tahliye veya yükümlülük değişikliği talebini ayır. İstek belirsizse sor. Yanıt alamazsan ortak olguları taslağa yaz, başvuru yolunu, mercii ve istemi açık soru bırak.
   - Ceza dosyasında kanun yoluna başvururken başvuru hakkını, müvekkilin iradesini, kararın başvuruya açık olup olmadığını ve karar tarihine göre geçiş hükümlerini kontrol et. Tutuklu bizzat başvurduysa beyan veya dilekçenin kayıt tarihini ve tutanağı doğrula. Dilekçenin sunulacağı ve başvuruyu inceleyecek mercileri ayrı ayrı doğrula. Teyit edemediğin hususları baştaki listeye yaz. Temyizde her bozma nedenini ilgili hukuk kuralı ve hükme etkisiyle açıkla. Eksik gerekçenin sonradan sunulabileceğini varsayma.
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

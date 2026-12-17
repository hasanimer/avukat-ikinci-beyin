---
name: yeni-dosya
description: Yeni bir dava veya iş dosyası açar. Kullanıcı "yeni dosya aç", "yeni dava", "yeni iş aldım", "dosya oluştur" dediğinde kullan.
---

# Yeni dosya açma

1. Eksikse kullanıcıdan şunları öğren: müvekkil, müvekkilin dosyadaki sıfatı (davacı, davalı, alacaklı, borçlu vb.), karşı taraf, iş türü, kısa konu, varsa mahkeme ve esas numarası, gizlilik düzeyi (`standart`, `hassas`, `yerel`). Gizlilik düzeyi söylenmediyse `60-buro/buro-profili.md` içindeki varsayılanı kullan; orası da boşsa `standart` yaz ve bunu kullanıcıya bildir.
2. Çıkar çatışması: `cikar-catismasi` iş akışını müvekkil ve karşı taraf için, bütün adımlarıyla uygula (ad çeşitlemeleri, `00-gelen/`, yerel ve etiketli dosya sınırları). Sonuca göre:
   - **Eşleşme yok:** devam et.
   - **Eşleşme var** ya da **belirsiz** (taranamayan tek bir dosya bile varsa sonuç belirsizdir): dosyayı **açmadan dur**. Eşleşmeleri ve taranamayan dosyaları tek tek göster, kullanıcının "yine de aç" anlamına gelen açık onayını bekle. Soramıyorsan dosyayı açma; sonucu bildir ve bitir.
3. `10-dosyalar/` altındaki bu yıla ait en büyük numarayı bul; bir sonrakiyle `YYYY-NNN-kisa-ad` klasörünü oluştur.
4. Dosyanın notlarını şablonlardan yaz: `40-sablonlar/notlar/dosya.md` ile `dosya.md`, `40-sablonlar/notlar/kronoloji.md` ile `kronoloji.md`, `40-sablonlar/notlar/yapilacaklar.md` ile `yapilacaklar.md` (son ikisi ön bilgisizdir). `notlar/`, `belgeler/`, `taslaklar/` klasörlerini oluştur. Kullanıcı masraf avansı aldığını söylediyse `40-sablonlar/notlar/masraflar.md` ile ön bilgisiz `masraflar.md` aç ve yalnızca bildirilen tutarı `masraf` iş akışının kurallarıyla yaz.
   - Bilinmeyen isteğe bağlı alanı boş bırak (`esas_no: ""`, `sonraki_islem_tarihi:`); köşeli parantezli yer tutucuyu notta bırakma, tahmini değer yazma.
   - Taraflar tablosuna müvekkilin sıfatını yaz; bilinmiyorsa `bilinmiyor` yaz ve 9. adımda sor.
   - Ceza işinde `is_turu: ceza` yaz. Özette evreyi, Taraflar tablosunda güncel sıfatı ve müdafi veya vekil bilgisini belirt. Soruşturma numarasını özette kendi adıyla göster. Mahkeme esas numarası yoksa `esas_no` alanını boş bırak.
   - Kullanıcının anlattığı, belgesi olmayan olguyu kronolojiye "avukat beyanı (belge yok)" kaynağıyla işle.
5. `60-buro/is-alma-kontrol-listesi.md` dosyasını `notlar/YYYY-AA-GG-is-alma-kontrol-listesi.md` olarak kopyala; başına `tur: kontrol-listesi`, `dosya_no` ve `tarih` alanlarını taşıyan ön bilgi koy. Yalnızca kullanıcının yapıldığını söylediği ya da bu akışta senin yaptığın maddeleri işaretle; gerisini açık bırak.
6. Müvekkil notu yoksa `20-muvekkiller/` altında `40-sablonlar/notlar/muvekkil.md` şablonuyla aç; varsa dosyayı listesine ekle (`[[klasor-adi/dosya|etiket]]`). `ilk_temas` bilinmiyorsa boş bırak, açılış gününü yazma. Çıkar çatışması taramasının tarihini ve sonucunu (taranamayanlarla birlikte) müvekkil notuna yaz.
7. Süre ve duruşmalar:
   - Kullanıcının bildirdiği duruşmaları `50-takip/durusmalar.md`, süreleri `50-takip/sureler.md` tablosuna işle. Süre uzunluğunu kendin varsayma. Dayanağı sor veya bağlı kaynaktan al. Aday gün hesabında `AGENTS.md` içindeki "Süre kaydı" kurallarını uygula. Her süre kaydı `dogrulanmadi` açılır.
   - Kullanıcı süre bildirmedi ama anlattığı olay (fesih, tebliğ, arabuluculuk başvurusu vb.) süre doğurabilecek türdense sürenin adını, uzunluğunu, maddesini ve son gününü hafızadan yazma. Olay takipsiz kalmasın diye satırı yine aç: İşlem "[olay] sonrası süre: teyit edilecek", Başlangıç kullanıcının söylediği olay ve tarih, Süre ve Son gün boş, Dayanak `[teyit edilecek]`, Doğrulama `dogrulanmadi`, Durum `acik`. `yapilacaklar.md` dosyasına "süre ve dayanağı avukat teyit edecek" maddesi ekle.
8. `50-takip/gunluk.md` dosyasına satır ekle (dosya numarasıyla; müvekkil adı yazma).
9. Kullanıcıya oluşturulan klasörü ve eksik kalan bilgileri bildir. 7. adımda yer tutuculu satır açtıysan bunu en başta, ayrı bir uyarıyla söyle: süre ve dayanağı teyit edilmeden takip başlamış sayılmaz.

Kurallar için depo kökündeki `AGENTS.md` dosyasına uy.

---
name: dosya-kapat
description: Biten bir dosyayı kapatır; açık süre ve işleri kontrol eder, öğrenilenleri anonimleştirip bilgi bölümüne aktarır. Kullanıcı "dosyayı kapat", "dosya bitti", "arşivle", "kapanış yap" dediğinde kullan.
---

# Dosya kapatma

1. Kapanışa engel olan kayıtları topla ve **tek tek** göster:
   - `50-takip/sureler.md` içinde bu dosyaya ait `acik` süreler
   - `50-takip/durusmalar.md` içinde bu dosyaya ait `planli` duruşmalar
   - `yapilacaklar.md` içindeki açık maddeler
   - Kapanıştan önce bitmesi gereken, henüz yapılmamış işler (örneğin kesinleşme şerhinin alınması)

   Dosyanın `masraflar.md` defteri varsa `python3 araclar/masraf.py 10-dosyalar/<dosya>` çalıştır ve bakiyeyi göster. Okunamayan satırı kullanıcıya bildir. Kalan avansın iadesi veya eksik masrafın tahsili engel değildir; kapanış sonrası iş olarak yazılır.

   Harç ve teminat iadesi, tahsilat, belge iadesi gibi kapanıştan sonra da yürüyebilen işler engel değildir; kapanış notunun "Kapanış sonrası işler" bölümüne yazılır.
2. Engel varsa her biri için ne yapılacağını sor; cevap gelmeden hiçbir kaydın durumunu değiştirme.
   - Kullanıcının bu dosya için açıkça "kapat" demesi `kapali` işaretlemesinin onayıdır, ama engelleri kendiliğinden düşürme yetkisi vermez.
   - Süre için seçenekler: `yapildi`, `dustu` (sulh, feragat veya konusuz kalma nedeniyle anlamını yitirdi), açık kalsın. Duruşma için: `yapildi`, `iptal`, planlı kalsın. Yapılacak maddesi için: tamamlandı, düştü (`[x] düştü: neden`), kapanış sonrası işlere taşınsın.
   - Doğrulanmamış aday kayıtları ayrıca belirt: Doğrulama hücresi `dogrulanmadi` olan, özellikle Dayanağı `[teyit edilecek]` ya da son günü boş olan süre satırları ile ajanın akışlarda kendiliğinden eklediği yapılacak maddeleri ("taslağı gözden geçir" gibi). Bunlar kullanıcı onayıyla `dustu` yapılabilir ya da düşülebilir; onaysız yapılmaz.
   - `acik` süre ya da `planli` duruşma kalıyorsa dosyayı kapatma; bunu söyle.
   - Soramıyorsan ya da cevap gelmediyse 3. ve 4. adımları taslak olarak yaz, engelleri kapanış notunun başına koy, hiçbir durum alanına dokunma ve bitir.
3. `60-buro/dosya-kapanis-kontrol-listesi.md` dosyasını `notlar/YYYY-AA-GG-kapanis-kontrol-listesi.md` olarak kopyala; başına `tur: kontrol-listesi`, `dosya_no` ve `tarih` alanlarını taşıyan ön bilgi koy. Yalnızca gerçekten yapılmış maddeleri işaretle.
4. `40-sablonlar/notlar/dosya-kapanis.md` şablonuyla kapanış notu yaz: sonuç, süre, ne işe yaradı, ne yaramadı, kapanış sonrası işler.
5. Öğrenilenleri bilgi bölümüne aktar:
   - Dosyada kullanılan ve doğrulanmış emsallerin notları var mı kontrol et; eksikleri aç.
   - Yeni öğrenilen usul veya uygulama bilgisini ilgili konu sayfasının "Uygulama notları" bölümüne **anonim** olarak ekle.
   - İyi çıkan dilekçeyi, kullanıcı isterse, kişisel verilerden arındırıp `40-sablonlar/` altına şablon olarak kaydet.
6. Engel kalmadıysa ve kullanıcı kapatmayı açıkça istediyse `dosya.md` içinde `durum: kapali` yap ve `kapanis` tarihini ekle; açık bir kapatma talimatı yoksa önce ne yapacağını tek cümleyle söyleyip onay bekle. `60-buro/saklama-ve-imha.md` içinde bu belge türü için saklama süresi yazılıysa `imha_tarihi` alanını ona göre doldur; yazılı değilse alanı ekleme, süreyi hafızadan yazma. Müvekkil notunu güncelle.
7. Klasörü silme, taşıma. Saklama süresi avukatın sorumluluğundadır; `60-buro/` altındaki büro politikasına göre hareket edilir.
8. `50-takip/gunluk.md` dosyasına satır ekle (dosya numarasıyla).

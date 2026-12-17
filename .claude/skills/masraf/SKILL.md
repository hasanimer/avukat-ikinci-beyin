---
name: masraf
description: Dosyanın masraf defterini tutar; alınan avansı, yapılan harcamayı ve iadeyi kaydeder, bakiyeyi hesaplar ve müvekkil hesap dökümü taslağı hazırlar. Kullanıcı "masraf ekle", "avans aldım", "bakiye ne", "masraf dökümü", "hesap dökümü hazırla" veya "avansı azalan dosyalar" dediğinde kullan.
---

# Masraf defteri

Her dosyanın masrafları kendi klasöründeki `masraflar.md` tablosunda tutulur. Tablo ön bilgisizdir ve müvekkil klasöründe kaldığı için Git'e girmez. Biçim `40-sablonlar/notlar/masraflar.md` şablonunun başında yazılıdır.

## Kayıt ekleme

1. Dosyayı numarasıyla bul (`AGENTS.md` içindeki adlandırma kuralı). `dosya.md` ön bilgisinde `gizlilik: yerel` yazıyorsa ve bulut modeliyle çalışıyorsan defteri açma; kullanıcıya neyi yapamadığını söyle ve yerel modelle çalışmasını öner.
2. Defter yoksa `40-sablonlar/notlar/masraflar.md` şablonunu dosya klasörüne `masraflar.md` adıyla kopyala. Ön bilgi bloğunu ve köşeli parantezli örnek satırı sil, başlıktaki numarayı doldur.
3. Her hareket için tabloya bir satır ekle:
   - **Tarih:** `GG.AA.YYYY`. Kullanıcı tarih vermediyse sor; bugünün tarihini kendiliğinden yazma.
   - **Tür:** `avans` (müvekkilden alınan), `masraf` (dosya için harcanan) veya `iade` (müvekkile geri ödenen). Anlatımdan çıkmıyorsa sor.
   - **Açıklama:** Kısa ve müvekkilin anlayacağı biçimde ("Tebligat gideri", "Bilirkişi ücreti avansı"). Kimlik numarası, adres veya iletişim bilgisi yazma.
   - **Tutar:** TL olarak `1.250,50` biçiminde. Tutarı yalnızca kullanıcıdan veya makbuz, dekont gibi bir belgeden al. Harç ya da gider tarifesini hafızadan hesaplama; kullanıcı sorarsa güncel tarifeyi kaynaktan doğrulamasını söyle.
   - **Belge:** Makbuz veya dekont dosyada varsa yolunu yaz (`belgeler/...`), yoksa boş bırak. Belgeyi taşıma veya yeniden adlandırma.
4. Var olan satırı değiştirme. Kullanıcı bir kaydın yanlış olduğunu söylerse düzeltmeyi açıkça istediği satırda yap; satır silmek onay kapısına tabidir. Avukatlık ücretini ve vergiyi bu tabloya yazma; makbuz, stopaj ve KDV için `avukat-vergi` skill'i kuruluysa onu öner.
5. `python3 araclar/masraf.py 10-dosyalar/<dosya>` çalıştır. Alınan avansı, harcamayı, iadeyi ve bakiyeyi bildir. `EKSİK` satırları düzeltilene kadar bakiyeyi kesin gibi sunma. Bakiye eksiye düştüyse bunu en başta söyle.
6. `50-takip/gunluk.md` dosyasına dosya numarasıyla tek satır ekle ("masraf kaydı eklendi"). Tutar ve müvekkil adı yazma.

## Hesap dökümü

1. `python3 araclar/masraf.py 10-dosyalar/<dosya> --dokum` çalıştır. Betik okunamayan satır varsa döküm üretmez; satırları kullanıcıyla düzelt ve yeniden çalıştır.
2. Çıktıyı `taslaklar/YYYY-AA-GG-masraf-dokumu.md` adıyla kaydet. Aynı adda dosya varsa üzerine yazma, adın sonuna kısa bir ek koy.
3. Kullanıcıya taslağın yerini, bakiyeyi ve makbuzla karşılaştırılmamış satırları (Belge hücresi boş olanlar) bildir. Dökümü müvekkile gönderme; gönderme onay kapısına tabidir.

## Toplu kontrol

1. `python3 araclar/masraf.py --tum` defteri olan bütün dosyaları özetler. `60-buro/tercihler.md` içinde bir uyarı eşiği yazılıysa `--esik` ile ver; yazılı değilse eşik uydurma.
2. Eksi bakiyeyi, eşiğin altına düşen avansı ve bakiyesi sıfır olmayan kapalı dosyaları ayrı başlıklarla bildir. Açılmayan yerel ve okunamayan defter sayısını da aktar.

Kurallar için depo kökündeki `AGENTS.md` dosyasına uy.

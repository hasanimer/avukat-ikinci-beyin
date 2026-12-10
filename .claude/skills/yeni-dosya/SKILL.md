---
name: yeni-dosya
description: Yeni bir dava veya iş dosyası açar. Kullanıcı "yeni dosya aç", "yeni dava", "yeni iş aldım", "dosya oluştur" dediğinde kullan.
---

# Yeni dosya açma

1. Eksikse kullanıcıdan şunları öğren: müvekkil, karşı taraf, iş türü, kısa konu, varsa mahkeme ve esas numarası.
2. Çıkar çatışması kontrolü yap: karşı tarafın adını `20-muvekkiller/` ve `10-dosyalar/` içinde ara. Eşleşme varsa dur ve kullanıcıya bildir.
3. `10-dosyalar/` altındaki bu yıla ait en büyük numarayı bul; bir sonrakiyle `YYYY-NNN-kisa-ad` klasörünü oluştur.
4. `40-sablonlar/notlar/dosya.md` şablonundan `dosya.md` yaz. Ayrıca `kronoloji.md`, `yapilacaklar.md` dosyalarını ve `notlar/`, `belgeler/`, `taslaklar/` klasörlerini oluştur.
5. Müvekkil notu yoksa `20-muvekkiller/` altında aç; varsa dosyayı listesine ekle.
6. Kullanıcının bildirdiği duruşma ve süreleri `50-takip/` tablolarına işle. Süre uzunluğunu kendin varsayma; dayanağı sor veya kaynaktan doğrula.
7. `50-takip/gunluk.md` dosyasına satır ekle.
8. Kullanıcıya oluşturulan klasörü ve eksik kalan bilgileri bildir.

Kurallar için depo kökündeki `AGENTS.md` dosyasına uy.

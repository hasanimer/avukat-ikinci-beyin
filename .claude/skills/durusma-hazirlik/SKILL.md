---
name: durusma-hazirlik
description: Yaklaşan duruşmaların hazırlık durumunu gösterir ve tek duruşma için önceki ara kararları, açık süreleri, yapılacakları ve son olayları özetleyip hazırlık notunu doldurmaya yardım eder. Kullanıcı "duruşmaya hazırlan", "duruşma hazırlığı", "yarınki duruşma", "hazırlık notu" veya "hangi duruşmalar hazır değil" dediğinde kullan.
---

# Duruşma hazırlığı

Her duruşmanın hazırlık notu dosyanın `notlar/` klasöründe, `40-sablonlar/notlar/durusma.md` şablonuyla tutulur. Yolu `50-takip/durusmalar.md` tablosunun "Hazırlık notu" hücresindedir; hücre boşsa `notlar/YYYY-AA-GG-durusma.md` aranır.

## Hazırlık durumu

1. `python3 araclar/durusma_hazirlik.py --liste` çalıştır. Kullanıcı başka bir aralık istediyse `--gun` ile ver.
2. Tarihi geçmiş ama hâlâ planlı görünen duruşmaları en başta bildir. Durumlarını kendiliğinden değiştirme.
3. Hazırlık notu olmayan, boş kalan veya dosyası bulunamayan duruşmaları tarih sırasıyla ver. Açılmayan yerel dosya sayısını da aktar.

## Tek duruşma

1. Dosyayı numarasıyla bul. `dosya.md` ön bilgisinde `gizlilik: yerel` yazıyorsa ve bulut modeliyle çalışıyorsan dosyayı açma; kullanıcıya neyi yapamadığını söyle ve yerel modelle çalışmasını öner.
2. `python3 araclar/durusma_hazirlik.py --dosya <numara>` çalıştır. Sıradaki planlı duruşma dışında bir duruşma isteniyorsa `--tarih GG.AA.YYYY` ekle.
3. `ÖNCELİKLİ` bulguları (duruşmadan önce dolan veya geçmiş süreler, son günü geçmiş işler) kullanıcıya ilk iş olarak söyle. Süre kaydını değiştirme; yeni süre gerekiyorsa `sure-kontrol` akışını öner.
4. Özetteki ara kararları ve not edilen işleri dosyadaki belgelerle karşılaştır. Yerine getirildiğini gösteren belge yoksa "belgeyle görülmedi" de; yapıldığını varsayma.

## Hazırlık notu

1. Not yoksa şablonu dosyanın `notlar/` klasörüne `YYYY-AA-GG-durusma.md` adıyla kopyala ve ön bilgide `dosya_no`, `tarih`, `mahkeme` alanlarını tablodan doldur. Celse numarasını bilmiyorsan yer tutucu bırak. Var olan notun üzerine yazma.
2. Özetin son bölümündeki maddeleri notun "Hazırlık" bölümüne taşı. Beklenen işlemi tablodan al. Sunulacak belgeleri ve karşı tarafın muhtemel taleplerini yalnızca dosyadaki belgelere ve kullanıcının söylediklerine dayanarak yaz; kaynağını parantezle göster.
3. Hukuki dayanak, süre uzunluğu veya karar künyesini hafızadan ekleme. Gerekirse `emsal-bul` veya `konu-arastir` akışını öner.
4. Tablodaki "Hazırlık notu" hücresi boşsa yeni notun yolunu yaz. Başka hücreye dokunma.
5. `50-takip/gunluk.md` dosyasına dosya numarasıyla tek satır ekle ("duruşma hazırlık notu hazırlandı"). Müvekkil adı ve karşı taraf adı yazma.
6. Kullanıcıya notun yerini, eksik kalan maddeleri ve doğrulanması gereken kayıtları bildir.

Hazırlık notunu mahkemeye, müvekkile veya karşı tarafa gönderme. Kurallar için depo kökündeki `AGENTS.md` dosyasına uy.

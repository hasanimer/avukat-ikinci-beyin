---
name: haftalik-ozet
description: Haftalık gözden geçirme raporu hazırlar - geçen haftanın işleri, bu haftanın süre ve duruşmaları, tıkanan dosyalar. Kullanıcı "haftalık özet", "hafta planı", "pazartesi raporu", "haftalık gözden geçirme" dediğinde kullan.
---

# Haftalık gözden geçirme

1. `50-takip/gunluk.md` dosyasından son yedi günün işlemlerini oku.
2. `sure-kontrol` iş akışını önümüzdeki 14 gün için çalıştır; okunamayan satır ve tanımsız durum uyarılarını raporun en başına al.
3. Açık dosyaları (`durum: acik`) tara:
   - Bu hafta işlem bekleyenler (`sonraki_islem_tarihi`)
   - 30 gündür hareketsiz olanlar (ölçüt: dosyanın `kronoloji.md` dosyasındaki ve `50-takip/gunluk.md` içindeki son kayıt tarihi; dosyanın diskteki değişiklik tarihi değil)
   - `yapilacaklar.md` içinde son günü geçmiş maddeler
   - Müvekkilden belge bekleyenler
   - Bu hafta duruşması olup hazırlık notu eksik ya da boş olanlar: `python3 araclar/durusma_hazirlik.py --liste --gun 7`
   - Masraf bakiyesi eksiye düşen veya okunamayan satırı olan dosyalar: `python3 araclar/masraf.py --tum` (eşik yalnızca `60-buro/tercihler.md` içinde yazılıysa `--esik` ile verilir; raporda tutarı değil dosya numarasını ve uyarıyı yaz)
4. `00-gelen/` içinde bekleyen öğe sayısını ver.
5. Raporu şu sırayla sun: önce süreler ve duruşmalar, sonra bu hafta yapılacaklar (dosya dosya), sonra tıkananlar, en sonda geçen hafta tamamlananlar.
6. Raporu `50-takip/haftalik/YYYY-Hnn.md` olarak kaydet; `YYYY` ve `nn` ISO 8601 hafta yılı ve hafta numarasıdır (hafta pazartesi başlar, numara iki hanelidir; yıl başında ve sonunda hafta yılı takvim yılından farklı olabilir). Klasör yoksa oluştur; bu klasör depoya alınmaz.

Öncelik sırası önerebilirsin ama hiçbir kaydın durumunu kendiliğinden değiştirme.

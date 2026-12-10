---
name: bakim
description: İkinci beynin sağlık kontrolünü yapar - kopuk bağlantılar, doğrulanmamış emsaller, eskimiş mevzuat notları, gelen kutusunda bekleyenler. Kullanıcı "bakım yap", "depoyu kontrol et", "aylık bakım", "temizlik" dediğinde kullan.
---

# Bakım

Yalnızca rapor üretir; kullanıcı onaylamadan hiçbir notu silmez veya taşımaz.

1. **Gelen:** `00-gelen/` içinde bekleyen öğeleri ve her biri için önerilen yeri listele.
2. **Kopuk bağlantılar:** `[[...]]` bağlantılarından hedefi bulunmayanları listele.
3. **Sahipsiz emsaller:** `30-bilgi/emsal/` altında hiçbir konu sayfasından veya dosyadan bağlanmayan notlar.
4. **Doğrulanmamış kayıtlar:** `dogrulama: dogrulanmadi` olan emsal notları ve süre satırları.
5. **Eskimiş mevzuat:** `kontrol_tarihi` bir yıldan eski olan veya boş bırakılmış mevzuat notları.
6. **Gizlilik taraması:** `30-bilgi/` ve `40-sablonlar/` altında müvekkil adı (bkz. `20-muvekkiller/`), 11 haneli kimlik numarası veya telefon numarası geçen yerler.
7. **Dosyalar:** `durum: acik` olup 60 gündür değişmemiş dosyalar; `durum: kapali` olup açık süresi kalanlar.
8. **Şablon sürümü:** `.sablon.json` içinde kaynak tanımlıysa `python3 araclar/guncelle.py kontrol` çalıştır ve yeni sürüm olup olmadığını bildir; uygulama.
9. Raporu başlık başlık sun; her başlıkta önerdiğin düzeltmeyi yaz ve hangilerini uygulayacağını sor.
10. `50-takip/gunluk.md` dosyasına bakım satırı ekle.

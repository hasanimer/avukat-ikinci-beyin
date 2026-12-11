---
name: bakim
description: İkinci beynin sağlık kontrolünü yapar - kopuk bağlantılar, doğrulanmamış emsaller, eskimiş mevzuat notları, gelen kutusunda bekleyenler. Kullanıcı "bakım yap", "depoyu kontrol et", "aylık bakım", "temizlik" dediğinde kullan.
---

# Bakım

Yalnızca rapor üretir; kullanıcı onaylamadan hiçbir notu silmez, taşımaz, hiçbir kaydın durumunu değiştirmez. Gizlilik sınırları burada da geçerlidir: bulut modeliyle çalışıyorsan `yerel` dosyaların içeriğini açma.

1. **Otomatik denetim:** `python3 araclar/denetle.py` çalıştır; hataları ve uyarıları raporun başına al (okunamayan satır ve tanımsız durum en üstte). Betiğin yakaladıklarını (eksik alan, kopuk bağlantı, dizinde olmayan not, kimlik ve telefon numarası, takip tablolarındaki müvekkil adı) aşağıdaki adımlarda yeniden elle arama.
2. **Gelen:** `00-gelen/` içinde bekleyen öğeleri adlarıyla ve her biri için önerilen yeri listele; içeriklerini açma (`gelen-isle` akışının işidir).
3. **Sahipsiz emsaller:** `30-bilgi/emsal/` altında hiçbir konu sayfasından veya dosyadan bağlanmayan notlar.
4. **Doğrulanmamış kayıtlar:** `dogrulama: dogrulanmadi` olan emsal notları ve Doğrulama hücresi `dogrulandi` ile başlamayan açık süre satırları.
5. **Eskimiş mevzuat:** `kontrol_tarihi` bir yıldan eski olan veya boş bırakılmış mevzuat notları.
   - **Eskimiş kaynak adresleri:** Denetimin "kaynak adresleri 30 günden uzun süredir kontrol edilmedi" dediği konu notlarındaki adresleri aç (önce `trafilatura`, boş dönerse tarayıcı). Açılmayan, taşınmış ya da listesi eski görünen adresi raporla; kullanıcı onaylarsa notu düzelt ve `kaynak_kontrolu` alanına bugünün tarihini yaz. Adresleri açmadan tarihi yenileme.
6. **Gizlilik taraması:** Anonim kalması gereken yerlerde müvekkil adı geçiyor mu bak: `30-bilgi/`, `40-sablonlar/`, `60-buro/` (büro profilindeki avukat ve büro adı hariç) ve `50-takip/`. Adları `20-muvekkiller/` notlarının ön bilgisindeki `ad` alanından al ve her birini `python3 araclar/ara.py "<ad>" --klasor <klasör>` ile ara. Bulduğun yeri dosya yolu ve satır numarasıyla bildir; adı rapora yazma.
7. **Dosyalar:** `durum: acik` olup 60 gündür hareketsiz dosyalar (ölçüt: `kronoloji.md` ve `50-takip/gunluk.md` içindeki son kayıt tarihi); `durum: kapali` olup `acik` süresi ya da `planli` duruşması kalanlar.
8. **Şablon sürümü:** `.sablon.json` içinde kaynak tanımlı değilse bu adımı atla. Tanımlıysa kullanıcıya sor; isterse `python3 araclar/guncelle.py kontrol` çalıştır (kaynağı ağdan indirir) ve yeni sürüm olup olmadığını bildir. Uygulama; o iş `guncelle` akışınındır.
9. Raporu başlık başlık sun; her başlıkta önerdiğin düzeltmeyi yaz ve hangilerini uygulayacağını sor. Raporu `50-takip/haftalik/bakim-YYYY-AA-GG.md` olarak kaydet (klasör yoksa oluştur; bu klasör depoya alınmaz). Raporda müvekkil adı yerine dosya numarası kullan.
10. `50-takip/gunluk.md` dosyasına bakım satırı ekle.

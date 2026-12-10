---
name: kurulum
description: Şablonu büroya uyarlar - büro profilini sorularla doldurur, kaynak bağlantısını ve yedeklemeyi kontrol eder, örnek dosyaları kaldırır. Kullanıcı "kurulum yap", "depoyu kur", "ikinci beynimi kur", "ilk kurulum", "beni tanı" dediğinde veya büro profili boşken kullan.
---

# İlk kurulum

Kısa tut: soruları tek tek değil, en çok dörder dörder sor. Cevaplanmayanı boş bırak, sonra doldurulabilir.

1. **Durumu kontrol et.** `60-buro/buro-profili.md` dolu mu, `_ornek-` dosyaları duruyor mu, depo git altında mı ve uzak adresi herkese açık mı (bilinemiyorsa sor).
2. **Büro profili.** Avukat veya büro adı, baro ve sicil, iletişim bilgileri, çalışma alanları, sık çalışılan mahkemeler, ekip. Cevapları `60-buro/buro-profili.md` dosyasına yaz.
3. **Hukuk kaynağı.** Bu oturumda içtihat ve mevzuat araması yapabilen bir araç bağlı mı bak. Bağlıysa adını profile yaz ve bilinen bir maddeyi getirerek sına. Bağlı değilse `docs/kaynak-baglama.md` dosyasını göster; kaynak olmadan emsallerin `dogrulanmadi` kalacağını söyle.
4. **Gizlilik.** Varsayılan gizlilik düzeyini sor. Deponun herkese açık mı özel mi olduğunu netleştir:
   - Herkese açıksa müvekkil klasörleri depo dışında kalır (varsayılan `.gitignore`); takip tablolarına ad yerine dosya numarası yazılacağını hatırlat.
   - Özelse ve kullanıcı dosyalarını da sürümlemek istiyorsa `.gitignore` içindeki ilgili bölümü kaldırmayı öner; kullanıcı onaylarsa yap.
5. **Yedekleme.** Müvekkil klasörlerinin git ile yedeklenmediğini açıkça söyle. `docs/yedekleme.md` dosyasındaki yollardan hangisini kullanacağını sor ve profile yaz.
6. **Yapay zekâ politikası.** `60-buro/yapay-zeka-kullanim-politikasi.md` iskeletindeki araç tablosunu kullanıcının söylediği araçlarla doldur; bilmediğin koşulları (veri saklama, eğitimde kullanım) uydurma, boş bırak ve kullanıcının sağlayıcıdan kontrol etmesini söyle.
7. **Örnekleri kaldır.** Kullanıcı onaylarsa `_ornek-` ile başlayan dosya ve klasörleri, takip tablolarındaki "(örnek)" satırlarını ve `30-bilgi/dizin.md` içindeki örnek satırları sil. Onay olmadan silme.
8. **Sına.** `python3 araclar/denetle.py` çalıştır ve sonucu bildir.
9. **Bitir.** `50-takip/gunluk.md` ve `50-takip/son-oturum.md` dosyalarına kurulum kaydı yaz. Kullanıcıya ilk gerçek iş için `/yeni-dosya` komutunu öner.

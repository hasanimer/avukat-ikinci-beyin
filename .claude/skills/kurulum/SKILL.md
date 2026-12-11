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
   - Her durumda: `50-takip/` dosyaları git'te izlenir; oraya müvekkil adı değil dosya numarası yazılır ve denetim betiği bunu tarar. Bunu kullanıcıya söyle.
   - Herkese açıksa müvekkil klasörleri depo dışında kalır (varsayılan `.gitignore`).
   - Özelse ve kullanıcı dosyalarını da sürümlemek istiyorsa `.gitignore` içindeki ilgili bölümü kaldırmayı öner; kullanıcı onaylarsa yap.
5. **Yedekleme.** Müvekkil klasörlerinin git ile yedeklenmediğini açıkça söyle. `docs/yedekleme.md` dosyasındaki yollardan hangisini kullanacağını sor ve profile yaz.
6. **Yapay zekâ politikası.** `60-buro/yapay-zeka-kullanim-politikasi.md` iskeletindeki araç tablosunu kullanıcının söylediği araçlarla doldur; bilmediğin koşulları (veri saklama, eğitimde kullanım) uydurma, boş bırak ve kullanıcının sağlayıcıdan kontrol etmesini söyle.
7. **Yazım kılavuzu.** `.claude/skills/yazim-kilavuzu/references/14-dizin.tsv` yoksa TDK metinleri henüz indirilmemiştir. Kullanıcıya şunu söyle: betik TDK, Resmî Gazete, Dil Derneği ve Marmara Üniversitesi sitelerinden yaklaşık 4 MB içerik indirir, bu içerik depoya girmez. Onay verirse `python3 .claude/skills/yazim-kilavuzu/scripts/kur.py` çalıştır (yalnızca TDK için `--yalniz-tdk`). Onay vermezse geç; skill yalnızca hızlı kontrol listesiyle çalışır.
8. **İsteğe bağlı kaynaklar.** `docs/ek-kaynaklar.md` içindeki beş eklentiyi (karar derlemeleri, avukat vergi, kira hukuku ve KVKK standart sözleşme alan paketleri, UDF önizleme) tek cümleyle tanıt ve kurmak isteyip istemediğini sor. İsterse kurulum komutunu göster; indirme ve kurulumu kullanıcı onayıyla yap. İstemezse geç.
9. **Güncelleme kaynağı.** `.sablon.json` içindeki `kaynak` alanı boşsa şablon deposunun https adresini sor; kullanıcı verirse alana yaz, vermezse boş bırak. Adresi tahmin etme.
10. **Örnekleri kaldır.** Neleri sileceğini listele ve onay al; onay olmadan silme. Kapsam:
   - `_ornek-` ile başlayan dosya ve klasörler (`10-dosyalar/`, `20-muvekkiller/`, `30-bilgi/` altında)
   - `50-takip/sureler.md`, `50-takip/durusmalar.md` ve `50-takip/gunluk.md` tablolarındaki "(örnek)" satırları
   - `30-bilgi/dizin.md` içindeki `_ornek-` satırları
   - `50-takip/son-oturum.md` içindeki "(örnek)" kartı ve `50-takip/acik-konular.md` içindeki "(örnek)" başlıklı konu
   - Kalanlar: `60-buro/tercihler.md` içindeki "(örnek)" ve "(buraya)" satırları yer tutucudur, silinmez. Boşalan klasörlerdeki `.gitkeep` dosyalarına ve README dosyalarına dokunma.
11. **Sına.** `python3 araclar/denetle.py` çalıştır ve sonucu bildir.
12. **Bitir.** `50-takip/gunluk.md` ve `50-takip/son-oturum.md` dosyalarına kurulum kaydı yaz. Kullanıcıya ilk gerçek iş için `/yeni-dosya` komutunu öner.

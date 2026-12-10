---
name: emsal-kaydet
description: Bir kararı künyesini doğrulayarak emsal notu olarak kaydeder ve ilgili konu sayfasına bağlar. Kullanıcı "emsal kaydet", "bu kararı kaydet", "emsal ara ve kaydet", bir karar künyesi veya karar metni verdiğinde kullan.
---

# Emsal kaydetme

1. Kararın kaynağını belirle:
   - Kullanıcı metni verdiyse onu kullan.
   - Yalnızca künye veya konu verdiyse, bağlı bir hukuk kaynağı aracıyla (içtihat arama MCP'si vb.) kararı getir.
   - Hiçbir kaynak yoksa karar uydurma; kullanıcıya metni veya bağlantıyı sor.
2. Künyeyi (mahkeme, daire, esas, karar, tarih) kaynak metinle karşılaştır. Doğrulandıysa `dogrulama: dogrulandi` ve bugünün tarihini yaz; doğrulanamadıysa `dogrulanmadi` bırak ve nedenini notta belirt.
3. `30-bilgi/emsal/` altında aynı karar için not var mı bak; varsa yenisini açma, olanı güncelle.
4. `40-sablonlar/notlar/emsal.md` şablonuyla notu yaz. Alıntı bölümüne yalnızca kaynak metinden birebir kopyalanan cümleler girer. Taraf adlarını yazma.
5. İlgili konu sayfasının emsal tablosuna satır ekle; konu sayfası yoksa `40-sablonlar/notlar/konu.md` şablonuyla oluştur.
6. `50-takip/gunluk.md` dosyasına satır ekle.
7. Kullanıcıya notun yolunu, doğrulama durumunu ve kararın leh/aleyh yönünü tek paragrafta bildir.

Kurallar için depo kökündeki `AGENTS.md` dosyasına uy.

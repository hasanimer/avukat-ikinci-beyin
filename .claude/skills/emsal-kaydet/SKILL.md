---
name: emsal-kaydet
description: Bir kararı künyesini doğrulayarak emsal notu olarak kaydeder ve ilgili konu sayfasına bağlar. Açıkça kayıt veya güncelleme istendiğinde kullan. Arama da istenmişse önce emsal-bul ile adayları incele. Yalnızca arama ve künye kontrolü için emsal-bul kullan.
---

# Emsal kaydetme

Ölçüt `AGENTS.md` içindedir ("Bir emsal ne zaman doğrulandı sayılır"). Aşağıdaki adımlar onu uygular.

1. Elindeki metni ve kaynağını belirle; hangisi varsa ona göre ilerle:
   - **Kaynaktan tam metin:** Kullanıcı künye veya konu verdiyse bağlı bir hukuk kaynağı aracıyla (içtihat arama MCP'si vb.) kararın tam metnini getir.
   - **Kullanıcının verdiği metin** (yapıştırma veya `00-gelen/`): metni kullan, ama tek başına doğrulama sayma. Kaynak aracı bağlıysa aynı kararı oradan da getir ve karşılaştır.
   - **Derleme alıntısı:** `derleme` alanını doldur, künyeyi derlemede yazdığı gibi aktar. Kaynak aracı bağlıysa kararı resmî kaynakta ara.
   - **Hiçbir metin yok** (yalnızca künye veya kullanıcının beyanı) ve künye kaynakta bulunamıyor ya da kaynak bağlı değil: **not açma**. Bulunamadığını söyle, kullanıcıdan metni veya bağlantıyı iste ve `50-takip/acik-konular.md` dosyasına kaydet. Kullanıcının karar hakkındaki beyanını ("lehimize") nota yazma.
2. Kaynakta aradığın künye **çelişen** bir sonuç verdiyse (başka konulu bir karara çıkıyor ya da elindeki alıntı o kararın metninde yok) not açma: çelişkiyi kullanıcıya bildir ve `50-takip/acik-konular.md` dosyasına yaz. Bu, derleme alıntısı ve kullanıcının verdiği metin için de geçerlidir. Kaynak hiç aranamadıysa (araç bağlı değil) ya da arama sonuçsuz kaldıysa elindeki metinle `dogrulanmadi` not açılır.
3. Doğrulama durumunu yaz:
   - Tam metni **bu oturumda** kaynak aracından veya resmî siteden aldıysan ve künye alanları (mahkeme, daire, esas, karar, tarih) metinle tutuyorsa `dogrulama: dogrulandi`, `dogrulama_tarihi` bugün, `kaynak` alanına araç ile belge kimliği ya da bağlantı.
   - Tam metindeki künye ile kaynağın üst verisi (arama listesi, künye doğrulama sonucu) birbirini tutmuyorsa `dogrulanmadi` bırak; ön bilgiye tam metindeki değeri yaz, iki değeri de "Eksikler" bölümünde belirt ve kullanıcıya bildir.
   - Yalnızca kullanıcının verdiği metin varsa `dogrulanmadi` bırak; `kaynak` alanına "kullanıcının verdiği metin, <tarih>" yaz.
   - Elinde yalnızca özet, derleme alıntısı veya başka bir karardaki atıf varsa `dogrulanmadi` bırak ve nedenini "Eksikler" bölümünde belirt.
   - Kullanıcı "ben kontrol ettim" derse de `dogrulandi` yazma; beyanı `kaynak` alanına tarihiyle not et. Bu, onayla aşılmaz.
4. `30-bilgi/emsal/` altında aynı karar için not var mı bak; varsa yenisini açma, olanı güncelle.
5. `40-sablonlar/notlar/emsal.md` şablonuyla notu yaz:
   - Kaynakta bulunmayan esas numarası, karar numarası veya tarih için alana `bilinmiyor` yaz; tahmin etme, köşeli parantezli yer tutucuyu bırakma. Dosya adında da bilinmeyen parça yerine `bilinmiyor` ve kısa konu kullan (örnek: `yargitay-3hd-bilinmiyor-kira-tespiti.md`).
   - Alıntı bölümüne yalnızca kaynak metinden birebir kopyalanan cümleler girer. Taraf adlarını yazma.
   - `yon` alanına kararın kimin lehine sonuçlandığını yaz; ilke bir tarafa, sonuç diğerine yarıyorsa `karma` yaz ve "Değerlendirme" bölümünde ayır. Kararı başka olaylardan ayıran olguyu da "Değerlendirme" bölümüne yaz.
   - Kaydetmeden önce "Olay" ve "Sonuç" bölümlerindeki sayı, süre ve tarihleri "Alıntı" bölümüyle ve kaynak metinle karşılaştır; tutmayan özeti düzelt, kaynak metnin kendi içindeki tutarsızlığını "Eksikler" bölümüne yaz.
6. `30-bilgi/dizin.md` dosyasına satır ekle. İlgili konu sayfasının emsal tablosuna satır ekle; konu sayfası yoksa `40-sablonlar/notlar/konu.md` şablonuyla oluştur.
7. `50-takip/gunluk.md` dosyasına satır ekle.
8. Kullanıcıya notun yolunu, doğrulama durumunu ve kararın leh/aleyh yönünü tek paragrafta bildir.

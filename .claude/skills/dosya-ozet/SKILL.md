---
name: dosya-ozet
description: Bir dosyanın güncel durumunu özetler; istenirse müvekkile gönderilecek bilgilendirme taslağı hazırlar. Kullanıcı "dosya özeti", "bu dosya ne durumda", "müvekkile bilgi ver", "durum raporu" dediğinde kullan.
---

# Dosya özeti

1. Önce `dosya.md` ön bilgisindeki `gizlilik` alanına bak. `yerel` ise ve bulut modeliyle çalışıyorsan yalnızca ön bilgiyi ve `50-takip/` satırlarını kullan; başka hiçbir dosyayı açma, özeti bununla sınırla ve neyi okuyamadığını söyle.
2. Dosyanın `dosya.md`, `kronoloji.md`, `yapilacaklar.md`, son üç notu ve `50-takip/` tablolarındaki satırlarını oku.
3. İç kullanım için özet ver:
   - Durum: tek cümle
   - Son gelişme ve tarihi
   - Sıradaki işlem, tarihi ve sorumlusu
   - Açık süreler ve duruşmalar (doğrulanmamış süreyi kesin tarih gibi sunma)
   - Bekleyen belgeler ve yapılacaklar
   - Riskler ve açık sorular
4. Kullanıcı müvekkil bilgilendirmesi isterse `40-sablonlar/notlar/muvekkil-bilgilendirme.md` şablonuyla, hukuk dili kullanmadan bir taslak yaz. Bu da bir taslaktır; `dilekce-taslak` akışının ortak kuralları geçerlidir:
   - Önce `60-buro/tercihler.md` ve `60-buro/buro-profili.md` dosyalarını oku; hitap ve imza buradan gelir.
   - Yazıdaki her olgu `kronoloji.md` veya `dosya.md` içindeki bir satıra dayanır. Kayıtta olmayan ayrıntıyı (işlemi kimin yaptığı, tarih, tutar) kesin ifadeyle yazma; `[köşeli parantez]` yer tutucusuyla bırak ve baştaki "Açık sorular" listesine ekle.
   - Sonuç garantisi veya olasılık yüzdesi verme. Doğrulanmamış süreyi kesin tarih gibi yazma. Karar atfı yalnızca kullanıcı isterse konur.
   - `taslaklar/YYYY-AA-GG-muvekkil-bilgilendirme.md` olarak kaydet; en başa `dilekce-taslak` akışındaki TASLAK bloğunu koy (Doğrulanmayanlar, Açık sorular, Zayıf noktalar, Süre).
   - Kaydetmeden önce `yazim-kilavuzu` skill'iyle son okumadan geçir.
   - `yapilacaklar.md` dosyasına "taslağı gözden geçir" maddesi ekle; `50-takip/gunluk.md` dosyasına satır yaz.
   - Taslağı gönderme; göndermek avukatın işidir.
5. Özet sırasında `dosya.md` ile kronoloji arasında çelişki görürsen düzeltme; kullanıcıya bildir.

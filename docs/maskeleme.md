# Maskeleme

Müvekkil belgesini bir yapay zekâ aracına vermeden önce içindeki kişisel verileri etiketlerle değiştirmek, sır saklama yükümlülüğünüzü ve KVKK'yı gözetmenin en doğrudan yoludur. Bu sayfa belirli bir araca bağlı değildir; hangi maskeleme aracını kullanırsanız kullanın kasadaki düzeni ve ajanın uyacağı kuralları anlatır.

## Akış

1. **Yerelde maskeleyin.** Belgeyi bilgisayarınızda, çevrimdışı çalışan bir araçla maskeleyin. Ad, kimlik numarası, telefon, adres, IBAN gibi veriler `[KİŞİ_1]`, `[TC_1]`, `[ADRES_1]` gibi etiketlere dönüşür; aynı kişi belge boyunca aynı etiketi alır.
2. **Raporu okuyun.** Araç neyi maskelediğini raporlar. Maskeleme otomatik bir tahmindir; gözden kaçan bir ad veya dolaylı bir tanımlayıcı ("tek ortaklı şirketin müdürü") kalabilir. Maskeli metni ajana vermeden önce siz kontrol edin.
3. **Maskeli kopyayla çalışın.** Ajan maskeli belgeyi okur, özetler, taslak yazar. Çıktıda etiketler aynen kalır.
4. **Yerelde geri doldurun.** Ajanın ürettiği taslaktaki etiketleri, anahtar dosyasıyla, yine kendi bilgisayarınızda asıl bilgilere çevirin.

## Kasada nerede durur

| Ne | Nerede |
|---|---|
| Asıl belge | Dosyanın `belgeler/` klasörü (değiştirilmez) |
| Maskeli kopya | Dosyanın `belgeler/maskeli/` klasörü |
| Maskeleme raporu | Maskeli kopyanın yanında |
| **Anahtar dosyası** | **Kasanın dışında.** Eşitlenen bir bulut klasöründe de olmamalı |

Anahtar dosyası maskelenen bilgilerin asıllarını içerir. Kasanın içinde durursa ajan onu okuyabilir ve maskelemenin anlamı kalmaz; bulut klasöründe durursa asıl veriler yine dışarı çıkar. Depo iki önlem içerir: `.gitignore` `anahtar.json` dosyalarını ve `maskeli_anahtar/` klasörlerini depo dışında tutar, `araclar/denetle.py` kasanın içinde böyle bir dosya bulursa **hata** verir.

## Hangi dosyada maskeli çalışılır

`dosya.md` ön bilgisindeki `gizlilik` alanıyla birlikte düşünün (bkz. `docs/gizlilik-duzeyleri.md`):

| Düzey | Öneri |
|---|---|
| `standart` | Maskeleme sizin takdirinizde; maskeli kopya koyduysanız bulut modeliyle çalışan ajan onu okur, aslı gerekiyorsa önce sorar |
| `hassas` | Bulut modeliyle çalışırken ajan asıl belgeyi değil maskeli kopyayı okur; toplu aramalar asıl belgeleri hiç açmaz |
| `yerel` | Belgeler bulut modeline hiç verilmez; maskeli kopya da verilmez |

## Ajanın uyacağı kurallar

Bunlar `AGENTS.md` içinde de yazılıdır:

- Düzey ne olursa olsun, bulut modeliyle çalışırken maskeli kopyası bulunan belgenin aslını değil kopyasını okur.
- Anahtar dosyasını açmaz, aramaz, yerini sormaz.
- Etiketlerin arkasındaki kişiyi başka belgelerden, internetten veya bağlamdan tahmin ederek **yeniden tanımlamaya çalışmaz**.
- Etiketleri çıktıda aynen korur; `[KİŞİ_1]` yerine uydurma bir ad yazmaz, etiketin numarasını değiştirmez.
- Maskeli bir belgede açık kalmış bir kişisel veri görürse onu çıktıya taşımaz ve kullanıcıya hangi satırda olduğunu bildirir.
- Geri doldurmayı kendisi yapmaz; bu iş anahtar dosyasını gerektirir ve avukatındır.

Ek bir teknik önlem olarak, Claude Code kullanıyorsanız anahtarın bulunduğu klasörü okuma izninden çıkarabilirsiniz (`.claude/settings.local.json`; sözdizimini kullandığınız sürümün belgelerinden doğrulayın):

```json
{ "permissions": { "deny": ["Read(~/maskeleme-anahtarlari/**)"] } }
```

## Maskelemenin sınırı

- Maskeleme anonimleştirme değildir: anahtar durdukça veri geri getirilebilir, yani hâlâ kişisel veridir.
- Olay örgüsünün kendisi kişiyi tanıtabilir. Küçük bir ilçede tek bir olay, adlar silinse de bellidir.
- Maskeli metin dava stratejisini ve müvekkil sırrını hâlâ içerir. Maskeleme kişisel veri riskini azaltır, sır saklama yükümlülüğünü ortadan kaldırmaz.
- Mahkeme künyesi, esas numarası ve hâkim adı gibi bilgileri maskeleyip maskelememek aracınızın ayarına ve işin gereğine bağlıdır; künye maskelenirse ajan o belgeden süre ve dosya eşleştirmesi yapamaz.

## Araç seçerken

- Belgeyi ve anahtarı hiçbir sunucuya göndermeden, çevrimdışı çalışıyor mu?
- Yazmadan önce önizleme ve rapor veriyor mu?
- Aynı kişiye tutarlı etiket veriyor ve Türkçe ekleri koruyor mu (`[KİŞİ_1]'in`)?
- Geri doldurma yapabiliyor mu?
- Anahtarı bulut klasörüne yazmayı engelliyor mu?
- Kullandığınız dosya türlerini (DOCX, PDF, UDF) okuyor mu?

# Avukat İkinci Beyni

Türk avukatlar için hazır bir "ikinci beyin" şablonu: dosyalarınız, emsal ve mevzuat notlarınız, dilekçe şablonlarınız ve süreleriniz tek bir klasörde, düz Markdown dosyaları olarak durur. Bir yapay zekâ ajanı (Claude Code, Codex, Cursor vb.) bu klasörü okuyup sizin kurallarınıza göre düzenler; Obsidian ile de açıp gezebilirsiniz.

Hiçbir veri özel bir biçime kilitlenmez. Araç değişse de notlarınız sizde kalır.

## Ne işe yarar?

- **Dosya ve müvekkil düzeni:** Her iş için aynı yapıda klasör: özet, kronoloji, yapılacaklar, görüşme ve duruşma notları, belgeler, taslaklar.
- **Emsal ve mevzuat notları:** Her karar ve madde için künyesi doğrulanmış tek bir not; bunları birleştiren konu sayfaları.
- **Dilekçe ve sözleşme şablonları:** Dava, cevap, istinaf, ihtarname ve temel sözleşme iskeletleri.
- **Süre ve duruşma takibi:** Dayanağı ve doğrulama tarihi yazılı süre tablosu, duruşma listesi.

## Kurulum

1. GitHub'da **Use this template** ile kendi hesabınızda **özel (private)** bir kopya oluşturun.
2. Kopyayı bilgisayarınıza indirin.
3. Klasörü ajanınızla açın. Claude Code `CLAUDE.md` üzerinden, diğer ajanlar doğrudan `AGENTS.md` üzerinden kuralları okur.
4. İsterseniz aynı klasörü Obsidian'da kasa (vault) olarak açın.
5. Emsal ve mevzuat araması için ajanınıza bir hukuk kaynağı bağlayın (örneğin bir içtihat/mevzuat MCP sunucusu). Kaynak bağlı değilse ajan künyeleri doğrulayamaz ve notları `dogrulanmadi` olarak işaretler.

## Günlük kullanım

Ajanınıza düz Türkçe yazmanız yeterli:

- "Yeni dosya aç: Ayşe Yılmaz, kiracıya karşı tahliye davası."
- "Gelen klasöründeki tebligatı 2026-014 dosyasına işle, süre başlıyorsa kaydet."
- "Kira tespitinde beş yıllık süre konusunda emsal ara ve kaydet."
- "2026-014 için cevap dilekçesi taslağı hazırla."
- "Bu hafta dolacak sürelerim neler?"

Claude Code kullananlar için aynı işlerin hazır komutları `.claude/skills/` altındadır: `/yeni-dosya`, `/emsal-kaydet`, `/sure-kontrol`, `/bakim`.

## Klasör yapısı

```
00-gelen/         Sınıflandırılmamış notlar ve belgeler
10-dosyalar/      Her dava/iş için bir klasör
20-muvekkiller/   Müvekkil notları
30-bilgi/         emsal/  mevzuat/  konular/
40-sablonlar/     notlar/  dilekceler/  sozlesmeler/
50-takip/         sureler.md  durusmalar.md  gunluk.md
AGENTS.md         Ajanın uyacağı kurallar
```

`_ornek-` ile başlayan dosya ve klasörler kurgusal örneklerdir; yapıyı gördükten sonra silebilirsiniz.

## Gizlilik

- Varsayılan `.gitignore`, müvekkil verisinin bulunduğu klasörleri (`00-gelen/`, `10-dosyalar/`, `20-muvekkiller/`) depoya **almaz**. Böylece şablonu geliştirip herkese açık paylaşsanız bile dosyalarınız dışarı çıkmaz.
- `50-takip/` tabloları depoya dâhildir. Herkese açık bir kopyada bu tablolara gerçek müvekkil adı yazmayın; dosya numarası kullanın.
- Dosyalarınızı da sürümlemek isterseniz bunu yalnızca **özel** bir depoda, `.gitignore` içindeki ilgili bölümü silerek yapın.
- Bir yapay zekâ ajanı kullandığınızda okuduğu metinler ilgili sağlayıcının sunucularına gider. Sır saklama yükümlülüğünüz ve KVKK bakımından hangi veriyi hangi araca vereceğinize siz karar verirsiniz; sağlayıcınızın veri saklama ve eğitimde kullanma koşullarını kontrol edin, gerekiyorsa belgeleri anonimleştirin.

## Sorumluluk

Bu depo bir çalışma düzenidir, hukuki görüş değildir. Şablonlar iskelet niteliğindedir; madde atıfları, süreler ve karar künyeleri her kullanımda güncel kaynaktan doğrulanmalıdır. Ajanın ürettiği her metin taslaktır ve sorumluluğu onu kullanan avukattadır.

## Katkı

Şablon, not yapısı ve iş akışı önerileri için konu (issue) veya değişiklik isteği (pull request) açabilirsiniz. Katkılarda gerçek kişi ve dosya bilgisi bulunmamalıdır.

## Lisans

MIT

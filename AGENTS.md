# Avukat İkinci Beyni: Çalışma Kuralları

Bu dosya, bu depoda çalışan her yapay zekâ ajanının (Claude Code, Codex, Cursor, Gemini CLI vb.) uyacağı kuralları içerir. Depo, bir Türk avukatının dosyalarını, hukuki bilgisini, şablonlarını ve sürelerini düz Markdown dosyalarında tutar.

## Temel ilkeler

1. **Uydurma yok.** Karar künyesi (daire, esas, karar, tarih), madde numarası, süre veya alıntı asla hafızadan yazılmaz. Ya kullanıcının verdiği metinden ya da bir kaynak aracından (Legaluga, De Jure, mevzuat.gov.tr, UYAP Emsal vb.) alınır. Doğrulanamayan bilgi `dogrulama: dogrulanmadi` olarak işaretlenir ve metinde açıkça belirtilir.
2. **Ham kaynak değişmez.** `belgeler/` klasörlerindeki dosyalar (tebligat, karar, sözleşme, yazışma) yalnızca okunur; düzeltilmez, yeniden adlandırılmaz, silinmez. Özet ve yorum ayrı notlara yazılır.
3. **Süre avukatın sorumluluğundadır.** Ajan süre hesaplayabilir, ama her süre kaydı dayanak maddeyi, başlangıç olayını ve doğrulama tarihini taşır. Doğrulanmamış bir süre kesinmiş gibi sunulmaz.
4. **Gizlilik.** Müvekkil verisi yalnızca `00-gelen/`, `10-dosyalar/`, `20-muvekkiller/` ve `50-takip/` altında durur. `30-bilgi/` ve `40-sablonlar/` altına müvekkil adı, TC kimlik no, adres veya dosyayı tanıtacak ayrıntı yazılmaz; oradaki notlar anonimdir.
5. **Taslak, nihai metin değildir.** Ajanın yazdığı her dilekçe ve sözleşme `taslaklar/` altına `taslak` durumuyla kaydedilir. Avukat okuyup onaylamadan hiçbir şey gönderilmez, dosyalanmaz.

## Klasör yapısı

| Klasör | İçerik |
|---|---|
| `00-gelen/` | Henüz sınıflandırılmamış her şey: hızlı notlar, taranmış belgeler, bağlantılar |
| `10-dosyalar/` | Her dava veya iş için bir klasör |
| `20-muvekkiller/` | Her müvekkil için bir not |
| `30-bilgi/emsal/` | Karar notları (her karar bir dosya) |
| `30-bilgi/mevzuat/` | Madde ve mevzuat notları |
| `30-bilgi/konular/` | Konu sayfaları: bir hukuki meselede emsal ve mevzuatı birleştiren özetler |
| `40-sablonlar/` | Not, dilekçe ve sözleşme şablonları |
| `50-takip/` | Süreler, duruşmalar ve işlem günlüğü |

## Adlandırma

- Dosya klasörü: `YYYY-NNN-kisa-ad` (örnek: `2026-014-kira-tahliye`). `NNN` o yılın sıra numarasıdır.
- Tarihli not: `YYYY-AA-GG-konu.md` (örnek: `2026-03-12-durusma.md`).
- Emsal notu: `mahkeme-daire-esasyili-esasno-e-kararyili-kararno-k.md` (örnek: `yargitay-3hd-2023-1234-e-2024-567-k.md`).
- Dosya ve klasör adlarında küçük harf, tire ve Türkçe karakter içermeyen yazım kullanılır. Metnin içinde Türkçe karakterler ve TDK yazım kuralları geçerlidir.
- Notlar arası bağlantılar `[[not-adi]]` biçiminde yazılır.

## Ön bilgi (frontmatter)

Her notun başında YAML ön bilgisi bulunur. Alan adları sabittir; şablonlar `40-sablonlar/notlar/` altındadır.

- Dosya: `tur: dosya`, `dosya_no`, `durum` (`acik`, `beklemede`, `kapali`), `is_turu`, `mahkeme`, `esas_no`, `muvekkil`, `karsi_taraf`, `acilis`, `sonraki_islem`, `sonraki_islem_tarihi`
- Emsal: `tur: emsal`, `mahkeme`, `daire`, `esas_no`, `karar_no`, `karar_tarihi`, `konu`, `kaynak`, `dogrulama` (`dogrulandi`, `dogrulanmadi`), `dogrulama_tarihi`
- Mevzuat: `tur: mevzuat`, `kanun`, `kanun_no`, `madde`, `kaynak`, `kontrol_tarihi`
- Konu: `tur: konu`, `alan`, `guncelleme`

## İş akışları

### Yeni dosya açma
1. `10-dosyalar/` altında sıradaki numarayla klasör aç; `40-sablonlar/notlar/dosya.md` şablonundan `dosya.md` oluştur.
2. `kronoloji.md`, `yapilacaklar.md`, `notlar/`, `belgeler/`, `taslaklar/` alt yapısını kur.
3. Müvekkil notu yoksa `20-muvekkiller/` altında oluştur ve dosyayı bağla.
4. Bilinen süre ve duruşmaları `50-takip/` tablolarına ekle.
5. `50-takip/gunluk.md` dosyasına bir satır yaz.

### Belge işleme
1. Belgeyi ilgili dosyanın `belgeler/` klasörüne koy (adını değiştirme).
2. Belgeden çıkan olayları tarihleriyle `kronoloji.md` dosyasına, her satırda kaynak belgeyi göstererek ekle.
3. Belge bir süre başlatıyorsa (tebliğ, karar, ihtar) `50-takip/sureler.md` dosyasına kayıt aç ve kullanıcıyı uyar.

### Emsal kaydetme
1. Kararı bir kaynak aracından getir veya kullanıcının verdiği metni kullan.
2. Künyeyi doğrula; doğrulanamıyorsa `dogrulama: dogrulanmadi` yaz.
3. `40-sablonlar/notlar/emsal.md` şablonuyla notu oluştur: olay özeti, hukuki mesele, sonuç, birebir alıntı (kaynak metinden), kendi değerlendirmen.
4. İlgili konu sayfasına bağlantı ekle; konu sayfası yoksa oluştur.

### Dilekçe veya sözleşme taslağı
1. Dosyanın `dosya.md`, `kronoloji.md` ve ilgili konu sayfalarını oku.
2. `40-sablonlar/` altındaki uygun şablonu temel al.
3. Atıf yapılan her karar ve madde `30-bilgi/` altında doğrulanmış bir nota dayanmalıdır; dayanmıyorsa önce o notu oluştur.
4. Taslağı `taslaklar/YYYY-AA-GG-belge-adi.md` olarak kaydet; doğrulanmamış her noktayı taslağın başında listele.

### Süre kontrolü
`50-takip/sureler.md` ve `durusmalar.md` dosyalarını oku; bugüne göre geçmiş, 3 gün içinde ve 14 gün içinde dolacak kayıtları ayrı ayrı bildir. Doğrulanmamış kayıtları ayrıca listele.

### Bakım
Ayda bir: bağlantısı kopuk notları, hiçbir yerden bağlanmayan emsal notlarını, `dogrulanmadi` durumundaki kayıtları, `kontrol_tarihi` bir yıldan eski mevzuat notlarını ve `00-gelen/` içinde bekleyenleri raporla. Kullanıcı onaylamadan hiçbir notu silme.

## Yazım

Türkçe metinlerde TDK yazım kuralları uygulanır. Dilekçelerde mahkeme ve kurum adları resmî yazılışlarıyla, tarihler `12.03.2026` biçiminde, karar künyeleri `Yargıtay 3. HD, E. 2023/1234, K. 2024/567, T. 12.03.2024` biçiminde yazılır.

---
name: sure-kontrol
description: Süreleri ve duruşmaları raporlar, aday son gün hesaplar ve istek üzerine yerel takvim dosyası üretir. Kullanıcı "sürelerim", "bu hafta ne var", "süre hesapla", "takvime aktar", "ics oluştur" veya "ajanda" dediğinde kullan.
---

# Süre ve duruşma kontrolü

Yalnızca hesap veya takvim dosyası istendiyse ilgili işlemi yap. Tam rapor için aşağıdaki kontrol adımlarına geç.

## Aday gün hesabı ve takvim

- Tek hesap için başlangıç ve uzunluğu kullanıcıdan veya kaynaktan al. `AGENTS.md` içindeki "Süre kaydı" kurallarına uy. `python3 araclar/sure_hesapla.py <tarih> <sayı> <birim>` ile çıkan aday tarihi, tatil işaretini ve varsa koşullu ilk iş gününü ayrı belirt.
- Son günü boş kayıtları görmek için `python3 araclar/sure_hesapla.py --tablo` çalıştır. Kayıt da istendiyse ilgili satırı ve dayanağı yeniden kontrol et. `python3 araclar/sure_hesapla.py --kaydet <satır>` yalnızca o satırın aday son gününü ve yöntemini yazar. `--ilk-is-gunu` seçeneğini ancak kuralın uygulanacağı açıkken kullan. Hesaplanamayanları nedenleriyle bildir.
- Takvim istenirse kayıt işlemlerinden sonra `python3 araclar/takvim.py` çalıştır. Dosya zaten varsa `--cikti` ile yeni bir ad seç. Dosyanın yerini, etkinlik ve aday sayılarını, varsa uyarıları bildir. Boş sonuçta dosya oluştuğunu söyleme. Aktarım tek seferliktir. Takvim uygulamasına yükleme yapma. Ayrıntılar `docs/sure-ve-takvim.md` içindedir.

## Kontrol raporu

1. `50-takip/sureler.md` ve `50-takip/durusmalar.md` dosyalarını oku. Bugünün tarihini esas al. Biçim kuralları o dosyaların başındadır: durum değerleri büyük/küçük harf ve Türkçe harf farkı gözetmeden karşılaştırılır (`açık` = `acik`, `planlı` = `planli`).
2. Önce izlenemeyen satırları ayrı başlıkla, en üstte bildir; bunları sessizce atlama:
   - Hücre sayısı başlıkla tutmayan (okunamayan) satırlar
   - Durumu tanımsız olan satırlar (süre: `acik`, `yapildi`, `kacti`, `dustu`; duruşma: `planli`, `yapildi`, `ertelendi`, `iptal` dışındaki her değer)
   - Son günü dolu ama tarih olarak okunamayan açık süreler
3. Durumu `acik` olan süreleri son güne göre grupla:
   - **Geçmiş:** son günü geçmiş olanlar (en üstte, ayrı başlıkla). Doğrulanmış olanı "süre geçmiş", doğrulanmamış olanı "doğrulanmamış aday son gün geçmiş; avukat teyit etmeli" diye ayır.
   - **3 gün içinde**
   - **14 gün içinde**
   - **Daha sonra** (yalnızca sayısını ver)
4. Önümüzdeki 14 gün içindeki `planli` duruşmaları tarih sırasıyla listele; hazırlık notu olmayanları belirt. Tarihi geçmiş `planli` duruşmaları ayrıca bildir. Hazırlık notu durumunu `python3 araclar/durusma_hazirlik.py --liste` ile al; notu eksik duruşma için `durusma-hazirlik` iş akışını öner.
   - Kullanıcı isterse ya da duruşma 3 gün içindeyse, mahkemenin izinli/mazeretli hakim listesinde olup olmadığına bak: kaynaklar ve okuma yolu `30-bilgi/konular/izinli-hakim-listeleri.md` notundadır. Bulguyu kaynağı ve listenin tarihiyle ver; duruşma kaydını bu listeye göre değiştirme. Not yoksa ya da mahkemenin adliyesi için notta kaynak yoksa "bu adliye için kaynak bilinmiyor" de; adres tahmin etme.
5. `Doğrulama` hücresi `dogrulandi` sözcüğüyle başlamayan veya `Son gün` hücresi boş olan her açık kaydı ayrı bir başlık altında listele. Bunları kesin tarih gibi sunma. Dayanağı `[teyit edilecek]` olan satırlar için "süre ve dayanağı avukat teyit edecek" de.
6. Açık dosyalardan (`durum: acik`) `sonraki_islem_tarihi` geçmiş olanları bildir.
7. Hiçbir kaydın durumunu kendiliğinden değiştirme (`yapildi`, `kacti`, `dustu`, `iptal`); kullanıcı o kayıt için açıkça söylerse güncelle. Geçmiş bir süreyi, satırı sen açmış olsan bile, `kacti` ya da `dustu` yapıp raporu temizleme.

Dosya hücresinde "(örnek)" yazan satırlar şablonla gelen yer tutuculardır: gruplara katma, sonda tek cümleyle an ve `kurulum` iş akışını öner.

Kullanıcı yeni bir süre eklemek ya da var olanı güncellemek isterse `AGENTS.md` içindeki "Süre kaydı" kurallarını uygula:

- Dayanak maddeyi veya ara kararı iste. Sürenin adını, uzunluğunu ve başlangıç olayını hafızadan söyleme ve yazma: bağlı bir mevzuat kaynağı varsa oradan al, yoksa "kaynak bağlı değil, uzunluğu söyleyemem" de.
- Kullanıcı süre doğurabilecek bir olay anlattıysa satırı yine de aç: Süre ve Son gün boş, Dayanak `[teyit edilecek]`, Doğrulama `dogrulanmadi`; `yapilacaklar.md` dosyasına "süre ve dayanağı avukat teyit edecek" maddesi ekle ve kullanıcıyı açıkça uyar.
- Aday son günü, hesap yöntemini ve var olan satırın güncellenmesini o başlıktaki biçimle yaz. Kayıt her zaman `dogrulanmadi` açılır.

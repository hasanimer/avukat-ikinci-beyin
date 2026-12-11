# Süreler

Her süre tek satırdır ve sekiz hücre taşır. Hücre sayısı başlıkla tutmayan satır okunamaz: denetim bunu hata sayar ve oturum başı özeti en üstte uyarır, çünkü o satırdaki süre izlenmez. Hücre içinde dikey çizgi gerekiyorsa `\|` yazın.

- **Dosya:** Dosya numarası (`2026-014`). Bu tablo git'te izlenir; müvekkil adı yazılmaz.
- **İşlem:** Yapılacak iş. Sürenin adı ezberden yazılmaz; belgede ya da dayanakta geçtiği gibi yazılır.
- **Başlangıç:** Süreyi başlatan olay ve tarihi (tebliğ, tefhim, öğrenme). Belge veya avukat göstermiyorsa `[teyit edilecek]`.
- **Süre:** Uzunluk. Ezberden yazılmaz; belgeden, ara karardan veya güncel mevzuattan alınır. Bilinmiyorsa boş kalır.
- **Son gün:** Hücre tarihle başlar; `GG.AA.YYYY` yazın (`G.A.YYYY`, `GG/AA/YYYY` ve `YYYY-AA-GG` de okunur). Tarihten sonra parantezle not düşülebilir: `21.12.2026 (aday; tatil etkisi kontrol edilmedi)`. Hücrede başka tarih yazılmaz. Hesaplanmadıysa boş kalır; boş olmayan ama tarih olarak okunamayan değer denetimde uyarı verir. Doğrulanana kadar her son gün adaydır; tatile denk gelme ve adli tatil etkisi ayrıca kontrol edilir.
- **Dayanak:** Madde, ara karar veya belge. Boş bırakılamaz; henüz teyit edilmediyse `[teyit edilecek]` yazılır.
- **Doğrulama:** `dogrulandi` ya da `dogrulanmadi` sözcüğüyle **başlar**; boş bırakılamaz. Ardından parantez içinde kimin, hangi tarihte, hangi kaynaktan kontrol ettiği ya da son günün nasıl hesaplandığı yazılır. Örnekler: `dogrulandi (Av. A.B., 08.12.2026, UYAP)`, `dogrulanmadi (hesap: elle, başlangıç + ara karardaki süre)`. `dogrulandi` ile başlamayan her değer doğrulanmamış sayılır. Ajan açtığı ve değiştirdiği kaydı her zaman `dogrulanmadi` yapar; `dogrulandi` yapmak avukatın işidir.
- **Durum:** `acik`, `yapildi`, `kacti`, `dustu`. `dustu`: sulh, feragat, konusuz kalma gibi nedenlerle süre anlamını yitirdi. Karşılaştırmada büyük/küçük harf, Türkçe harf (`açık` = `acik`), baştaki ve sondaki boşluk ile ters tırnak fark etmez; bu dört değerin dışındaki her şey "tanımsız durum" hatasıdır. Durumu `acik` dışına çekmek avukatın onayını ister.

**Süre henüz bilinmiyorsa:** Avukat süre bildirmeden süre doğurabilecek bir olay (fesih, tebliğ, arabuluculuk başvurusu vb.) anlattığında olay takipsiz kalmasın diye satır yine açılır: Süre ve Son gün boş, Dayanak `[teyit edilecek]`, Doğrulama `dogrulanmadi`. Denetim bu satırı uyarı olarak gösterir.

**Geçmiş son gün:** Doğrulanmış (`dogrulandi`) açık sürenin son günü geçtiyse denetim hata verir. Doğrulanmamış aday son gün geçtiyse uyarı verir ("doğrulanmamış aday son gün geçmiş; avukat teyit etmeli").

| Dosya | İşlem | Başlangıç | Süre | Son gün | Dayanak | Doğrulama | Durum |
|---|---|---|---|---|---|---|---|
| 2026-001 (örnek) | Tanık listesinin sunulması | 12.03.2026, ara karar tefhimi | [ara karardaki süre] | [hesaplanacak] | [gg.aa.yyyy tarihli ara karar] | dogrulanmadi | acik |

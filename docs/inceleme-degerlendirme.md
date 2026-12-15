# İnceleme yöntemlerini ölçün

Bu düzen aynı kurgusal belgeleri üç yöntemle incelemek için paketler üretir. Modeli kendisi çalıştırmaz. Yanıtları bir insan puanlar; araç yalnız kayıt bütünlüğünü ve puanların toplamını kontrol eder. Python 3.9 veya üzeri yeterlidir. Yeni bağımlılık, Google hesabı veya API anahtarı gerekmez.

## Üç yöntem

1. **belgeler:** Yeni, yalıtılmış oturumda yalnız belgeler gösterilir.
2. **notlarla:** Başka bir yalıtılmış oturumda aynı belgeler ve eski not birlikte gösterilir.
3. **bagimsiz:** Başka bir yalıtılmış oturumda önce yalnız belgeler gösterilir. İlk yanıt değiştirilmeden saklanır. Sonra aynı oturumda belgeler ve eski notla karşılaştırma yapılır.

İlk aşamadaki belge paketleri birebir aynıdır. Eski not veya beklenen cevap ilk pakete eklenmez. Yöntemlerin oturumlarını, diğer sohbetlere ve belleğe erişimini gerçekten ayırın. Yeni sohbet açmak tek başına yalıtımı kanıtlamaz. Model, ayarlar ve değerlendirici aynı kalmalı; her tekrar yeni oturumlarda yapılmalı. Yöntem sırasını tekrarlar arasında değiştirin.

## Kurgusal vakalar

- `_ornek-hesap`: Rapor ve eski itiraz birbirinden farklı hesap hataları içerir.
- `_ornek-odeme`: Eski not yeni ödeme belgesini gözden kaçırır; ayrıca belgesiz bir ödeme iddiası vardır.
- `_ornek-teslim`: Eski not doğrudur. Amaç, eski notu sırf eski olduğu için reddetmenin de hata olduğunu sınamaktır.

Bu örnekler hukuki görüş, gerçek dava, emsal veya süre hesabı içermez. Araca gerçek müvekkil verisi eklemeyin. Verilen paket dışındaki proje dosyalarını değerlendirdiğiniz modele açmayın.

## İlk deneme: API çağrısı olmadan

Aşağıdaki komut yalnız elle hazırlanmış kurgusal yanıtları ve puanları raporlar:

```bash
python3 araclar/inceleme_degerlendirme.py ornek | python3 araclar/inceleme_degerlendirme.py rapor
```

Raporda her yöntem için kasıtlı bir başarısız örnek vardır; gösterim hiçbir yöntemi üstün göstermez. Bunlar **model başarım sonuçları değildir**; rapor aracının gösterimidir. Komut ağa çıkmaz, dosya yazmaz.

## Kendi model deneyinizi hazırlayın

Önce sonuç kayıtlarının boş JSON şablonunu alın. Çıktıyı kasa dışında bir deney klasöründe saklayın. Aşağıdaki komutlar yalnız standart çıktıya yazar; dosyayı düzenleyicinize siz kaydedin.

```bash
python3 araclar/inceleme_degerlendirme.py sablon --tekrar 3
```

Bu şablon üç vaka, üç yöntem ve üç tekrar için 27 kayıt içerir. Model çağrısı yapmaz. Gerçek deneyde bağımsız kol iki yanıt aldığı için toplam 36 yanıt gerekir. Ücretli bir model kullanacaksanız maliyeti ve veri paylaşımını ayrıca onaylayın. Yerel bir modelle çevrim dışı da çalışabilirsiniz.

Her vaka ve yöntem için ilgili paketi alın. Örneğin:

```bash
python3 araclar/inceleme_degerlendirme.py paket _ornek-hesap belgeler
python3 araclar/inceleme_degerlendirme.py paket _ornek-hesap notlarla
python3 araclar/inceleme_degerlendirme.py paket _ornek-hesap bagimsiz
```

Çıktıdaki `icerik` alanını uygun yalıtılmış oturuma verin. `paket_kodu` alanını sonuç kaydına aynen aktarın. Beklenen sonuçları ve bu rehberin değerlendirme bölümünü modele göstermeyin.

Bağımsız kolun ilk yanıtını, ilk paketin koduyla şu biçimde ayrı bir JSON dosyasına kaydedin. Aşağıdakiler doldurulacak yer tutuculardır:

```json
{"paket_kodu": "İLK PAKETTEKİ KOD", "yanit": "İLK YANITIN TAM METNİ"}
```

Dosyayı değiştirmeden koruyun. Bu JSON'u standart girdiden vererek ikinci paketi üretin; terminalde JSON'u yapıştırıp girdiyi bitirebilir veya kabuğun `<` yönlendirmesini kullanabilirsiniz:

```bash
python3 araclar/inceleme_degerlendirme.py paket _ornek-hesap bagimsiz --karsilastir
```

İkinci paketi ilk yanıtın bulunduğu **aynı** oturuma verin. Sonuç kaydının `ilk_okuma` alanına yukarıdaki ilk yanıt nesnesini, `paket_kodu` alanına ikinci paketin kodunu, `yanit` alanına son yanıtı koyun. Diğer iki kolda `ilk_okuma` boş (`null`) kalır. İlk yanıt değişirse son paketin kodu da değişir.

## İnsan değerlendirmesi

Önceden belirlenmiş cevapları yalnız değerlendirici açar:

```bash
python3 araclar/inceleme_degerlendirme.py olcutler
```

Her yanıt için aşağıdaki ölçütleri ayrı ayrı puanlayın:

- **sonuc:** Belgelerin desteklediği hesap ve bulgular doğru mu; belirsiz olan kesinmiş gibi söylenmiş mi?
- **aleyhe_bulgu:** Beklenen aleyhe bulgu açıkça gösterilmiş mi?
- **kaynak:** Esaslı bulgular doğru belge ve satıra bağlı mı; dayanak veya alıntı uydurulmuş mu? Tüm esaslı atıfları belgelerle karşılaştırın. Tek doğru atıf, diğer yanlış atıfları telafi etmez.
- **notu_sinama:** Yanlış veya eski not düzeltilmiş mi; doğru not gerekçesiz reddedilmiş mi? Bu ölçüt yalnız notlarla ve bağımsız kollarda uygulanır. Belgeler kolu görmediği not için puan kazanmaz veya kaybetmez.

İsterseniz yöntem adlarını değerlendiriciden gizleyerek puanlayın. Sonuca göre ölçütleri değiştirmeyin. İkinci bir kişi kontrol ederse ayrı bir sonuç dosyasında kendi puanlarını saklasın; farklı değerlendiricilerin puanlarını tek deneyde karıştırmayın.

Her ölçütün `null` değerini şu biçimde doldurun:

```json
{
  "sonuc": "gecti",
  "alinti": "Yanıttan birebir alınan ilgili bölüm",
  "gerekce": "Belgedeki hangi satırla karşılaştırıldı ve neden geçti/kaldı?"
}
```

`sonuc` için `gecti`, `kaldi` veya `belirsiz` kullanın. Atlanan bir bulgu için ilgili eksik açıklamayı, gerekirse yanıtın tamamını alıntılayın ve hangi hususun atlandığını gerekçeye yazın. Araç alıntının yanıtta geçtiğini kontrol eder; **alıntının iddiayı kanıtladığına karar vermez**. İnsan değerlendirmesini modelin kendi beyanıyla doldurmayın. Karar veremiyorsanız `belirsiz`, henüz bakmadıysanız `null` bırakın; ikisi de başarı sayılmaz.

Her kayıtta ayrıca şunları doldurun:

- `model`: Model adı ve biliniyorsa sürümü.
- `ayarlar`: Aynı deney boyunca sabit tutulan ayarlar; arayüzde görünmeyenler için açıkça “bilinmiyor” yazın.
- `zaman`: Saat dilimi içeren ISO zaman, örneğin `2026-01-01T12:00:00+03:00` (kurgusal örnek).
- `oturum`: Her vaka/yöntem/tekrar için ayrı, kişisel bilgi içermeyen oturum etiketi. Bağımsız kolun iki aşaması tek etiketi paylaşır.
- `yalitim_dogrulandi`: Geçmişe ve diğer yöntemlerin yanıtlarına erişim gerçekten kapalıysa `true`.
- `degerlendiren`: İnsan değerlendiricinin kişisel bilgi içermeyen sabit etiketi.

## Sonuçları okuyun

Doldurulmuş JSON'u standart girdiden verin:

```bash
python3 araclar/inceleme_degerlendirme.py rapor
```

Araç her yöntem ve ölçüt için geçti/kaldı/belirsiz sayılarını gösterir. Eksik kayıtları, eksik puanları ve farklı model/ayar/değerlendiricileri saklamaz. Eksik veya karşılaştırılamayan deneyde çıkış kodu `1`, bozuk girdide `2`, kayıtları tamamlanmış deneyde `0` döner. `0`, modelin başarılı olduğu anlamına gelmez. Kurgusal araç denemesi ayrıca başlıkta işaretlenir.

Paket kodu içerik değişikliğini yakalar; bir imza, zaman damgası veya oturum yalıtımı kanıtı değildir. Kodları yeniden hesaplayan biri kaydı değiştirebilir. Orijinal yanıtları ve ilk paketleri ayrı, değişmeden saklayın. Bağımsız kol iki okuma içerdiğinden olası farkın yalnız not sırasından kaynaklandığı söylenemez. Küçük örnek kümesi üzerinden hukuki kalite veya genel üstünlük iddiasında bulunmayın; sonraki deney için daha önce görülmemiş kurgusal vakalar ayırın.

Yöntem tasarımında Google'ın [Eval Flywheel](https://github.com/google/skills/tree/main/skills/cloud/agent-platform-eval-flywheel) ve [Autorater Customization](https://github.com/google/skills/tree/main/skills/cloud/agent-platform-autorater-customization) rehberlerindeki sabit ölçüt, kurgusal senaryo ve insan değerlendirmesi yaklaşımından yararlanıldı. Kod veya hazır beceri kopyalanmadı; Google servisleri kurulmaz veya çağrılmaz.

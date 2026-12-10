# İsteğe bağlı kaynaklar ve beceriler

Aşağıdakiler şablonun parçası değildir; ayrı depolarda durur ve ayrı güncellenir. Kurarsanız ajan onları tanır ve kullanır. Kurmazsanız şablon eksiksiz çalışmaya devam eder.

Hiçbiri bu depoya **kopyalanmaz**: biri başkasına ait içerik barındırır, biri her yıl değişen rakamlar içerir, biri tek bir hukuk alanına özgü büyük bir karar havuzu taşır. Kopya hem hak sorunu doğurur hem eskir hem de o alanda çalışmayan avukata yük olur.

## 1. Karar derlemeleri

**Ne:** Av. Hakan Dimdik'in hazırlayıp paylaştığı 75 emsal karar derlemesinin Markdown çevirisi: yaklaşık 233 bin karar alıntısı, konu başlıklarına göre tasnifli, ajanlar için arama betiği ve dizinlerle. Depo: https://github.com/hasanimer/karar-derlemeleri

**Ne işe yarar:** Bir hukuki meselede hangi kararların bulunduğunu ve hangi başlık altında toplandığını hızla görmek. İçtihat araması için bir başlangıç noktasıdır, son nokta değildir.

**Kurulum (birini seçin):**

- Claude Code eklentisi olarak (arşivi GitHub'dan okur, depo güncellendikçe güncellenir):
  ```
  /plugin install karar-derlemeleri --marketplace hasanimer/karar-derlemeleri
  ```
- Yerel kopya olarak (yaklaşık 450 MB; çevrimdışı ve hızlı arama için). Kasanın **yanına** klonlayın, içine değil:
  ```bash
  git clone https://github.com/hasanimer/karar-derlemeleri.git ../karar-derlemeleri
  ```

**Bu depodaki kurallar** (`AGENTS.md` içinde de yazılıdır):

1. Derlemedeki metinler kararın tamamı değil, derleyenin seçtiği **alıntılardır**. Künyelerin çoğunda esas numarası ve tarih yoktur. Ajan eksik bilgiyi tamamlamaz, künyeyi düzeltmez.
2. Derlemeden gelen bir karar için açılan emsal notu `dogrulama: dogrulanmadi` olarak kalır. Karar, tam metniyle resmî bir kaynaktan (Yargıtay, Danıştay, AYM karar arama; UYAP Emsal) doğrulanmadan dilekçeye giremez.
3. Kararın güncelliği derlemeden anlaşılamaz. Derlemeler belirli bir tarihte indirilmiştir; sonraki içtihat ve kanun değişiklikleri orada yoktur.
4. Derlemeden yararlanılan her notta derleyen anılır. Emsal notunun `derleme` alanına şu biçimde yazılır: `Av. Hakan Dimdik, "<derlemenin adı>", X (@hakandimdik), 2026`.
5. Konu başlıkları derleyenin tasnifidir, mahkemenin cümlesi değildir; başlık karardan alıntı gibi aktarılmaz.
6. Derleme deposunun kendi `AGENTS.md` dosyasındaki kurallar o depoda arama yaparken ayrıca geçerlidir.

**Haklar:** Derleme içeriğinin hakları derleyene aittir; o deponun MIT lisansı yalnızca dönüştürme betiklerini kapsar. Derleme metinlerini bu şablona veya herkese açık başka bir depoya kopyalamayın. Kendi kasanızdaki emsal notuna kısa alıntı almak ve kaynağı göstermek ayrı bir şeydir.

## 2. Avukat vergi

**Ne:** Serbest çalışan avukatın **kendi** vergi işleri için bir Claude Code skill'i: serbest meslek makbuzu (brüt-net, KDV, stopaj, tevkifat), vekâlet ücreti ve Avukatlık Asgari Ücret Tarifesi hesapları, CMK ve adli yardım ücretleri, geçici vergi ve yıllık beyan, giderler. GİB rehberine, özelgelere ve güncel tarifeye dayanır; hesap betikleri içerir. Depo: https://github.com/hasanimer/avukat-vergi-skill

**Ne işe yarar:** Müvekkil notundaki ücret ve masraf tablosunu doldururken makbuz tutarını hesaplamak, karşı taraf vekâlet ücretini tarifeden bulmak, dönem sonu vergisini görmek.

**Kurulum:**

```bash
git clone https://github.com/hasanimer/avukat-vergi-skill.git ~/.claude/skills/avukat-vergi
```

Skill'i kişisel klasörünüze kurun, bu deponun içine değil; böylece `git pull` ile güncel kalır ve bütün projelerinizde çalışır.

**Bu depodaki kurallar:**

1. Skill kurulu değilse ajan vergi, stopaj, KDV veya tarife tutarını **hafızadan hesaplamaz**; kurulmasını önerir ya da kaynağı sorar.
2. Oranlar, sınırlar ve tarife her yıl değişir. Ajan hangi yılın parametresini kullandığını söyler; skill'in güncellik tarihi eskiyse bunu belirtir.
3. Skill avukatın kendi vergisi içindir. Müvekkilin vergi uyuşmazlığı bir dosya işidir ve içtihat ile mevzuat araştırmasıyla yürütülür.
4. Çıktı bir hesap yardımıdır; beyan ve belge düzeni konusunda son söz mali müşavirinizdedir.

## 3. Alan paketi: kira hukuku

**Ne:** Konut ve çatılı işyeri kiraları için bir araştırma ve taslak skill'i: kira tespiti, yüzde 25 sınırı, uyarlama, tahliye yolları, kira alacağı, depozito, kefalet. İçinde yaklaşık 1.700 kararın tam metni, TBK'nın ilgili hükümleri, süre ve hesap betikleri, tahliye ve ihtarname iskeletleri bulunur. Depo: https://github.com/hasanimer/kira-hukuku-skill

**Ne işe yarar:** Kira dosyalarında `/konu-arastir` ve `/dilekce-taslak` akışlarını o alana özgü karar havuzu ve kontrol listeleriyle besler. Kira işi almıyorsanız kurmanıza gerek yoktur.

**Kurulum:**

```bash
git clone https://github.com/hasanimer/kira-hukuku-skill.git ~/.claude/skills/kira-tespit-asistani
```

Kurulumdan sonra skill'in kendi README dosyasındaki doğrulama adımını çalıştırın.

**Bu depodaki kurallar:**

1. Skill'in bulduğu kararlar kasaya `emsal-kaydet` akışıyla girer; kasanın doğrulama kuralı aynen geçerlidir. Skill'in "doğrulanmış" demesi, kararın bugün de güncel olduğu anlamına gelmez.
2. Skill'in süre hesapları takvim **adayıdır**. `50-takip/sureler.md` dosyasına dayanağıyla yazılır ve avukat tebligat tarihini, tatilleri ve arabuluculuk etkisini kontrol edene kadar `dogrulanmadi` kalır.
3. Skill'in ürettiği dilekçe ve ihtarname de taslaktır; dosyanın `taslaklar/` klasörüne kaydedilir ve yazım denetiminden geçer.
4. Skill'in karar havuzu bu şablonun `30-bilgi/` klasörüne toplu aktarılmaz; yalnızca dosyada kullanılan kararlar not olur.

Başka hukuk alanları için benzer paketler çıkarsa aynı kurallarla bağlanır.

## Başka bir kaynak eklemek

Kendi içtihat veritabanınızı, büro arşivinizi veya başka bir beceriyi aynı biçimde bağlayabilirsiniz: buraya bir bölüm ekleyin, `AGENTS.md` içindeki "İsteğe bağlı kaynaklar" bölümüne doğrulama kuralını yazın. Ölçüt değişmez: kaynak ne olursa olsun, dilekçeye giren her karar ve madde resmî kaynaktan doğrulanır.

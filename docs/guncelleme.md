# Şablonu güncelleme

Şablonun yeni sürümü çıktığında kendi kopyanıza alabilirsiniz. Güncelleme **onayınızla** uygulanır; hiçbir şey kendiliğinden indirilip kurulmaz.

## Kurulum (bir kez)

`.sablon.json` dosyasındaki `kaynak` alanına şablonu aldığınız deponun https adresini yazın:

```json
{ "kaynak": "https://github.com/KULLANICI/DEPO.git", "dal": "main" }
```

- `kaynak` yalnızca `https://` adresi ya da bilgisayarınızdaki bir klasör (tam yol veya `~/...`) olabilir. Adrese kullanıcı adı, parola veya erişim anahtarı yazmayın.
- `dal` harf veya rakamla başlar; yalnızca harf, rakam, nokta, alt çizgi, tire ve eğik çizgi içerebilir.
- `kaynak` boşsa güncelleme denetlenmez: betik "Kaynak adresi tanımlı değil" der ve 2 koduyla çıkar. Bu bir hata değildir.

## Kullanım

Ajanınıza "şablonu güncelle" deyin (Claude Code'da `/guncelle`) ya da elle:

```bash
python3 araclar/guncelle.py kontrol
```

```bash
python3 araclar/guncelle.py uygula --onay
```

`kontrol` kaynağı geçici bir klasöre alır ve neyin değişeceğini gösterir. Git, kaynak çalışma kopyasını açarken yerel içerik filtrelerini çalıştırmaz. Betik yalnızca `.sablon-durum.json` dosyasını yazar. Bu dosyada kaynak commit kimliği ile gösterilen işlemlerin ve ilgili yerel dosyaların özeti durur.

`uygula` yalnızca **son kontrolde gösterileni** uygular. Kaynak ya da sizin dosyalarınız kontrolden sonra değiştiyse "Kaynak kontrolden sonra değişti; önce kontrol çalıştırın" diyerek durur ve hiçbir dosyayı değiştirmez. Bitince yazdığı her dosyayı adıyla listeler.

Çıkış kodları: 0 = tamam, 1 = hata veya uygulanmadı, 2 = kaynak adresi tanımlı değil.

## Neye dokunur, neye dokunmaz

| Güncellenir | Asla dokunulmaz |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `README.md`, `CONTRIBUTING.md`, `LICENSE`, `SURUM-NOTLARI.md`, `VERSION`, `ana-sayfa.md` | `00-gelen/`, `10-dosyalar/`, `20-muvekkiller/` |
| `.claude/skills/` (komutlar) | `30-bilgi/` altındaki notlarınız ve `30-bilgi/dizin.md` |
| `araclar/`, `testler/`, `.claude/settings.json`, `.github/` | `50-takip/` tabloları |
| `.gitignore`, `.gitattributes` | `60-buro/buro-profili.md`, `tercihler.md`, politikalar |
| `docs/`, `40-sablonlar/` | `.sablon.json`, `.claude/settings.local.json` |
| Klasör README'leri ve `60-buro/` altındaki iki kontrol listesi | Ayrı kurduğunuz eklentiler ve yazım kılavuzunun kurulumla inen kaynak metinleri |
| `30-bilgi/mevzuat/kanun-baglantilari.md` (şablonla gelen başvuru tablosu; sizin notunuz değildir) | |

`.claude/settings.json` şablonla birlikte güncellenir. Kendi erişim kurallarınızı `.claude/settings.local.json` dosyasına yazın; ona dokunulmaz.

## Sizin değişiklikleriniz

Betik her dosyanın son eşitlemedeki hâlini `.sablon-manifest.json` içinde tutar ve üç duruma göre davranır:

- **Siz değiştirmediniz, kaynak değişti:** Dosya güncellenir; eski hâli `.sablon-yedek/` altına kopyalanır.
- **Siz değiştirdiniz, kaynak değişmedi:** Dokunulmaz.
- **İkisi de değişti:** Sizin dosyanıza dokunulmaz; kaynaktaki yeni hâl yanına `dosya.yeni` olarak konur. Karşılaştırıp birleştirin, sonra `.yeni` dosyasını silin.

Sildiğiniz bir şablon dosyası geri eklenmez. Kaynakta kaldırılan bir dosya sizde silinmez; yalnızca bildirilir.

Betik şu iki durumda da yazmaz, yalnızca bildirir; kararı siz verirsiniz:

- **Simgesel bağ:** Yazılacak yol ya da üst klasörlerinden biri sizde simgesel bağsa bağın gösterdiği yere yazılmaz.
- **Harf farkı:** Kaynaktaki ad sizdeki bir adla yalnızca büyük/küçük harfle ayrışıyorsa (örneğin `Guncelleme.md` ile `guncelleme.md`) yazılmaz. macOS ve Windows bu iki adı aynı dosya sayar.

`python3 araclar/guncelle.py manifest` komutunu kendi kopyanızda çalıştırmayın. Bu komut şablonun bakımı içindir; sizin değişikliklerinizi "son eşitlemedeki hâl" olarak kaydeder ve sonraki güncelleme onları sormadan ezer. `kaynak` yazılmış bir kopyada komut bu yüzden `--bakimci` olmadan çalışmaz.

## Satır sonları

Depodaki `.gitattributes` metin dosyalarını her işletim sisteminde LF satır sonuyla tutar. Betik de dosyaları karşılaştırırken CRLF ile LF arasındaki farkı yok sayar; Windows'ta satır sonları çevrilmiş bir kopya bu yüzden "siz değiştirmişsiniz" diye görünmez. İkili dosyalar (UDF, PDF, görsel) bayt bayt karşılaştırılır ve kopyalanır.

## Yarıda kalırsa

Betik önce bütün dosyaları `.sablon-yedek/` altında hazırlar ve yazma izinlerini denetler; bir engel varsa hiçbir dosyayı değiştirmeden durur. Sonra dosyaları tek tek yerine taşır; `VERSION` ve `.sablon-manifest.json` en son yazılır.

Taşıma sırasında bir hata olursa betik "GÜNCELLEME YARIM KALDI" der, yazılan ve yazılamayan dosyaları ve yedeğin yerini listeler. Kurulu sürüm kaydı eski hâlinde kalır. Nedeni giderin, sonra sırayla `kontrol` ve `uygula --onay` çalıştırın; kalan dosyalar tamamlanır.

Geri almak için aracın gösterdiği `.sablon-yedek/` altındaki eski hâlleri yerine kopyalayın ya da git kullanıyorsanız güncelleme commit'ini geri alın.

## Neden tam otomatik değil

Depo, her oturumda çalışan bir kanca ve betikler içerir. Uzaktan gelen kodun sormadan bunların yerine geçmesi, kaynak depo ele geçirilirse müvekkil dosyalarınıza erişim anlamına gelir. Bu yüzden:

- Güncelleme yalnızca `--onay` ile uygulanır ve yalnızca son kontrolde gördüğünüz liste uygulanır.
- Kontrol ağa çıkar; siz istediğinizde ya da bakım sırasında ajan size sorup siz kabul ettiğinizde çalıştırılır.
- Listede `[ÇALIŞIR]` işareti bilgisayarınızda çalışan ya da çalışmayı tetikleyen dosyaları gösterir: `araclar/`, `testler/`, `.github/`, `.claude/settings.json`, `.gitignore`, `.gitattributes`, skill klasörlerindeki `scripts/` içeriği ve betik uzantılı ya da çalıştırılabilir her dosya. Uygulamadan önce okuyun.
- `[KURAL]` işareti ajanın davranışını belirleyen talimatları gösterir: `AGENTS.md`, `CLAUDE.md` ve `.claude/` altındaki diğer dosyalar.
- `.gitignore` değişiyorsa müvekkil klasörlerini ve maskeleme anahtarlarını depo dışında tutan satırların yerinde durduğunu kontrol edin.
- Betik kaynaktan gelen hiçbir kodu çalıştırmaz, yalnızca kopyalar.
- Oturum başı kancası ağa çıkmaz. Yalnızca daha önce yaptığınız bir kontrolde yeni sürüm bulunduysa bunu hatırlatır.

Kaynak olarak yalnızca güvendiğiniz bir depoyu yazın.

## Şablon bakımcıları için

Sürüm çıkarırken `VERSION` dosyasını artırın, `SURUM-NOTLARI.md` dosyasına başlık ekleyin ve manifesti yeniden üretin:

```bash
python3 araclar/guncelle.py manifest --bakimci
```

Manifestin güncel olup olmadığını dosya yazmadan görmek için:

```bash
python3 araclar/guncelle.py manifest --kontrol
```

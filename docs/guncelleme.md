# Şablonu güncelleme

Şablonun yeni sürümü çıktığında kendi kopyanıza alabilirsiniz. Güncelleme **onayınızla** uygulanır; hiçbir şey kendiliğinden indirilip kurulmaz.

## Kurulum (bir kez)

`.sablon.json` dosyasındaki `kaynak` alanına şablonu aldığınız deponun https adresini yazın:

```json
{ "kaynak": "https://github.com/KULLANICI/DEPO.git", "dal": "main" }
```

## Kullanım

Ajanınıza "şablonu güncelle" deyin (Claude Code'da `/guncelle`) ya da elle:

```bash
python3 araclar/guncelle.py kontrol
```

```bash
python3 araclar/guncelle.py uygula --onay
```

`kontrol` hiçbir dosyanızı değiştirmez; yalnızca neyin değişeceğini gösterir.

## Neye dokunur, neye dokunmaz

| Güncellenir | Asla dokunulmaz |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, kök belgeler | `00-gelen/`, `10-dosyalar/`, `20-muvekkiller/` |
| `.claude/skills/` (komutlar) | `30-bilgi/` altındaki notlarınız ve dizin |
| `araclar/`, `.claude/settings.json`, `.github/` | `50-takip/` tabloları |
| `docs/`, `40-sablonlar/` | `60-buro/buro-profili.md`, `tercihler.md`, politikalar |
| Klasör README'leri ve iki kontrol listesi | `.sablon.json` |

## Sizin değişiklikleriniz

Betik her dosyanın son eşitlemedeki hâlini `.sablon-manifest.json` içinde tutar ve üç duruma göre davranır:

- **Siz değiştirmediniz, kaynak değişti:** Dosya güncellenir; eski hâli `.sablon-yedek/` altına kopyalanır.
- **Siz değiştirdiniz, kaynak değişmedi:** Dokunulmaz.
- **İkisi de değişti:** Sizin dosyanıza dokunulmaz; kaynaktaki yeni hâl yanına `dosya.yeni` olarak konur. Karşılaştırıp birleştirin, sonra `.yeni` dosyasını silin.

Sildiğiniz bir şablon dosyası geri eklenmez. Kaynakta kaldırılan bir dosya sizde silinmez; yalnızca bildirilir.

## Neden tam otomatik değil

Depo, her oturumda çalışan bir kanca ve betikler içerir. Uzaktan gelen kodun sormadan bunların yerine geçmesi, kaynak depo ele geçirilirse müvekkil dosyalarınıza erişim anlamına gelir. Bu yüzden:

- Güncelleme yalnızca siz istediğinizde kontrol edilir ve yalnızca `--onay` ile uygulanır.
- Çalışan dosyalar listede `[ÇALIŞIR]` olarak işaretlenir; uygulamadan önce okuyun.
- Betik kaynaktan gelen hiçbir kodu çalıştırmaz, yalnızca kopyalar.
- Oturum başı kancası ağa çıkmaz. Yalnızca daha önce yaptığınız bir kontrolde yeni sürüm bulunduysa bunu hatırlatır.

Kaynak olarak yalnızca güvendiğiniz bir depoyu yazın.

## Şablon bakımcıları için

Sürüm çıkarırken `VERSION` dosyasını artırın, `SURUM-NOTLARI.md` dosyasına başlık ekleyin ve manifesti yeniden üretin:

```bash
python3 araclar/guncelle.py manifest
```

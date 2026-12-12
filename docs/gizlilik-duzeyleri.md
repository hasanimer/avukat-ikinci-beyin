# Gizlilik düzeyleri

Her `dosya.md` ön bilgisinde bir `gizlilik` alanı bulunur. Alan yoksa `standart` sayılır.

**Bulut modeli ne demek:** Ajanın okuduğu veri bilgisayarınızın dışındaki bir sağlayıcıda işleniyorsa ajan bulut modelidir. Ajan emin değilse kendini bulut modeli sayar.

| Düzey | Ajan ne yapar |
|---|---|
| `standart` | Olağan biçimde çalışır. Bulut modeliyle çalışırken belgenin maskeli kopyası varsa yine onu okur; aslı gerekiyorsa önce sorar. |
| `hassas` | Maskeli kopya varsa asıl belge yerine onu okur (`docs/maskeleme.md`). Belgeleri açmadan önce kullanıcıya hangi belgeyi neden okuyacağını bildirir (onay beklemez); özet ve taslaklarda kimlik numarası, adres, sağlık bilgisi gibi verileri yazmaz. |
| `yerel` | Bulut modeliyle çalışıyorsa yalnızca `dosya.md` dosyasının ön bilgisini (YAML alanları) ve takip tablolarındaki satırları kullanır. `dosya.md` gövdesini, `kronoloji.md`, `yapilacaklar.md`, `notlar/`, `belgeler/` ve `taslaklar/` içeriğini **açmaz**. İçerik gerektiren iş için kullanıcıya yerel model kullanmasını söyler. |

`yerel` bir dosyanın ön bilgisine ve takip tablosu satırlarına hassas ayrıntı yazmayın: ajan bu ikisini okur. "Sonraki işlem" alanına "tanık dinlenmesi" yazmak yeterlidir; tanığın kim olduğu ve ne anlatacağı notlarda kalır.

Aynı sınır dosya klasörünün dışında da geçerlidir:

- **Müvekkil notu:** `yerel` düzeyinde dosyası olan müvekkilin `20-muvekkiller/` notu da yerel sayılır; bulut modeli yalnızca ön bilgisini okur.
- **Gelen belge:** Ajan `00-gelen/` içindeki öğeyi açmadan önce hangi dosyaya ait olduğunu dosya adından ya da size sorarak öğrenir. `yerel` bir dosyanın belgesini açmadan `belgeler/` klasörüne taşır ve bildirir; o belgenin süre başlatıp başlatmadığına siz bakarsınız. Bu yüzden belgenin adına dosya numarasını yazın (örnek: `2026-014-tebligat.udf`).

## Toplu arama

Toplu arama `yerel` dosyalarda ve bu dosyalara bağlı müvekkil notlarında yalnızca ön bilgiyi tarar. Gizlilik düzeyi `hassas` olan dosyalarda ve maskeli klasörü bulunan standart dosyalarda belgelerin yalnızca maskeli kopyalarını arar. Gelen kutusundaki sınıflanmamış öğeleri, yerel ayarları, maskeleme anahtarlarını ve simgesel bağları açmaz. Bunun için `araclar/ara.py` kullanılır:

```bash
python3 araclar/ara.py "<ifade>"
python3 araclar/ara.py "<ifade>" --klasor 10-dosyalar --yalniz-ad
```

Betik gizlilik alanını `dosya.md` ön bilgisinden okur. Künye eksikse veya gizlilik düzeyi belirsizse dosyayı `yerel` sayar. İzin verilen `.udf` dosyalarının metnini de tarar, Türkçe harfe duyarsız arar ve çıktının sonunda taranmayan yolları sayar. Dışlanan dosyalarda arama gerekiyorsa bunu yerel modelle ya da kendiniz yaparsınız. Ajan `grep` gibi başka bir araç kullanırsa aynı dışlamaları komutun kendisinde verir; çıktıyı sonradan süzmek yetmez, çünkü içerik o anda modelin önüne gelmiş olur.

Depo denetimi gelen kutusunu, ham belgeleri ve taslakları açmaz. Müvekkil notlarında ve `yerel` dosyaların künyelerinde yalnızca ön bilgiyi okur. Bağlantı denetimi okuyabildiği notlar üzerinden yapılır.

## Kural tek başına yetmez

`AGENTS.md` içindeki kural ajanın uymasına dayanır; teknik bir engel değildir. `yerel` düzeyindeki dosyalar için aracınızda ayrıca erişim engeli tanımlayın. Claude Code için proje kökünde `.claude/settings.local.json` (bu dosya size aittir; `.claude/settings.json` şablonla güncellenir, oraya yazmayın):

```json
{
  "permissions": {
    "deny": [
      "Read(./10-dosyalar/2026-014-*/belgeler/**)",
      "Read(./10-dosyalar/2026-014-*/notlar/**)",
      "Read(./10-dosyalar/2026-014-*/taslaklar/**)",
      "Read(./10-dosyalar/2026-014-*/kronoloji.md)",
      "Read(./10-dosyalar/2026-014-*/yapilacaklar.md)"
    ]
  }
}
```

Engel `dosya.md` dosyasını dışarıda bırakır: ajan çıkar çatışması taramasında ve süre takibinde o dosyanın ön bilgisine bakar. `dosya.md` dosyasını da engellerseniz ajan o dosyayı taramalarda "taranamadı" diye sayar. Yerel modelle çalışırken bu engeli içermeyen ayrı bir ayar kullanırsınız. Sözdizimini kullandığınız sürümün belgelerinden doğrulayın.

## Yerel model

Ollama, LM Studio veya MLX gibi araçlarla çalışan modeller veriyi bilgisayarınızdan çıkarmaz. Dosyalar düz Markdown olduğu için aynı depo yerel bir ajanla da kullanılabilir; `AGENTS.md` kuralları aynen geçerlidir.

Bu düzen OpenHuman'ın "Privacy Mode" (yalnızca yerel çalışma) fikrinden esinlenmiştir.

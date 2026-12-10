# Gizlilik düzeyleri

Her `dosya.md` ön bilgisinde bir `gizlilik` alanı bulunur. Alan yoksa `standart` sayılır.

| Düzey | Ajan ne yapar |
|---|---|
| `standart` | Olağan biçimde çalışır. |
| `hassas` | Belgeleri açmadan önce kullanıcıya hangi belgeyi neden okuyacağını söyler; özet ve taslaklarda kimlik numarası, adres, sağlık bilgisi gibi verileri yazmaz. |
| `yerel` | Bulut modeliyle çalışıyorsa dosyanın `belgeler/`, `notlar/` ve `taslaklar/` içeriğini **açmaz**; yalnızca `dosya.md` ön bilgisini ve takip tablolarındaki satırları kullanır. İçerik gerektiren iş için kullanıcıya yerel model kullanmasını söyler. |

## Kural tek başına yetmez

`AGENTS.md` içindeki kural ajanın uymasına dayanır; teknik bir engel değildir. `yerel` düzeyindeki dosyalar için aracınızda ayrıca erişim engeli tanımlayın. Claude Code için proje kökünde `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": [
      "Read(./10-dosyalar/2026-014-*/**)"
    ]
  }
}
```

Yerel modelle çalışırken bu engeli içermeyen ayrı bir ayar kullanırsınız. Sözdizimini kullandığınız sürümün belgelerinden doğrulayın.

## Yerel model

Ollama, LM Studio veya MLX gibi araçlarla çalışan modeller veriyi bilgisayarınızdan çıkarmaz. Dosyalar düz Markdown olduğu için aynı depo yerel bir ajanla da kullanılabilir; `AGENTS.md` kuralları aynen geçerlidir.

Bu düzen OpenHuman'ın "Privacy Mode" (yalnızca yerel çalışma) fikrinden esinlenmiştir.

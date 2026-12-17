"""Sözleşme sihirbazı için yalnızca geçici kasada çalışan kurgusal örnekler."""
from __future__ import annotations

import unittest

from yardimci import GeciciKasa, calistir, modul_yukle

KLASOR = "10-dosyalar/2026-000-kurgusal"
KART = KLASOR + "/dosya.md"
FORM = KLASOR + "/taslaklar/2026-12-01-kira-sozlesmesi-cevaplar.md"
ARAC = "araclar/sozlesme_sihirbazi.py"


def kart(gizlilik: str = "standart") -> str:
    return f"---\ntur: dosya\ndosya_no: 2026-000\ndurum: acik\ngizlilik: {gizlilik}\n---\n# Kurgusal dosya\n"


class Yardimcilar(unittest.TestCase):
    def test_tutar_ve_yer_tutucu(self):
        m = modul_yukle("sozlesme_sihirbazi")
        self.assertEqual(m.tutar_oku("15.000"), 1500000)
        self.assertEqual(m.tutar_oku("₺ 1.250,5"), 125050)
        for metin in ("12.50", "-5", "on bin"):
            self.assertIsNone(m.tutar_oku(metin), metin)
        self.assertEqual(m.tl(1500000), "15.000,00 TL")
        for metin, sonuc in (("[ad]", True), ("[ ]", True), ("[[not]]", False), ("[bağ](https://x)", False)):
            self.assertEqual(bool(m._YER_TUTUCU.search(metin)), sonuc, metin)


class Sihirbaz(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, kart())

    def cikti(self, *arg: str, kod: int = 0):
        c = calistir(self.kasa, ARAC, *arg)
        self.assertEqual(c.returncode, kod, c.stdout + c.stderr)
        self.assertNotIn("Traceback", c.stdout + c.stderr)
        return c

    def form(self, degistir: dict[str, str] | None = None, ek: str = "") -> str:
        metin = self.cikti("--form", "kira-sozlesmesi").stdout
        for eski, yeni in (degistir or {}).items():
            self.assertIn(eski, metin)
            metin = metin.replace(eski, yeni, 1)
        self.yaz(FORM, metin + ek)
        return metin

    def test_liste_ve_form(self):
        s = self.cikti("--liste").stdout
        for ad in ("kira-sozlesmesi", "gizlilik-sozlesmesi", "avukatlik-ucret-sozlesmesi", "sulh-protokolu"):
            self.assertIn(ad, s)
        f = self.form()
        self.assertTrue(f.startswith("# Sözleşme sihirbazı: kira-sozlesmesi\n"))
        for beklenen in ("| Aylık kira bedeli | | 1.250,50 |", "| Taraf 2 | | metin |",
                         "## 13. Yetki\n> Bu bölüm için", "> Tutar, ödeme günü, banka hesabı."):
            self.assertIn(beklenen, f)
        self.assertNotIn("[", f.split("## Temel bilgiler")[1])

    def test_bos_form_taslagi(self):
        self.form()
        c = self.cikti("--taslak", FORM, kod=1)
        self.assertTrue(c.stdout.startswith("> TASLAK. Avukat onayı olmadan kullanılamaz.\n"))
        self.assertIn("TBK'nın güncel metninden doğrulayın", c.stdout)
        self.assertIn("> Açık sorular: Yer; İmza tarihi; Taraf 1; Taraf 2;", c.stdout)
        self.assertIn("## 2. Kiralanan\n[Adres, tapu bilgisi", c.stdout)
        self.assertIn("[Yer], [gg.aa.yyyy]", c.stdout)
        self.assertIn("Açık soru 21", c.stderr)

    def test_dolu_form_ve_salt_okuma(self):
        degistir = {
            "| Yer | |": "| Yer | Kurgusal Şehir |",
            "| İmza tarihi | |": "| İmza tarihi | 1.12.2026 |",
            "| Taraf 1 | |": "| Taraf 1 | Kurgusal Kiraya Veren |",
            "| Taraf 2 | |": "| Taraf 2 | Kurgusal Kiracı |",
            "| Başlangıç tarihi | |": "| Başlangıç tarihi | 01.01.2027 |",
            "| Bitiş tarihi | |": "| Bitiş tarihi | 31.12.2027 |",
            "| Aylık kira bedeli | |": "| Aylık kira bedeli | 15000 |",
            "| Güvence bedeli | |": "| Güvence bedeli | 30.000,00 TL |",
        }
        f = self.form(degistir)
        bolumler = [s for s in f.splitlines() if s.startswith("## ") and s != "## Temel bilgiler"]
        metin = f
        for b in bolumler:
            metin = metin.replace(b + "\n", f"{b}\n", 1)
            metin = metin.replace(f"{b}\n> ", f"{b}\nKurgusal cevap ({b[3:]}).\n> ", 1)
        p = self.yaz(FORM, metin)
        once = (p.read_bytes(), p.stat().st_mtime_ns)
        c = self.cikti("--taslak", FORM)
        for beklenen in ("> Açık sorular: yok", "> Kontrol: yok", "- **Aylık kira bedeli:** 15.000,00 TL",
                         "- **Bitiş tarihi:** 31.12.2027", "Kurgusal cevap (3. Kullanım amacı).",
                         "Kurgusal Şehir, 01.12.2026", "**Kurgusal Kiraya Veren** | **Kurgusal Kiracı**"):
            self.assertIn(beklenen, c.stdout)
        self.assertNotIn("> Tutar", c.stdout)
        self.assertIn("Açık soru 0 · uyarı 0", c.stderr)
        self.assertEqual(once, (p.read_bytes(), p.stat().st_mtime_ns))

    def test_bicim_ve_tutarlilik_uyarilari(self):
        self.form({
            "| Başlangıç tarihi | |": "| Başlangıç tarihi | 01.02.2027 |",
            "| Bitiş tarihi | |": "| Bitiş tarihi | 01.01.2027 |",
            "| Aylık kira bedeli | |": "| Aylık kira bedeli | 12.50 |",
            "| İmza tarihi | |": "| İmza tarihi | 32.01.2027 |",
            "> Kiraya veren ve kiracı; kimlik ve adres bilgileri.\n":
                "> Kiraya veren ve kiracı; kimlik ve adres bilgileri.\nKiracı: [ad]\n",
        }, ek="\n## Fazladan bölüm\nKurgusal\n")
        c = self.cikti("--taslak", FORM, kod=1)
        for beklenen in ("Bitiş tarihi başlangıç tarihinden sonra değil", "Aylık kira bedeli: tutar",
                         "İmza tarihi: tarih", "'Fazladan bölüm' başlığı taslağa alınmadı",
                         "1. Taraflar (cevapta yer tutucu kaldı)"):
            self.assertIn(beklenen, c.stdout)
        self.assertNotIn("Kurgusal\n", c.stdout.split("# KİRA SÖZLEŞMESİ")[1])
        self.assertIn("EKSİK | Aylık kira bedeli", c.stderr)

    def test_buro_sablonu(self):
        self.yaz("40-sablonlar/sozlesmeler/kurgusal-protokol.md",
                 "---\ntur: sablon\nbelge: kurgusal-protokol\n---\n\n# KURGUSAL PROTOKOL\n\nSabit giriş.\n\n"
                 "## 1. Konu\n[Konu]\n\n## 2. Sabit hüküm\nDeğişmeyen metin.\n\n## 3. Son\n[ ]\n\n[Yer]\n\n**Büro**\n")
        self.assertIn("kurgusal-protokol | KURGUSAL PROTOKOL | 3 soru", self.cikti("--liste").stdout)
        f = self.cikti("--form", "kurgusal-protokol").stdout
        self.assertNotIn("Sabit hüküm", f)
        self.yaz(FORM, f.replace("## 1. Konu\n> Konu\n", "## 1. Konu\n> Konu\nKurgusal konu.\n"))
        c = self.cikti("--taslak", FORM, kod=1)
        for beklenen in ("Sabit giriş.", "## 2. Sabit hüküm\nDeğişmeyen metin.", "Kurgusal konu.",
                         "[Yer]\n\n**Büro**", "> Açık sorular: Yer; 3. Son"):
            self.assertIn(beklenen, c.stdout)

    def test_erisim_sinirlari(self):
        self.form()
        for gizlilik in ("yerel", "bilinmiyor"):
            self.yaz(KART, kart(gizlilik))
            c = self.cikti("--taslak", FORM, kod=2)
            self.assertIn("Açılmadı", c.stderr)
            self.assertEqual(c.stdout, "")
        self.yaz(KART, kart())
        disari = self.yaz("baska.md", self.oku(FORM))
        bag = self.kasa / KLASOR / "taslaklar" / "bag.md"
        bag.symlink_to(disari)
        for yol in (KLASOR + "/taslaklar/bag.md", "baska.md", KLASOR + "/notlar/x.md",
                    KLASOR + "/taslaklar/yok.md", "10-dosyalar/../" + FORM):
            self.cikti("--taslak", yol, kod=2)

    def test_hatali_girdiler(self):
        self.cikti("--form", "olmayan", kod=2)
        self.cikti("--form", "../README", kod=2)
        self.cikti(kod=2)
        self.cikti("--liste", "--form", "kira-sozlesmesi", kod=2)
        self.yaz(FORM, "# Başka başlık\n")
        self.assertIn("ilk satırı", self.cikti("--taslak", FORM, kod=2).stderr)
        self.yaz(FORM, "# Sözleşme sihirbazı: kira-sozlesmesi\n\n## Temel bilgiler\n| A | B |\n|---|---|\n| x | y |\n")
        self.assertIn("Alan ve Cevap", self.cikti("--taslak", FORM, kod=2).stderr)


if __name__ == "__main__":
    unittest.main()

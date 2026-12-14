"""Ön kontrolü kurgusal taslaklarla geçici kasalarda sınar."""
from __future__ import annotations

from yardimci import GeciciKasa, SURE_BASLIK, calistir

BETIK = "araclar/dilekce_kontrol.py"
KLASOR = "10-dosyalar/_ornek-kontrol/"
KART = KLASOR + "dosya.md"
TASLAK = KLASOR + "taslaklar/_ornek-savunma.md"
TAKIP = "50-takip/sureler.md"
DIZIN = ".claude/skills/yazim-kilavuzu/references/14-dizin.tsv"
BILGI = """---
tur: dosya
dosya_no: 2026-000
gizlilik: standart
is_turu: ceza
esas_no: "2026/000"
---
"""
METIN = """> TASLAK. Avukat onayı olmadan kullanılamaz.
> Doğrulanmayanlar: yok
> Açık sorular: yok
> Zayıf noktalar: yok
> Süre: 20.12.2026 (kurgusal kayıt, doğrulandı)

**ÖRNEK CEZA MAHKEMESİNE**
**DOSYA NUMARASI:** 2026/000 E.
**KONU:** Kurgusal test
## SONUÇ VE İSTEM
Talebimizin kabulünü arz ederiz.
"""
SATIR = "| 2026-000 | Örnek işlem | Belge | Test | 20.12.2026 | Test | dogrulandi | acik |\n"


class DilekceKontrol(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, BILGI)
        self.yaz(TASLAK, METIN)
        self.yaz(TAKIP, SURE_BASLIK + SATIR)
        self.yaz(DIZIN, "ünvan\t\nön ödeme\t\nher şey\t\n")

    def kontrol(self, kod=1, yol=TASLAK):
        c = calistir(self.kasa, BETIK, yol, "--bugun", "2026-12-15")
        self.assertEqual(c.returncode, kod, c.stdout + c.stderr)
        self.assertNotIn("Traceback", c.stderr)
        return c.stdout + c.stderr

    def test_temiz_taslak_salt_okunur(self):
        self.ekle(TASLAK, "[[kaynak]] [not](kaynak.md) [1] [^a]\n")
        once = {p: (self.oku(p), (self.kasa / p).stat().st_mtime_ns) for p in (TASLAK, KART, TAKIP)}
        self.assertIn("0 bulgu", self.kontrol(0))
        for p, deger in once.items():
            self.assertEqual((self.oku(p), (self.kasa / p).stat().st_mtime_ns), deger)

    def test_merci_esas_ve_bos_istem(self):
        self.yaz(TASLAK, METIN.replace("CEZA", "HUKUK").replace("2026/000", "2026/999")
                 .replace("Talebimizin kabulünü arz ederiz.", "[İstem]"))
        s = self.kontrol()
        for no in (7, 8, 10):
            self.assertIn(f"KRİTİK | Taslak satır {no}", s)
        self.assertNotIn("2026/999", s)

    def test_maske_ile_bos_alan_ayri(self):
        self.ekle(TASLAK, "[KİŞİ_1] [ADRES_2] gizli-ifade\n")
        s = self.kontrol()
        self.assertIn("Maske etiketi", s)
        self.assertNotIn("Doldurulmamış", s)
        self.assertNotIn("gizli-ifade", s)
        self.ekle(TASLAK, "[ ] [Adı Soyadı] [gg.aa.yyyy]\n")
        self.assertIn("Doldurulmamış", self.kontrol())

    def test_ust_bilgi_ve_tarih(self):
        self.yaz(TASLAK, "> Süre: bilinmiyor\n**KONU:**\n31.02.2026\n")
        s = self.kontrol()
        for uyari in ("Süre belirsiz", "üst bilgi", "Alan boş", "Geçersiz tarih", "Sonuç başlığı"):
            self.assertIn(uyari, s)

    def test_bos_govde(self):
        self.yaz(TASLAK, METIN.split("**")[0])
        self.assertIn("gövdesi yok", self.kontrol())

    def test_kunye_yalniz_adaydir(self):
        self.ekle(TASLAK, "Kurgusal E. 0000/0000, K. 0000/0000. Kanun m. 000\n")
        s = self.kontrol()
        self.assertIn("Madde atfı", s)
        self.assertIn("notu bulunamadı", s)
        yol = "30-bilgi/emsal/test.md"
        notu = "---\ntur: emsal\nesas_no: 0000/0000\nkarar_no: 0000/0000\ndogrulama: dogrulanmadi\n---\n"
        self.yaz(yol, notu)
        self.assertIn("doğrulama kaydı eksik", self.kontrol())
        notu = notu.replace("dogrulanmadi", "dogrulandi\nkaynak: test\ndogrulama_tarihi: 2026-01-01")
        self.yaz(yol, notu)
        self.assertIn("tam metinle doğrulayın", self.kontrol())
        self.yaz("30-bilgi/emsal/diger.md", notu)
        self.assertIn("Birden çok emsal", self.kontrol())

    def test_tdk_dizinine_bagli_oneri(self):
        self.ekle(TASLAK, "Unvan ve ÖNÖDEME ile herşey\n")
        s = self.kontrol()
        self.assertEqual(s.count("YAZIM |"), 3)
        self.ekle(DIZIN, "unvan\t\n")
        self.assertEqual(self.kontrol().count("YAZIM |"), 2)
        (self.kasa / DIZIN).unlink()
        s = self.kontrol()
        self.assertNotIn("YAZIM |", s)
        self.assertIn("Dizin okunamadı", s)

    def test_aday_gecmis_ve_farkli_tarih(self):
        self.yaz(TAKIP, SURE_BASLIK + SATIR.replace("20.12", "14.12").replace("dogrulandi", "dogrulanmadi"))
        s = self.kontrol()
        self.assertIn("aday son gün geçmiş", s)
        self.assertIn("açık kayıttan farklı", s)
        self.assertLess(s.index("sureler.md"), s.index("Taslak satır"))

    def test_birden_cok_islemden_tarih_secilmez(self):
        self.ekle(TAKIP, SATIR.replace("20.12", "15.12").replace("acik", "tanimsiz"))
        s = self.kontrol()
        for uyari in ("Birden çok açık", "Durum tanımsız", "son gün bugün"):
            self.assertIn(uyari, s)
        self.assertNotIn("açık kayıttan farklı", s)

    def test_yabanci_kapali_ve_ornek_satiri_atla(self):
        eski = SATIR.replace("20.12", "10.12")
        self.yaz(TAKIP, SURE_BASLIK + eski.replace("acik", "yapildi")
                 + eski.replace("2026-000", "2026-0001") + eski.replace("2026-000", "2026-000 (örnek)"))
        s = self.kontrol()
        self.assertIn("Açık kayıt bulunamadı", s)
        self.assertNotIn("geçmiş", s)

    def test_bozuk_takip_taslak_kontrolunu_engellemez(self):
        self.ekle(TASLAK, "[Gerekçe]\n")
        self.yaz(TAKIP, SURE_BASLIK + "| yanlış | satır |\n" + SATIR.replace("20.12.2026", "31.02.2026 (15.12.2026)"))
        s = self.kontrol()
        self.assertIn("Satır okunamadı", s)
        self.assertIn("Son gün eksik", s)
        self.assertIn("Doldurulmamış", s)
        self.yaz(TAKIP, SURE_BASLIK * 2)
        self.assertIn("tablosu okunamadı", self.kontrol())

    def test_yerel_belirsiz_ve_eksik_kunye(self):
        for deger in ("yerel", "belirsiz", "standart\ngizlilik: hassas", "yerel # not"):
            self.yaz(KART, BILGI.replace("standart", deger))
            self.assertNotIn("Taslak satır", self.kontrol(2))
        self.yaz(KART, "Ön bilgi yok")
        self.kontrol(2)

    def test_yol_sinirlari(self):
        for yol in (KART, KLASOR + "belgeler/test.md", KLASOR + "taslaklar/test.udf",
                    str(self.tmp / "dis.md"), KLASOR + "taslaklar/../dosya.md"):
            if ".." not in yol and yol != KART:
                self.yaz(yol, "gizli-ifade")
            self.assertNotIn("gizli-ifade", self.kontrol(2, yol))

    def test_baglantili_taslagi_acma(self):
        p = self.kasa / (KLASOR + "taslaklar/bag.md")
        try:
            p.symlink_to(self.kasa / TASLAK)
        except OSError:
            self.skipTest("Bu sistemde bağlantı oluşturulamıyor")
        self.kontrol(2, str(p))

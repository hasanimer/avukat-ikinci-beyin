"""Masraf defteri betiği için yalnızca geçici kasada çalışan kurgusal örnekler."""
from __future__ import annotations

import unittest

from yardimci import GeciciKasa, ORNEK_DOSYA, calistir, modul_yukle

KLASOR = "10-dosyalar/2026-000-kurgusal"
KART = KLASOR + "/dosya.md"
DEFTER = KLASOR + "/masraflar.md"
BASLIK = "| Tarih | Tür | Açıklama | Tutar | Belge |\n|---|---|---|---|---|\n"


def kart(gizlilik: str = "standart", durum: str = "acik") -> str:
    return f"---\ntur: dosya\ndosya_no: 2026-000\ndurum: {durum}\ngizlilik: {gizlilik}\n---\n# Kurgusal dosya\n"


class TutarOkuma(unittest.TestCase):
    def test_tutarlar(self):
        m = modul_yukle("masraf")
        for metin, kurus in (("1.250,50", 125050), ("1250", 125000), ("₺ 300", 30000), ("75,5 TL", 7550),
                             ("1.000.000,00", 100000000), ("`20,00`", 2000)):
            self.assertEqual(m.tutar_oku(metin), kurus, metin)
        for metin in ("12.50", "-5", "1,234", "on lira", "", "1.25"):
            self.assertIsNone(m.tutar_oku(metin), metin)
        self.assertEqual(m.tl(125050), "1.250,50 TL")
        self.assertEqual(m.tl(-5), "-0,05 TL")


class MasrafDefteri(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, kart())
        self.defter = self.yaz(DEFTER, BASLIK + (
            "| 10.01.2026 | avans | Masraf avansı | 2.000,00 | |\n"
            "| 12.01.2026 | masraf | Tebligat gideri | 250,50 | `belgeler/gizli-makbuz.pdf` |\n"
            "| 15.01.2026 | iade | Kısmi iade | 100 | |\n"
        ))

    def tara(self, *arg: str, kod: int = 0, klasor: str = KLASOR) -> str:
        c = calistir(self.kasa, "araclar/masraf.py", *([klasor] if klasor else []), *arg, "--bugun", "2026-03-01")
        s = c.stdout + c.stderr
        self.assertEqual(c.returncode, kod, s)
        self.assertNotIn("Traceback", s)
        return s

    def test_bakiye_ve_salt_okuma(self):
        once = (self.defter.read_bytes(), self.defter.stat().st_mtime_ns)
        s = self.tara()
        self.assertIn("Alınan avans 2.000,00 TL", s)
        self.assertIn("Harcanan 250,50 TL", s)
        self.assertIn("İade 100,00 TL", s)
        self.assertIn("Bakiye 1.649,50 TL", s)
        self.assertNotIn("gizli-makbuz", s)
        self.assertEqual(once, (self.defter.read_bytes(), self.defter.stat().st_mtime_ns))

    def test_hatali_ve_ileri_tarihli_satirlar(self):
        self.ekle(DEFTER, "| 32.01.2026 | masraf | Yanlış tarih | 10 | |\n"
                          "| 20.01.2026 | ucret | Yanlış tür | 10 | |\n"
                          "| 21.01.2026 | masraf | Belirsiz tutar | 12.50 | |\n"
                          "| 22.01.2026 | masraf | | 10 | |\n"
                          "| 01.04.2026 | masraf | İleride | 10 | |\n"
                          "| 23.01.2026 | masraf | Eksik hücre |\n")
        s = self.tara(kod=1)
        for beklenen in ("EKSİK | satır 6 | Satır hesaba katılmadı: tarih", "satır 7 | Satır hesaba katılmadı: tür",
                         "satır 8 | Satır hesaba katılmadı: tutar", "satır 9 | Satır hesaba katılmadı: açıklama",
                         "İNCELE | satır 10 | İleri tarihli", "EKSİK | satır 11 | Hücre sayısı",
                         "ÖNCELİKLİ | Okunamayan satır var", "Bakiye 1.639,50 TL"):
            self.assertIn(beklenen, s)

    def test_eksi_bakiye_esik_ve_kapali_dosya(self):
        self.ekle(DEFTER, "| 20.01.2026 | masraf | Bilirkişi gideri | 1.700 | |\n")
        s = self.tara(kod=1)
        self.assertIn("ÖNCELİKLİ | Harcama ve iade alınan avansı 50,50 TL aşıyor", s)
        self.yaz(DEFTER, BASLIK + "| 10.01.2026 | avans | Avans | 1.000 | |\n| 11.01.2026 | masraf | Gider | 600 | |\n")
        self.assertIn("İNCELE | Kalan avans 500,00 TL eşiğinin altında", self.tara("--esik", "500", kod=1))
        self.tara("--esik", "400")
        self.yaz(KART, kart(durum="kapali"))
        self.assertIn("Kapalı dosyada bakiye sıfır değil", self.tara(kod=1))

    def test_dokum(self):
        s = self.tara("--dokum")
        self.assertIn("# Masraf hesap dökümü: 2026-000", s)
        self.assertIn("| 12.01.2026 | Masraf | Tebligat gideri |  | 250,50 TL |", s)
        self.assertIn("**Toplam** | **2.000,00 TL** | **350,50 TL** |", s)
        self.assertIn("1.649,50 TL kullanılmamış avans", s)
        self.assertNotIn("belgeler/", s)
        self.ekle(DEFTER, "| 21.01.2026 | masraf | Belirsiz | 12.50 | |\n")
        s = self.tara("--dokum", kod=1)
        self.assertIn("Döküm hazırlanmadı", s)
        self.assertNotIn("# Masraf hesap dökümü", s)

    def test_bos_defter_ve_sablon_satiri(self):
        self.yaz(DEFTER, self.oku("40-sablonlar/notlar/masraflar.md").split("---\n", 2)[2])
        self.assertIn("Defterde kayıt yok", self.tara(kod=1))
        self.assertIn("deftere kayıt ekleyin", self.tara("--dokum", kod=1))

    def test_yerel_ve_belirsiz_gizlilik_acilmaz(self):
        for gizlilik in ("yerel", "bilinmiyor"):
            self.yaz(KART, kart(gizlilik))
            s = self.tara(kod=2)
            self.assertIn("Açılmadı", s)
            self.assertNotIn("Tebligat", s)

    def test_baslatilamayan_durumlar(self):
        self.defter.unlink()
        self.assertIn("şablonundan açın", self.tara(kod=2))
        self.yaz(DEFTER, "| Tarih | Tutar |\n|---|---|\n| 01.01.2026 | 10 |\n")
        self.assertIn("başlıkları", self.tara(kod=2))
        for klasor in ("10-dosyalar/..", "50-takip", "10-dosyalar/yok"):
            self.tara(kod=2, klasor=klasor)
        self.tara("--tum", kod=2)
        self.tara(kod=2, klasor="")
        self.tara("--tum", "--dokum", kod=2, klasor="")
        self.tara("--esik", "12.50", kod=2)

    def test_simgesel_bag_acilmaz(self):
        hedef = self.yaz("baska.md", BASLIK + "| 01.01.2026 | avans | Dışarıdaki | 5 | |\n")
        self.defter.unlink()
        self.defter.symlink_to(hedef)
        self.assertNotIn("Dışarıdaki", self.tara(kod=2))

    def test_tum_dosyalar(self):
        self.yaz("10-dosyalar/2026-002-yerel/dosya.md", kart("yerel").replace("2026-000", "2026-002"))
        self.yaz("10-dosyalar/2026-002-yerel/masraflar.md", BASLIK + "| 01.01.2026 | avans | Gizli | 5 | |\n")
        self.yaz("10-dosyalar/2026-003-deftersiz/dosya.md", kart().replace("2026-000", "2026-003"))
        s = self.tara("--tum", "--esik", "2.000", kod=1, klasor="")
        self.assertIn("2026-000 | acik | Alınan avans 2.000,00 TL", s)
        self.assertIn("  İNCELE | Kalan avans 2.000,00 TL eşiğinin altında", s)
        self.assertIn("Yerel veya gizliliği belirsiz 1 dosya açılmadı", s)
        self.assertNotIn("Gizli", s)
        self.assertNotIn("2026-003", s)
        self.assertNotIn("kurgusal-", s)

    def test_ornek_dosya(self):
        s = self.tara(klasor=ORNEK_DOSYA)
        self.assertIn("Bakiye 1.500,00 TL", s)


if __name__ == "__main__":
    unittest.main()

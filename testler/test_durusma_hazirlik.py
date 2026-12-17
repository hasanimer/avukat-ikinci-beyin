"""Duruşma hazırlığı betiği için yalnızca geçici kasada çalışan kurgusal örnekler."""
from __future__ import annotations

import os
import unittest

from yardimci import DURUSMA_BASLIK, SURE_BASLIK, GeciciKasa, ORNEK_DOSYA, calistir, modul_yukle

KLASOR = "10-dosyalar/2026-000-kurgusal"
YEREL = "10-dosyalar/2026-002-kurgusal"
BUGUN = "2026-03-01"


def kart(no: str = "2026-000", gizlilik: str | None = "standart") -> str:
    satir = f"gizlilik: {gizlilik}\n" if gizlilik else ""
    return f"---\ntur: dosya\ndosya_no: {no}\ndurum: acik\n{satir}---\n# Kurgusal dosya\n"


def durusma(gun: str, no: str = "2026-000", hazirlik: str = "", durum: str = "planli", islem: str = "Tanık dinlenmesi") -> str:
    return f"| {gun} | 10.00 | {no} | Kurgusal 1. Asliye Hukuk Mahkemesi | {islem} | {hazirlik} | {durum} |\n"


ONCEKI_NOT = """---
tur: durusma
dosya_no: 2026-000
tarih: 2026-01-20
mahkeme: "Kurgusal 1. Asliye Hukuk Mahkemesi"
celse: 1
---

# Duruşma, 20.01.2026, 1. celse

## Hazırlık (duruşmadan önce)
- Bu celsede beklenen işlem: Ön inceleme

## Duruşmada olanlar
- Hazır bulunanlar: Taraf vekilleri
- Beyanlar:
- Ara kararlar:
  - Davacı tanıklarının bir sonraki celsede dinlenmesine
  - Bilirkişi incelemesine karar verilmesine

## Verilen süreler
| Kime | Ne için | Süre | Başlangıç | Son gün |
|---|---|---|---|---|
| Davacı | Tanık listesi | ara karardaki süre | 20.01.2026 | 04.03.2026 |

## Sonraki duruşma
- Tarih ve saat: 05.03.2026 10.00
- Yapılacaklar: Tanıkların adreslerini teyit etmek
"""

HAZIR_NOT = """---
tur: durusma
dosya_no: 2026-000
tarih: 2026-03-05
---

## Hazırlık (duruşmadan önce)
- Bu celsede beklenen işlem: Tanık dinlenmesi
- Sunulacak beyan ve belgeler: Tanık listesi (belgeler/tanik-listesi.pdf)
"""


class Ayristirma(unittest.TestCase):
    def test_dolu_satir_ve_madde(self):
        m = modul_yukle("durusma_hazirlik")
        for bos in ("- Sunulacak beyan ve belgeler:", "> Not satırı", "| a | b |", "- [Mahkeme]", "", "- Tarih: [gg.aa.yyyy]"):
            self.assertFalse(m.dolu_mu(bos), bos)
        self.assertTrue(m.dolu_mu("- Sunulacak beyan ve belgeler: Tanık listesi"))
        satirlar = ["- Ara kararlar:", "  - Birinci karar", "  - İkinci karar", "- Beyanlar: yok"]
        self.assertEqual(m.madde(satirlar, "Ara kararlar"), ["Birinci karar", "İkinci karar"])
        self.assertEqual(m.madde(["- Ara kararlar: Tek karar"], "Ara kararlar"), ["Tek karar"])


class DurusmaHazirlik(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KLASOR + "/dosya.md", kart())
        self.tablo = self.yaz("50-takip/durusmalar.md", DURUSMA_BASLIK)

    def satirlar(self, *satir: str) -> None:
        self.ekle("50-takip/durusmalar.md", "".join(satir))

    def calis(self, *arg: str, kod: int = 0) -> str:
        c = calistir(self.kasa, "araclar/durusma_hazirlik.py", *arg, "--bugun", BUGUN)
        s = c.stdout + c.stderr
        self.assertEqual(c.returncode, kod, s)
        self.assertNotIn("Traceback", s)
        return s

    def test_liste_not_durumlari(self):
        self.yaz(KLASOR + "/notlar/2026-03-05-durusma.md", HAZIR_NOT)
        self.yaz(KLASOR + "/notlar/bos-not.md", self.oku("40-sablonlar/notlar/durusma.md"))
        self.yaz(YEREL + "/dosya.md", kart("2026-002", "yerel"))
        self.satirlar(
            durusma("05.03.2026"),
            durusma("06.03.2026"),
            durusma("07.03.2026", hazirlik="`notlar/bos-not.md`"),
            durusma("08.03.2026", hazirlik="`../disari.md`"),
            durusma("09.03.2026", no="2026-002"),
            durusma("20.02.2026"),
            durusma("21.02.2026", durum="yapildi"),
            durusma("10.03.2026", no="2026-001 (örnek)"),
            durusma("30.03.2026", islem="Uzak duruşma"),
        )
        s = self.calis("--liste", kod=1)
        self.assertIn("05.03.2026 10.00 | 2026-000 | Tanık dinlenmesi | hazırlık notu hazır (`notlar/2026-03-05-durusma.md`)", s)
        self.assertIn("EKSİK | 06.03.2026 2026-000: hazırlık notu yok.", s)
        self.assertIn("EKSİK | 07.03.2026 2026-000: hazırlık notu boş.", s)
        self.assertIn("EKSİK | 08.03.2026 2026-000: hazırlık notu yol geçersiz.", s)
        self.assertIn("2026-002 | Tanık dinlenmesi | yerel dosya; hazırlığı elle kontrol edin", s)
        self.assertIn("Yerel veya gizliliği belirsiz 1 dosya açılmadı.", s)
        self.assertIn("ÖNCELİKLİ | satır 10: 20.02.2026 tarihli duruşma hâlâ planlı görünüyor", s)
        self.assertNotIn("21.02.2026", s)
        self.assertNotIn("Uzak duruşma", s)
        self.assertIn("Şablonla gelen 1 örnek satır atlandı", s)
        self.assertLess(s.index("05.03.2026"), s.index("07.03.2026"))
        self.assertIn("Uzak duruşma", self.calis("--liste", "--gun", "30", kod=1))

    def test_liste_bos_ve_bulgusuz(self):
        s = self.calis("--liste")
        self.assertIn("Bu aralıkta planlı duruşma yok.", s)
        self.yaz(KLASOR + "/notlar/2026-03-05-durusma.md", HAZIR_NOT)
        self.satirlar(durusma("05.03.2026"))
        self.assertIn("hazırlık notu hazır", self.calis("--liste"))

    def ozet_kur(self) -> None:
        self.yaz(KLASOR + "/notlar/2026-01-20-durusma.md", ONCEKI_NOT)
        self.yaz("50-takip/sureler.md", SURE_BASLIK + (
            "| 2026-000 | Tanık listesinin sunulması | 20.01.2026 | ara karardaki süre | 04.03.2026 | ara karar | dogrulanmadi | acik |\n"
            "| 2026-000 | Bilirkişi ücreti | 20.01.2026 | | | ara karar | dogrulanmadi | acik |\n"
            "| 2026-000 | Eski süre | 01.01.2026 | | 10.01.2026 | ara karar | dogrulandi | yapildi |\n"
            "| 2026-009 | Başka dosya | 01.01.2026 | | 02.03.2026 | ara karar | dogrulandi | acik |\n"
        ))
        self.yaz(KLASOR + "/yapilacaklar.md", (
            "# Yapılacaklar\n\n"
            "- [ ] Tapu kaydını getirt (son gün: 15.02.2026; sorumlu: stajyer)\n"
            "- [ ] Tanık adreslerini teyit et (son gün: 03.03.2026)\n"
            "- [x] Vekâletnameyi sun\n"
        ))
        self.yaz(KLASOR + "/kronoloji.md", "| Tarih | Olay | Kaynak |\n|---|---|---|\n" + "".join(
            f"| {g:02d}.01.2026 | Olay {g} | - |\n" for g in range(1, 8)
        ))
        self.satirlar(durusma("20.01.2026", islem="Ön inceleme", durum="yapildi"), durusma("05.03.2026"), durusma("09.04.2026"))

    def test_ozet_icerigi(self):
        self.ozet_kur()
        izlenen = [self.kasa / KLASOR / ad for ad in ("notlar/2026-01-20-durusma.md", "yapilacaklar.md", "kronoloji.md")]
        izlenen += [self.kasa / "50-takip/sureler.md", self.tablo]
        once = [(p.read_bytes(), p.stat().st_mtime_ns) for p in izlenen]
        c = calistir(self.kasa, "araclar/durusma_hazirlik.py", "--dosya", "2026-000", "--bugun", BUGUN)
        self.assertEqual(c.returncode, 1, c.stdout + c.stderr)
        o, e = c.stdout, c.stderr
        self.assertIn("# Duruşma hazırlığı: 2026-000, 05.03.2026 10.00", o)
        self.assertIn("Kaynak: `notlar/2026-01-20-durusma.md` (20.01.2026)", o)
        self.assertIn("- Davacı tanıklarının bir sonraki celsede dinlenmesine", o)
        self.assertIn("- Tanıkların adreslerini teyit etmek", o)
        self.assertIn("**Verilen süreler:** notta 1 satır", o)
        self.assertIn("- 04.03.2026 · Tanık listesinin sunulması (duruşmadan önce dolar; doğrulanmadı)", o)
        self.assertIn("- son gün yok · Bilirkişi ücreti (son gün hesaplanmamış; doğrulanmadı)", o)
        self.assertNotIn("Eski süre", o)
        self.assertNotIn("Başka dosya", o)
        self.assertIn("Tapu kaydını getirt (son gün: 15.02.2026; sorumlu: stajyer) **(son günü geçmiş)**", o)
        self.assertIn("Tanık adreslerini teyit et (son gün: 03.03.2026) **(duruşmadan önce)**", o)
        self.assertNotIn("Vekâletname", o)
        self.assertIn("- 07.01.2026 · Olay 7", o)
        self.assertNotIn("Olay 2\n", o)
        self.assertIn("- Bu celsede beklenen işlem: Tanık dinlenmesi", o)
        self.assertIn("ÖNCELİKLİ | 'Tanık listesinin sunulması' süresi duruşmadan önce dolar (04.03.2026).", e)
        self.assertIn("ÖNCELİKLİ | Yapılacak işin son günü geçmiş: Tapu kaydını getirt", e)
        self.assertIn("EKSİK | Hazırlık notu yok: notlar/2026-03-05-durusma.md.", e)
        self.assertIn("İNCELE | 'Bilirkişi ücreti' süresinin son günü yok.", e)
        self.assertNotIn("tablosunda bu dosya için hiç yok", e)
        self.assertLess(e.index("ÖNCELİKLİ"), e.index("EKSİK"))
        self.assertEqual(once, [(p.read_bytes(), p.stat().st_mtime_ns) for p in izlenen])
        self.assertFalse((self.kasa / KLASOR / "notlar/2026-03-05-durusma.md").exists())

    def test_verilen_sure_takipte_yok(self):
        self.ozet_kur()
        self.yaz("50-takip/sureler.md", SURE_BASLIK)
        s = self.calis("--dosya", "2026-000", kod=1)
        self.assertIn("ÖNCELİKLİ | Önceki duruşmada verilen süreler 50-takip/sureler.md tablosunda bu dosya için hiç yok.", s)
        self.assertIn("Bu dosya için açık süre kaydı yok.", s)

    def test_tarih_secimi(self):
        self.ozet_kur()
        s = self.calis("--dosya", "2026-000", "--tarih", "09.04.2026", kod=1)
        self.assertIn("# Duruşma hazırlığı: 2026-000, 09.04.2026 10.00", s)
        s = self.calis("--dosya", "2026-000", "--tarih", "20.01.2026", kod=1)
        self.assertIn("Önceki duruşma notu yok.", s)
        self.assertIn("İNCELE | Bu duruşmanın durumu 'yapildi'.", s)
        self.assertIn("tarihinde 2026-000 dosyasına ait duruşma kaydı yok", self.calis("--dosya", "2026-000", "--tarih", "01.05.2026", kod=2))
        self.assertIn("planlı duruşması yok", self.calis("--dosya", "2026-005", kod=2))
        self.assertIn("--tarih yalnızca --dosya ile", self.calis("--liste", "--tarih", "05.03.2026", kod=2))

    def test_yerel_ve_belirsiz_gizlilik(self):
        self.satirlar(durusma("05.03.2026"))
        self.yaz(KLASOR + "/notlar/2026-03-05-durusma.md", HAZIR_NOT)
        for gizlilik in ("yerel", "standart\ngizlilik: yerel"):  # ikinci: çelişkili alan
            self.yaz(KLASOR + "/dosya.md", kart(gizlilik=gizlilik))
            s = self.calis("--dosya", "2026-000", kod=2)
            self.assertIn("Açılmadı:", s)
            self.assertNotIn("Tanık listesi", s)
            self.assertIn("Yerel veya gizliliği belirsiz 1 dosya açılmadı.", self.calis("--liste"))

    @unittest.skipUnless(hasattr(os, "symlink"), "simgesel bağ yok")
    def test_simgesel_bag_not(self):
        dis = self.tmp / "dis.md"
        dis.write_text(HAZIR_NOT, encoding="utf-8")
        (self.kasa / KLASOR / "notlar").mkdir(parents=True)
        os.symlink(dis, self.kasa / KLASOR / "notlar/2026-03-05-durusma.md")
        self.satirlar(durusma("05.03.2026"))
        self.assertIn("hazırlık notu okunamadı", self.calis("--liste", kod=1))

    def test_okunamayan_tablo_ve_klasor(self):
        self.satirlar("| 05.03.2026 | 10.00 | 2026-000 |\n", durusma("06.03.2026", no="2026-007"))
        s = self.calis("--liste", kod=1)
        self.assertIn("EKSİK | durusmalar.md satır 5: hücre sayısı başlıkla tutmuyor", s)
        self.assertIn("2026-007 numaralı dosya klasörü bulunamadı.", s)
        self.yaz("50-takip/durusmalar.md", "# Duruşmalar\n")
        self.assertIn("Başlatılamadı:", self.calis("--liste", kod=2))

    def test_kurgusal_ornek(self):
        self.satirlar(durusma("12.03.2026", no="2026-001 (örnek)", hazirlik="`notlar/2026-03-12-durusma.md`"))
        s = self.calis("--dosya", "2026-001", kod=1)
        self.assertIn("# Duruşma hazırlığı: 2026-001 (kurgusal örnek), 12.03.2026 10.00", s)
        self.assertIn(ORNEK_DOSYA.split("/", 1)[1], s)

    def test_arguman_denetimi(self):
        for arg in (("--dosya", "abc"), ("--liste", "--gun", "400"), ("--dosya", "2026-000", "--tarih", "32.01.2026"), ()):
            c = calistir(self.kasa, "araclar/durusma_hazirlik.py", *arg)
            self.assertEqual(c.returncode, 2, arg)
            self.assertNotIn("Traceback", c.stderr)


if __name__ == "__main__":
    unittest.main()

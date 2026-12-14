"""Kurgusal takip tablolarıyla takvim, gizlilik ve dosya güvenliği testleri."""
from __future__ import annotations

import os
import re

from yardimci import DURUSMA_BASLIK, SURE_BASLIK, GeciciKasa, calistir

SURE = "50-takip/sureler.md"
DURUSMA = "50-takip/durusmalar.md"
TAKVIM = "50-takip/takvim.ics"


class Takvim(GeciciKasa):
    def aktar(self, *arg: str):
        return calistir(self.kasa, "araclar/takvim.py", *arg)

    def test_ics_bicimi_ve_gizlilik(self) -> None:
        self.ekle(SURE, (
            "| 2026-001 | KANARYA \\| X | KANARYA | KANARYA | 31.12.2026 (aday, KANARYA) "
            "| KANARYA | dogrulanmadi (KANARYA) | AÇIK |\n"
            "| 2024-002 | X | | | 29/02/2024 | X | Doğrulandı (KANARYA) | acik |\n"
        ))
        self.ekle(DURUSMA, (
            "| 2026-01-01 | 01.05 | 2026-003 | KANARYA | KANARYA | [[KANARYA|not]] | PLANLI |\n"
            "| 3.7.2026 | 9:15 | 2026-004 | X | X | X | planlı |\n"
        ))
        once = (self.oku(SURE), self.oku(DURUSMA))
        c = self.aktar()
        self.assertEqual((c.returncode, c.stderr), (0, ""))
        self.assertEqual(once, (self.oku(SURE), self.oku(DURUSMA)))
        p = self.kasa / TAKVIM
        if os.name == "posix":
            self.assertEqual(p.stat().st_mode & 0o077, 0)
        ham = p.read_bytes()
        self.assertTrue(ham.startswith(b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"))
        self.assertTrue(ham.endswith(b"END:VEVENT\r\nEND:VCALENDAR\r\n"))
        self.assertNotRegex(ham.replace(b"\r\n", b""), rb"[\r\n]")
        self.assertLessEqual(max(map(len, ham.splitlines())), 75)
        metin = ham.decode("utf-8")
        self.assertNotIn("KANARYA", metin + c.stdout + c.stderr)
        self.assertEqual(metin.count("BEGIN:VEVENT"), 4)
        self.assertEqual(metin.count("CLASS:PRIVATE"), 4)
        self.assertEqual(len(re.findall(r"DTSTAMP:\d{8}T\d{6}Z", metin)), 4)
        self.assertIn("DTSTART;VALUE=DATE:20261231\r\nDTEND;VALUE=DATE:20270101", metin)
        self.assertIn("DTSTART;VALUE=DATE:20240229\r\nDTEND;VALUE=DATE:20240301", metin)
        self.assertIn("SUMMARY:ADAY son gün 2026-001\r\nSTATUS:TENTATIVE", metin)
        self.assertEqual(metin.count("STATUS:TENTATIVE"), 1)
        self.assertIn("SUMMARY:Son gün 2024-002", metin)
        self.assertIn("DTSTART:20251231T220500Z\r\nSUMMARY:Duruşma 2026-003", metin)
        self.assertIn("DTSTART:20260703T061500Z\r\nSUMMARY:Duruşma 2026-004", metin)
        self.assertNotIn("DTEND:", metin)  # Duruşma süresi uydurulmaz.

    def test_kapali_ve_ornek_kayitlar_icin_dosya_yok(self) -> None:
        for durum in ("düştü", "yapıldı", "kacti"):
            self.ekle(SURE, f"| 2026-001 | X | | | 1.2.2026 | X | dogrulandi | {durum} |\n")
        for durum in ("ertelendi", "iptal", "yapildi"):
            self.ekle(DURUSMA, f"| 1.2.2026 | 10.00 | 2026-001 | X | X | X | {durum} |\n")
        self.ekle(SURE, "| 2026-001 (örnek) | X | | | [hesaplanacak] | X | dogrulanmadi | acik |\n")
        self.ekle(DURUSMA, "| 1.2.2026 | 10.00 | 2026-001 (örnek) | X | X | X | planli |\n")
        c = self.aktar()
        self.assertEqual((c.returncode, c.stderr), (0, ""))
        self.assertIn("Aktarılabilir kayıt yok", c.stdout)
        self.assertFalse((self.kasa / TAKVIM).exists())

    def test_eksik_ve_bozuk_kayitlar_satir_numarasiyla_bildirilir(self) -> None:
        for hata in ("", "31.02.2026 (01.03.2026)", "01.03.2026 (02.03.2026)", "X 01.03.2026"):
            self.ekle(SURE, f"| 2026-001 | X | | | {hata} | X | dogrulandi | acik |\n")
        self.ekle(SURE, (
            "| KANARYA | X |\n"
            "| 2026-001 KANARYA | X | | | 01.03.2026 | X | dogrulandi | acik |\n"
            "| 2026-002 | X | | | 01.03.2026 | X | dogrulandi | KANARYA |\n"
            "| 2026-003 | X | | | 11.03.2026 | X | dogrulandiMi | acik |\n"
        ))
        for hata in ("", "24.00", "11.60", "10.00 KANARYA"):
            self.ekle(DURUSMA, f"| 1.2.2026 | {hata} | 2026-004 | X | X | X | planli |\n")
        c = self.aktar()
        self.assertEqual(c.returncode, 1)
        for no in range(5, 13):
            self.assertIn(f"sureler.md satır {no} ", c.stderr)
        for no in range(5, 9):
            self.assertIn(f"durusmalar.md satır {no} ", c.stderr)
        metin = self.oku(TAKVIM)
        self.assertEqual(metin.count("BEGIN:VEVENT"), 1)
        self.assertIn("ADAY son gün 2026-003", metin)
        self.assertNotIn("KANARYA", metin + c.stdout + c.stderr)

    def test_kimlikler_benzersiz_ve_tekrarlanabilir(self) -> None:
        satir = "| 2026-001 | X | | | 01.03.2026 | X | dogrulanmadi | acik |\n"
        self.ekle(SURE, satir * 2)
        self.assertEqual(self.aktar().returncode, 0)
        kimlikler = re.findall(r"UID:(.+)", self.oku(TAKVIM))
        self.assertEqual(len(set(kimlikler)), 2)
        self.yaz(SURE, SURE_BASLIK + "\n" + satir.replace("dogrulanmadi", "dogrulandi") * 2)
        self.assertEqual(self.aktar("--cikti", "yeni.ics").returncode, 0)
        self.assertEqual(re.findall(r"UID:(.+)", self.oku("yeni.ics")), kimlikler)

    def test_baslik_ve_okuma_hatasinda_kismi_dosya_yok(self) -> None:
        self.ekle(SURE, "| 2026-001 | X | | | 01.03.2026 | X | dogrulandi | acik |\n")
        for bozuk in ("", DURUSMA_BASLIK.replace("Saat", "KANARYA"), DURUSMA_BASLIK.replace("İşlem", "Dosya")):
            self.yaz(DURUSMA, bozuk)
            c = self.aktar()
            self.assertEqual(c.returncode, 1)
            self.assertIn("durusmalar.md", c.stderr)
            self.assertNotIn("KANARYA", c.stderr)
            self.assertFalse((self.kasa / TAKVIM).exists())
        (self.kasa / DURUSMA).write_bytes(b"\xff")
        c = self.aktar()
        self.assertEqual(c.returncode, 1)
        self.assertNotIn("Traceback", c.stderr)
        self.assertFalse((self.kasa / TAKVIM).exists())

    def test_yalniz_hatalar_varsa_dosya_yok(self) -> None:
        self.ekle(DURUSMA, (
            "| 11.03/2026 | 12.00 | 2026-001 | X | X | X | planli |\n"
            "| 29.02.2026 | 12.00 | 2026-001 | X | X | X | planli |\n"
            "| 01.03.2026 | 12.00 | 2026-001 | X | X | X | ? |\n"
        ))
        c = self.aktar()
        self.assertEqual(c.returncode, 1)
        self.assertEqual(c.stderr.count("atlandı"), 3)
        self.assertFalse((self.kasa / TAKVIM).exists())

    def test_hedef_siniri_ve_uzerine_yazmama(self) -> None:
        self.ekle(SURE, "| 2026-001 | X | | | 01.03.2026 | X | dogrulandi | acik |\n")
        self.yaz(TAKVIM, "önceki")
        self.assertEqual(self.aktar().returncode, 1)
        self.assertEqual(self.oku(TAKVIM), "önceki")
        for yol in ("yanlis.md", "../yeni.ics", "docs/yeni.ics", "50-takip/../yeni.ics"):
            self.assertNotEqual(self.aktar("--cikti", yol).returncode, 0)
            self.assertFalse((self.kasa / yol).exists())
        self.assertEqual(self.aktar("--cikti", "50-takip/yeni.ics").returncode, 0)
        self.assertIn("END:VCALENDAR", self.oku("50-takip/yeni.ics"))

    def test_baglar_izlenmez(self) -> None:
        self.ekle(SURE, "| 2026-001 | X | | | 01.03.2026 | X | dogrulandi | acik |\n")
        hedef = self.tmp / "dis.ics"
        try:
            (self.kasa / TAKVIM).symlink_to(hedef)
        except (NotImplementedError, OSError):
            self.skipTest("Simgesel bağ kurulamıyor")
        self.assertEqual(self.aktar().returncode, 1)
        self.assertFalse(hedef.exists())
        dis = self.tmp / "dis.md"
        (self.kasa / DURUSMA).rename(dis)
        (self.kasa / DURUSMA).symlink_to(dis)
        self.assertEqual(self.aktar("--cikti", "yeni.ics").returncode, 1)
        self.assertFalse((self.kasa / "yeni.ics").exists())

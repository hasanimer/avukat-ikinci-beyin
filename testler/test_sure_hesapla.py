"""Kurgusal sürelerle takvim hesabını, dar kapsamlı kaydı ve iCalendar aktarımını sınar."""
from __future__ import annotations

from yardimci import GeciciKasa, SURE_BASLIK, calistir

SURE = "50-takip/sureler.md"
TATIL = "docs/resmi-tatiller.md"
SATIR = ("| 2026-001 | Örnek işlem | 30.12.2026, örnek olay | 2 gün |  | "
         "Örnek dayanak | dogrulanmadi | açık |\n")


class SureHesabi(GeciciKasa):
    def hesapla(self, *args):
        return calistir(self.kasa, "araclar/sure_hesapla.py", *args)

    def test_gun_hafta_ay_yil(self):
        for tarih, sayi, birim, son in (
            ("2026-04-22", "2", "gün", "24.04.2026"),  # ara tatil de sayılır
            ("30/12/2026", "1", "hafta", "06.01.2027"),
            ("31.1.2028", "1", "ay", "29.02.2028"),
            ("31.12.2026", "2", "AY", "28.02.2027"),
            ("29.02.2028", "1", "yıl", "28.02.2029"),
            ("01.01.2026", "4", "yil", "01.01.2030"),
        ):
            with self.subTest(tarih=tarih):
                c = self.hesapla(tarih, sayi, birim)
                self.assertEqual(c.returncode, 0, c.stderr)
                self.assertIn(f"Son gün: {son} (aday", c.stdout)
                self.assertIn("Doğrulama: dogrulanmadi (hesap: sure_hesapla.py", c.stdout)
        self.assertEqual(self.oku(SURE), SURE_BASLIK)

    def test_hafta_sonu_ve_tatil_zinciri(self):
        for tarih, ham, sonraki, neden in (
            ("30.12.2026", "01.01.2027", "04.01.2027", "resmî tatil"),
            ("18.03.2026", "20.03.2026", "23.03.2026", "resmî tatil"),
            ("13.05.2027", "15.05.2027", "20.05.2027", "hafta sonu, yarım gün"),
            ("27.04.2028", "29.04.2028", "02.05.2028", "hafta sonu"),
            ("21.04.2029", "23.04.2029", "30.04.2029", "resmî tatil"),
            ("27.10.2030", "29.10.2030", "30.10.2030", "resmî tatil"),
        ):
            with self.subTest(tarih=tarih):
                c = self.hesapla(tarih, "2", "gun")
                self.assertIn(f"Son gün: {ham} (aday, {neden}", c.stdout)
                self.assertIn(f"uygulanıyorsa aday {sonraki}", c.stdout)
                c = self.hesapla(tarih, "2", "gun", "--ilk-is-gunu")
                self.assertIn(f"Son gün: {sonraki} (aday, ilk iş gününe taşındı)", c.stdout)
                self.assertIn(f"{ham} sonrası ilk iş günü", c.stdout)

    def test_yarim_gun_tam_tatil_sayilmaz(self):
        for tarih, son in (("18.03.2026", "19.03.2026"), ("27.10.2026", "28.10.2026"),
                           ("06.03.2027", "08.03.2027")):
            c = self.hesapla(tarih, "1", "gün", "--ilk-is-gunu")
            self.assertIn(f"Son gün: {son} (aday", c.stdout)
            self.assertIn("yarım gün, saat 13.00", c.stdout)

    def test_adli_tatil_sadece_uyari(self):
        for tarih, son in (("17.07.2026", "20.07.2026"), ("30.08.2026", "31.08.2026")):
            c = self.hesapla(tarih, "1", "gün", "--ilk-is-gunu")
            self.assertIn("adli tatil etkisini kontrol edin", c.stdout)
            self.assertIn(f"Son gün: {son}", c.stdout)
        c = self.hesapla("31.08.2026", "1", "gün")
        self.assertIn("Son gün: 01.09.2026 (aday)", c.stdout)

    def test_gecersiz_girdide_aday_yok(self):
        for girdi in ((), ("31.02.2026", "1", "gün"), ("11.03/2026", "2", "ay"),
                      ("01.04.2026", "0", "gün"), ("01.04.2026", "-1", "ay"),
                      ("01.04.2026", "1", "iş günü"), ("01.04.2026", "1.5", "ay"),
                      ("01.04.2026", "9999999", "yıl"), ("31.12.9999", "1", "gün"),
                      ("--kaydet", "5", "01.04.2026", "1", "gün"), ("--kay", "5")):
            with self.subTest(girdi=girdi):
                c = self.hesapla(*girdi)
                self.assertNotEqual(c.returncode, 0)
                self.assertNotIn("Son gün:", c.stdout)
                self.assertNotIn("Traceback", c.stderr)

    def test_tatil_verisi_olmayan_yil_is_gunu_sayilmaz(self):
        self.ekle(SURE, SATIR)
        eski = self.oku(SURE)
        self.yaz(TATIL, "\n".join(s for s in self.oku(TATIL).splitlines() if not s.startswith("| 2027 ")))
        c = self.hesapla("--kaydet", "5", "--ilk-is-gunu")
        self.assertEqual(c.returncode, 1)
        self.assertIn("2027 tatil verisi yok", c.stderr)
        self.assertIn("tatil etkisi kontrol edilmedi", c.stderr)
        self.assertEqual(self.oku(SURE), eski)

    def test_bozuk_tatil_tablosuyla_kaydetmez(self):
        asil = self.oku(TATIL)
        self.ekle(SURE, SATIR)
        for parca in ("23.04", "21.03", "15.12.2026", "https://", "Sabit yarım gün", "| 28.10"):
            self.yaz(TATIL, asil.replace(parca, "", 1))
            c = self.hesapla("--kaydet", "5")
            self.assertEqual(c.returncode, 1, parca)
            self.assertNotIn("Traceback", c.stderr)
            self.assertEqual(self.oku(SURE), SURE_BASLIK + SATIR)

    def test_on_izleme_kayit_ve_aktarma(self):
        satir = SATIR.replace("Örnek işlem", r"İşlem \| KANARYA").replace("Örnek dayanak", "[[not|KANARYA]]")
        once = (SURE_BASLIK + satir + SATIR).replace("\n", "\r\n").encode("utf-8-sig")
        p = self.kasa / SURE
        p.write_bytes(once)
        c = self.hesapla("--tablo")
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertIn("Satır 5", c.stdout)
        self.assertIn("Satır 6", c.stdout)
        self.assertNotIn("KANARYA", c.stdout + c.stderr)
        self.assertEqual(p.read_bytes(), once)
        c = self.hesapla("--kaydet", "5", "--ilk-is-gunu")
        self.assertEqual(c.returncode, 0, c.stderr)
        beklenen = once.replace(b"|  |", "| 04.01.2027 (aday, ilk iş gününe taşındı) |".encode(), 1).replace(
            b"dogrulanmadi", "dogrulanmadi (hesap: sure_hesapla.py, başlangıç + süre, 01.01.2027 sonrası ilk iş günü)".encode(), 1)
        self.assertEqual(p.read_bytes(), beklenen)
        self.assertEqual(self.hesapla("--kaydet", "5").returncode, 1)
        self.assertEqual(p.read_bytes(), beklenen)
        self.assertEqual(self.hesapla("--kaydet", "6").returncode, 0)
        self.ekle("50-takip/durusmalar.md", "| 05.01.2027 | 10.00 | 2026-002 | X | X | X | planlı |\n")
        c = calistir(self.kasa, "araclar/takvim.py")
        self.assertEqual(c.returncode, 0, c.stderr)
        ics = self.oku("50-takip/takvim.ics")
        self.assertEqual(ics.count("SUMMARY:ADAY son gün"), 2)
        self.assertIn("DTSTART;VALUE=DATE:20270104", ics)
        self.assertIn("DTSTART;VALUE=DATE:20270101", ics)
        self.assertIn("DTSTART:20270105T070000Z", ics)
        self.assertNotIn("KANARYA", ics)

    def test_yazilmamasi_gereken_satirlar(self):
        for eski, yeni in (("2026-001", "2026-001 (örnek)"), ("açık", "yapildi"),
                           ("açık", "tanımsız"), ("dogrulanmadi", "dogrulandi"),
                           ("dogrulanmadi", "dogrulanmadi (not)"), ("|  |", "| 01.01.2027 |"),
                           ("30.12.2026", "[teyit edilecek] (eski: 30.12.2026)"),
                           ("30.12.2026", "30.12.2026 veya 31.12.2026"), ("30.12.2026", "30/12.2026"),
                           ("Örnek dayanak", "[teyit edilecek]"), ("2 gün", "2 iş günü"),
                           ("2026-001", "KANARYA"), ("2 gün", "KANARYA")):
            with self.subTest(yeni=yeni):
                icerik = SURE_BASLIK + SATIR.replace(eski, yeni)
                self.yaz(SURE, icerik)
                c = self.hesapla("--kaydet", "5")
                self.assertEqual(c.returncode, 1, c.stderr)
                self.assertNotIn("KANARYA", c.stdout + c.stderr)
                self.assertEqual(self.oku(SURE), icerik)

    def test_bozuk_tablo_yazilmaz(self):
        for metin in (SURE_BASLIK + SATIR + "| eksik |\n", SURE_BASLIK + SATIR + SURE_BASLIK,
                      SURE_BASLIK.replace("Başlangıç", "Süre") + SATIR):
            self.yaz(SURE, metin)
            c = self.hesapla("--kaydet", "5")
            self.assertEqual(c.returncode, 1)
            self.assertEqual(self.oku(SURE), metin)

    def test_bag_uzerinden_okumaz_ve_yazmaz(self):
        self.ekle(SURE, SATIR)
        asil = self.tmp / "asil.md"
        p = self.kasa / SURE
        p.rename(asil)
        try:
            p.symlink_to(asil)
        except (OSError, NotImplementedError):
            self.skipTest("Simgesel bağ kurulamıyor")
        for args in (("--tablo",), ("--kaydet", "5")):
            c = self.hesapla(*args)
            self.assertEqual(c.returncode, 1)
            self.assertNotIn("Satır 5", c.stdout + c.stderr)
        self.assertEqual(asil.read_text(encoding="utf-8"), SURE_BASLIK + SATIR)

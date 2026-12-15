"""Geçici kasada kurgusal emsal notlarıyla aday arama testleri."""
from __future__ import annotations

from yardimci import GeciciKasa, calistir

DIZIN = "30-bilgi/emsal/"
ROL = ("--taraf", "kiraya veren", "--karsi-taraf", "kiracı")


class EmsalBul(GeciciKasa):
    def not_ac(self, ad, sira=1, yon="kiraya veren lehine", **alanlar):
        bilgi = {
            "tur": "emsal", "mahkeme": "Test", "daire": "Deneme",
            "esas_no": f"0000/{sira}", "karar_no": f"0000/{sira}",
            "karar_tarihi": "2000-01-01", "kaynak": "Kurgusal test",
            "dogrulama": "dogrulanmadi", "konu": "İhtiyaç nedeniyle tahliye", "yon": yon,
        }
        bilgi.update(alanlar)
        metin = "---\n" + "".join(f"{k}: {v}\n" for k, v in bilgi.items()) + "---\n"
        return self.yaz(DIZIN + ad + ".md", metin + "# Deneme\nGizli test içeriği.\n")

    def ara(self, *args, kod=0):
        c = calistir(self.kasa, "araclar/emsal_bul.py", *args)
        s = c.stdout + c.stderr
        self.assertEqual(c.returncode, kod, s)
        self.assertNotIn("Traceback", s)
        self.assertNotIn("Gizli test içeriği", s)
        return s

    def test_ornekler_ve_diger_klasorler_kapsam_disi(self):
        self.yaz("10-dosyalar/2026-000/dosya.md", "İhtiyaç tahliye")
        self.yaz("30-bilgi/konular/test.md", "İhtiyaç tahliye")
        self.not_ac("_ornek-deneme")
        self.assertIn("aday grubu sayısı 0", self.ara("ihtiyaç tahliye"))

    def test_rol_karma_ve_belirsiz(self):
        self.not_ac("a")
        self.not_ac("b", 2, "Kiracı lehine")
        self.not_ac("c", 3, "karma")
        self.not_ac("d", 4, "davacı")
        s = self.ara("ihtiyac tahliye", *ROL)
        for etiket, ad in zip(("Taraf lehine", "Karşı taraf lehine", "Karma", "Yön incelenmeli"), "abcd"):
            self.assertIn(ad + ".md", s.split(etiket + " (1)\n")[1].splitlines()[0])
        self.assertIn("tam metin doğrulanmadı", s)

    def test_karsi_taraf_tahmin_edilmez(self):
        self.not_ac("aday", yon="kiracı lehine")
        s = self.ara("tahliye", "--taraf", "kiraya veren")
        self.assertIn("Yön incelenmeli", s)
        self.assertNotIn("Karşı taraf lehine", s)

    def test_turkce_ek_ve_govde(self):
        p = self.not_ac("aday", konu="TANIĞIN beyanı")
        self.ekle(DIZIN + p.name, "Sözleşmenin feshi tartışılıyor.")
        self.assertIn("aday.md", self.ara("tanık sözleşme"))
        self.assertNotIn("aday.md", self.ara("tanık kira"))
        self.assertNotIn("aday.md", self.ara("mahkeme"))

    def test_baglayici_sozcukler_iki_yonu_daraltmaz(self):
        self.not_ac("a", konu="İhtiyaç ve tahliye")
        self.not_ac("b", 2, "kiracı lehine")
        s = self.ara("İhtiyaç nedeniyle tahliye", *ROL)
        self.assertIn("aday grubu sayısı 2", s)
        self.assertIn("Genel bağlayıcı", s)
        self.assertNotIn("a.md", self.ara("ihtiyaç yokluğu"))
        self.ara("ve ile", kod=2)

    def test_sayilar_on_ekle_eslesmez(self):
        self.not_ac("sayi", konu="Test 10001")
        self.assertNotIn("sayi.md", self.ara("1000"))

    def test_esas_ve_karar_birebir_eslesir(self):
        self.not_ac("a")
        self.not_ac("b", 10)
        self.not_ac("c", karar_no="0000/2")
        s = self.ara("--esas", "0000/1", "--karar", "0000/1")
        self.assertIn("a.md", s)
        self.assertNotIn("b.md", s)
        self.assertNotIn("c.md", s)

    def test_farkli_daireler_birlesmez(self):
        self.not_ac("a")
        self.not_ac("b", daire="Başka")
        self.assertIn("aday grubu sayısı 2", self.ara("tahliye"))

    def test_eksik_kunyeler_birlesmez(self):
        for a in ("a", "b"):
            self.not_ac(a, esas_no="bilinmiyor")
        self.assertIn("aday grubu sayısı 2", self.ara("tahliye"))

    def test_celisen_not_terim_disinda_da_bulunur(self):
        self.not_ac("a")
        self.not_ac("b", konu="Farklı başlık", karar_tarihi="2001-01-01")
        s = self.ara("tahliye", *ROL)
        self.assertIn("aday grubu sayısı 1", s)
        self.assertIn("Yön incelenmeli", s)
        self.assertIn("Notlar uyuşmuyor", s)
        self.assertIn("b.md", s)

    def test_celisen_yon_tek_tarafa_yazilmaz(self):
        self.not_ac("a")
        self.not_ac("b", yon="kiracı lehine")
        s = self.ara("tahliye", *ROL)
        self.assertNotIn("lehine", s)
        self.assertIn("Notlar uyuşmuyor", s)

    def test_onceki_dogrulama_yeni_onay_sayilmaz(self):
        p = self.not_ac("a", dogrulama="dogrulandi", dogrulama_tarihi="2001-01-01")
        once = (p.stat().st_mtime_ns, p.read_bytes())
        self.not_ac("b", 2, dogrulama="dogrulandi", dogrulama_tarihi="1999-01-01")
        s = self.ara("tahliye")
        self.assertEqual(s.count("Önceki doğrulama kaydı var"), 1)
        self.assertEqual(s.count("Doğrulama kaydı eksik"), 1)
        self.assertIn("tam metin doğrulanmadı", s)
        self.assertEqual(once, (p.stat().st_mtime_ns, p.read_bytes()))

    def test_sinir_her_yonde_ayri(self):
        self.not_ac("eski")
        self.not_ac("yeni", 2, karar_tarihi="2002-01-01")
        self.not_ac("karsi", 3, "kiracı lehine")
        s = self.ara("tahliye", *ROL, "--sinir", "1")
        self.assertIn("yeni.md", s)
        self.assertIn("karsi.md", s)
        self.assertNotIn("eski.md", s)
        self.assertIn("Gösterilmeyen", s)

    def test_gecersiz_istek(self):
        for args in ((), ("--esas", "1"), ("???",), ("test", "--sinir", "0"),
                     ("test", "--taraf", "KİRACI", "--karsi-taraf", "kiracı")):
            self.ara(*args, kod=2)

    def test_bozuk_not_kismi_taramadir(self):
        self.not_ac("a")
        self.yaz(DIZIN + "bozuk.md", "test")
        s = self.ara("tahliye", kod=1)
        self.assertIn("Kısmi tarama", s)
        self.assertIn("a.md", s)

    def test_baglantiyi_izlemez(self):
        dis = self.not_ac("dis")
        dis = dis.rename(self.tmp / "dis.md")
        try:
            (self.kasa / DIZIN / "bag.md").symlink_to(dis)
        except OSError:
            self.skipTest("Simgesel bağ kurulamıyor")
        s = self.ara("tahliye", kod=1)
        self.assertNotIn("bag.md", s)
        self.assertIn("aday grubu sayısı 0", s)

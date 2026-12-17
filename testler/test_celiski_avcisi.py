"""Kurgusal, maskeli metinler ve kullanıcının kasasından bağımsız geçici dosyalar."""
from __future__ import annotations

import os

from yardimci import GeciciKasa, calistir

BETIK = "araclar/celiski_avcisi.py"
DOSYA = "10-dosyalar/_ornek-2026-880-kurgusal"
KART = DOSYA + "/dosya.md"
MASKELI = DOSYA + "/belgeler/maskeli/"
BILGI = "---\ntur: dosya\ndosya_no: 2026-880\ngizlilik: standart\n---\n"
A, B = "dilekce.md", "tanik.txt"


class CeliskiAvcisi(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, BILGI)
        self.yaz(MASKELI + A, "Kurgusal dilekçe\nAnahtar teslim edildi.")
        self.yaz(MASKELI + B, "Kurgusal tanık\n\nAnahtar teslim edilmedi.")

    def calis(self, *adlar, kod=1, dosya=DOSYA):
        c = calistir(self.kasa, BETIK, dosya, *adlar)
        self.assertEqual(c.returncode, kod, c.stderr + c.stdout)
        if kod == 2:
            self.assertEqual(c.stdout, "")
            self.assertNotIn("Traceback", c.stderr)
            self.assertNotIn("kurgusal", c.stderr)
        return c.stdout

    def karsilastir(self, a, b, kod=1):
        self.yaz(MASKELI + A, a)
        self.yaz(MASKELI + B, b)
        return self.calis(A, B, kod=kod)

    def test_ornek(self):
        c = calistir(self.kasa, BETIK, "--ornek")
        self.assertEqual(c.returncode, 1)
        self.assertIn("Aday: 3", c.stdout)
        for ad in ("Tarih", "Tutar", "İfade"):
            self.assertIn(ad + " farkı", c.stdout)

    def test_satirlar_ve_salt_okuma(self):
        ilk = (self.kasa / MASKELI / A).read_bytes()
        r = self.calis(A, B)
        self.assertIn("B1 · satır 2 → teslim edildi", r)
        self.assertIn("B2 · satır 3 → teslim edilmedi", r)
        self.assertEqual(ilk, (self.kasa / MASKELI / A).read_bytes())
        self.assertNotIn("Anahtar", r)
        self.assertNotIn(B, r)

    def test_esdeger_tarih_ve_kurus(self):
        r = self.karsilastir("Depozito: 15.000,5 TL. Anahtar 1-12-2026 tarihinde teslim edildi.",
                             "Depozito: ₺15000,50. Anahtar 2026-12-01'de teslim edildi.", 0)
        self.assertIn("Karşılaştırılan alan: 3", r)
        self.assertIn("Aday: 0", r)

    def test_tarih_alani_ve_beyan(self):
        r = self.karsilastir("**ANAHTAR TESLİM TARİHİ:** 01/02/2026",
                             "Tanık: Anahtar 3 Şubat 2026'da teslim edildi.")
        self.assertIn("01.02.2026", r)
        self.assertIn("03.02.2026", r)

    def test_ayni_olay_farkli_tutar(self):
        r = self.karsilastir("Mart kirası 2026-03-01 tarihinde 9.000 TL ödendi.",
                             "Mart kirası 01.03.2026 tarihinde 9000,01 TL ödendi.")
        self.assertIn("Tutar farkı", r)
        self.assertIn("9.000,01 TL", r)
        self.assertNotIn("Tarih farkı", r)

    def test_ozne_donem_ve_islem_ayri(self):
        r = self.karsilastir("[KİŞİ_1] senedi imzaladı. Mart kirası 100 TL. Ödeme tarihi: 01.05.2026",
                             "[KİŞİ_2] senedi imzalamadı. Nisan kirası 200 TL. Teslim tarihi: 02.05.2026", 0)
        self.assertIn("ortak alan bulunamadı", r)

    def test_iki_inkar_ve_farkli_gun(self):
        self.karsilastir("Kira 01.03.2026'da ödenmedi. Tutanak 01.03.2026'da imzalandı.",
                         "Kira 02.03.2026'da ödenmedi. Tutanak 02.03.2026'da imzalanmadı.", 0)

    def test_sorular_belirsiz_bicimler_ve_gecersiz_gun(self):
        self.karsilastir("Kira 12.50 TL. Tahliye tarihi: 31.02.2026. Tutanak imzalandı? Kira yaklaşık 300 TL.",
                         "Kira 50 TL. Tahliye tarihi: 01.03.2026. Tutanak imzalanmadı.", 0)

    def test_cok_degerli_alan_secmez(self):
        r = self.karsilastir("Aidat: 10 TL.\nAidat: 20 TL.", "Aidat: 30 TL.")
        self.assertIn("atlanan: 1", r)
        self.assertIn("Aday: 0", r)

    def test_udf_ve_uc_belge(self):
        self.yaz(MASKELI + "ek.udf", "<template><content>Kurgusal\n\n\nAnahtar teslim edildi.</content></template>")
        r = self.calis(A, B, "ek.udf")
        # UDF okuyucusu art arda boş satırları tek boş satıra indirir.
        self.assertIn("B3 · satır 3 → teslim edildi", r)
        self.assertIn("çıkarılan metne", r)
        self.assertIn("Aday: 1", r)

    def test_hassas_yalniz_maskeli(self):
        self.yaz(KART, BILGI.replace("standart", "hassas"))
        self.yaz(DOSYA + "/belgeler/asil.txt", "Gizli kayıt")
        self.calis(A, B)
        self.calis(A, "asil.txt", kod=2)
        self.calis(A, "../asil.txt", kod=2)

    def test_kunye_ve_gizlilik(self):
        for on in ("", BILGI.replace("880", "881"), BILGI.replace("standart", "yerel"),
                   BILGI.replace("standart", "gizli"), BILGI.replace("standart", "standart\ngizlilik: yerel")):
            self.yaz(KART, on)
            self.calis(A, B, kod=2)

    def test_yol_ve_baglar(self):
        kok = self.kasa / MASKELI
        (kok / "bag.md").symlink_to(kok / A)
        os.link(kok / A, kok / "sert.md")
        self.yaz(MASKELI + "anahtar.json.txt", "Gizli kayıt")
        for ad in ("bag.md", "sert.md", "anahtar.json.txt", str(kok / B), "../tanik.txt"):
            self.calis(B, ad, kod=2)

    def test_secim_hatasinda_kismi_rapor_yok(self):
        for ad, metin in (("bos.md", "  "), ("ek.pdf", "PDF"), ("bozuk.udf", "X"),
                          ("uzun.txt", "x" * 200000), ("komut.txt", "\x1b[0m")):
            self.yaz(MASKELI + ad, metin)
            self.calis(A, B, ad, kod=2)
        self.calis(A, kod=2)
        self.calis(A, A, kod=2)

    def test_kapsam_ve_sinir(self):
        r = self.karsilastir("\n".join(f"Kalem {i}: 1 TL." for i in range(60)),
                             "\n".join(f"Kalem {i}: 2 TL." for i in range(60)))
        self.assertIn("Aday: 60", r)
        self.assertEqual(r.count("Tutar farkı"), 50)

    def test_dilekce_dili_ve_cekim(self):
        r = self.karsilastir("Mart kirası 1.000 TL olarak ödenmiştir.", "Mart kirası 1000 TL ödenmedi.")
        self.assertIn("→ ödenmiştir", r)
        self.assertIn("→ ödenmedi", r)
        self.karsilastir("Anahtar teslim edilmiştir.", "Anahtar teslim edildi.", 0)
        self.karsilastir("Kira 01.05.2026'da ödenmemiştir.", "Kira 02.05.2026'da ödenmemiştir.", 0)

    def test_ayrik_binlik_son_gruba_indirilmez(self):
        r = self.karsilastir("Kira: 12 500 TL.", "Kira: 12 600 TL.", 0)
        self.assertIn("ortak alan bulunamadı", r)

    def test_taksit_numarasi_cumle_sonu_degil(self):
        self.karsilastir("1. taksit: 500 TL.", "2. taksit: 600 TL.", 0)
        self.karsilastir("1. taksit: 500 TL.", "Birinci taksit: 600 TL.")
        self.karsilastir("3. senet imzalandı.", "4. senet imzalanmadı.", 0)

    def test_saat_ve_dakika(self):
        r = self.karsilastir("Anahtar 12 Mart 2026 saat 09.15’te teslim edildi.",
                             "Anahtar 12.03.2026 tarihinde saat 10:30’da teslim edilmiştir.")
        self.assertIn("Saat farkı", r)
        self.assertIn("09:15", r)
        self.assertIn("10:30", r)
        self.assertNotIn("Tarih farkı", r)

    def test_saat_sinirlari(self):
        for a, b in (("saat 9.05", "09:05"), ("saat 25.61", "saat 22.45"),
                     ("saat 10:00 ve 11:00", "saat 12:00"), ("09:30 civarında", "10:00"),
                     ("saat 08:00-09:00", "saat 08:00-10:00")):
            self.karsilastir(f"Araç {a} geldi.", f"Araç {b} geldi.", 0)

    def test_birden_cok_alan_ayni_olay(self):
        r = self.karsilastir("Mart ayına ait kira bedeli 12.03.2026 tarihinde 9.000 TL olarak ödenmiştir.",
                             "Mart kirası 14 Mart 2026 tarihinde 8.000 TL ödendi.")
        self.assertIn("Birlikte değişen alanlar", r)
        self.assertIn("12.03.2026", r)
        self.assertIn("8.000,00 TL", r)
        self.assertIn("Aday: 1", r)

    def test_coklu_fark_ayri_islemleri_birlestirmez(self):
        for konu in ("Ödeme", "Kira", "Borç"):
            self.karsilastir(f"{konu} 10 Mart 2026 tarihinde 100 TL ödendi.",
                             f"{konu} 20 Mart 2026 tarihinde 200 TL ödendi.", 0)
        self.karsilastir("Mart kirası 11 Mart 2026 tarihinde 900 TL ödendi.",
                         "Mart kirası 12 Mart 2026 tarihinde 700 TL ödenmedi.", 0)

    def test_turkce_kira_donemi(self):
        r = self.karsilastir("Mart ayına ait kira bedeli ödenmiştir.", "Mart kirası ödenmedi.")
        self.assertIn("İfade farkı", r)
        self.karsilastir("2025 Mart ayı kira bedeli ödendi.", "2026 Mart kirası ödenmedi.", 0)
        self.karsilastir("Nisan kirası ödendi.", "Mart kirası ödenmedi.", 0)
        self.karsilastir("Mart kira artışı ödendi.", "Mart kirası ödenmedi.", 0)

    def test_belge_ici_gorunur(self):
        r = self.karsilastir("Senet imzalandı.\nSenet imzalanmadı.", "Kurgusal ek.")
        self.assertIn("Belge içi", r)
        self.assertIn("B1 · satır 1 → imzalandı", r)
        self.assertIn("B1 · satır 2 → imzalanmadı", r)
        self.assertIn("Aday: 0", r)

    def test_tek_belge(self):
        self.yaz(MASKELI + A, "Mart aidatı 100 TL.\nMart aidatı 150 TL.")
        c = calistir(self.kasa, BETIK, "--belge-ici", DOSYA, "--", A)
        self.assertEqual(c.returncode, 1, c.stderr)
        self.assertIn("Belge içi", c.stdout)
        self.assertNotIn("ortak alan bulunamadı", c.stdout)
        self.yaz(KART, BILGI.replace("standart", "yerel"))
        c = calistir(self.kasa, BETIK, "--belge-ici", DOSYA, "--", A)
        self.assertEqual(c.returncode, 2)
        self.assertEqual(c.stdout, "")

    def test_cok_degerli_belge_diger_ikisini_engellemez(self):
        self.yaz(MASKELI + A, "Aidat: 10 TL.\nAidat: 20 TL.")
        self.yaz(MASKELI + B, "Aidat: 30 TL.")
        self.yaz(MASKELI + "makbuz.txt", "Aidat: 40 TL.")
        r = self.calis(A, B, "makbuz.txt")
        self.assertIn("Belge içi", r)
        self.assertIn("Aday: 1", r)
        self.assertIn("B3 · satır 1 → 40,00 TL", r)

    def test_guvenli_satir_birlestirme(self):
        r = self.karsilastir("Kurgusal\nAnahtar 12 Mart 2026 tarihinde\nteslim edilmiştir.",
                             "Anahtar 14 Mart 2026 tarihinde teslim edildi.")
        self.assertIn("B1 · satır 2–3", r)
        self.karsilastir("Anahtar\n\nTeslim edildi.", "Anahtar teslim edilmedi.", 0)

    def test_kopya_ve_ayni_yon(self):
        self.karsilastir("Mart ayı kira bedeli ödenmiştir.\nMart kirası ödendi.", "Kurgusal ek.", 0)
        self.karsilastir("Kira: 1.200,5 TL.\nKira: 1200,50 TL.", "Kurgusal ek.", 0)

    def test_dolayli_anlatim_ve_inkar(self):
        r = self.karsilastir("Tanık, anahtarın teslim edildiğini beyan etti.\n"
                             "Davacı, sözleşmenin imzalanmadığını bildirmiştir.",
                             "Anahtar teslim edilmedi.\nSözleşme imzalandı.")
        self.assertIn("Aday: 2", r)
        self.assertIn("teslim edildiğini (aktarım)", r)
        self.assertIn("imzalanmadığını (aktarım)", r)

    def test_aktarimi_inkar_ve_duyum_ayri(self):
        for son in ("beyan etmedi", "duydu", "iddia ediyor", "söyledi mi?", "söylemedi"):
            self.karsilastir(f"Tanık, anahtarın teslim edildiğini {son}.", "Anahtar teslim edilmedi.", 0)
        self.karsilastir("Tanık, [KİŞİ_1] tarafından senedin imzalandığını söyledi.",
                         "Senet imzalanmadı.", 0)

    def test_aktarimda_tarih(self):
        r = self.karsilastir("Tanık, anahtarın 12 Mart 2026 tarihinde teslim edildiğini söyledi.",
                             "Anahtar teslim tarihi: 14.03.2026")
        self.assertIn("Tarih farkı", r)
        self.assertIn("12.03.2026 (aktarım)", r)

    def test_saat_alani(self):
        r = self.karsilastir("Anahtar teslim saati: 11.15", "Anahtar saat 12:15’te teslim edildi.")
        self.assertIn("Saat farkı", r)
        self.assertIn("11:15", r)

    def test_coklu_belge_ici_ve_kismi_eslesme(self):
        a = "Mart kirası 01.03.2026 tarihinde 100 TL ödendi."
        b = "Mart kirası 02.03.2026 tarihinde 120 TL ödendi."
        r = self.karsilastir(a + "\n" + b, "Kurgusal ek.")
        self.assertIn("Birlikte değişen alanlar", r)
        self.yaz(MASKELI + A, a)
        self.yaz(MASKELI + B, b)
        self.yaz(MASKELI + "ek.txt", b.replace("120", "130"))
        r = self.calis(A, B, "ek.txt")
        self.assertIn("Birlikte değişen alanlar", r)
        self.assertIn("B1 · satır 1 → 01.03.2026 · 100,00 TL", r)
        self.assertIn("Tutar farkı", r)

    def test_ayri_gun_saat_ve_inkar_karistirilmaz(self):
        self.karsilastir("Araç 01.03.2026 saat 08:30 geldi.", "Araç 02.03.2026 saat 09:00 geldi.", 0)
        self.karsilastir("Araç saat 08:30 geldi.", "Araç saat 09:00 gelmedi.", 0)

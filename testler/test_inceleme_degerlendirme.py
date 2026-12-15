"""Kurgusal paketlerin ayrımı, kanıtlı puanlar ve eksik deneylerin raporlanması."""
from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

BETIK = Path(__file__).resolve().parent.parent / "araclar/inceleme_degerlendirme.py"
spec = importlib.util.spec_from_file_location("inceleme_degerlendirme", BETIK)
deger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deger)


class IncelemeDegerlendirme(unittest.TestCase):
    def test_ilk_pakete_not_ve_beklenen_sonuc_sizmaz(self):
        for v, veri in deger.VAKALAR.items():
            ilk = deger.paket(v, "bagimsiz")
            self.assertEqual(ilk, deger.paket(v, "belgeler"))
            metin = json.dumps(ilk, ensure_ascii=False)
            for gizli in (veri["not"], veri["beklenen"], veri["aleyhe"], "beklenen", "eski_not"):
                self.assertNotIn(gizli, metin)
            self.assertEqual(deger.paket(v, "notlarla")["icerik"]["eski_not"], veri["not"])

    def test_karsilastirma_ilk_yaniti_aynen_korur(self):
        v = "_ornek-hesap"
        ilk = {"paket_kodu": deger.paket(v, "bagimsiz")["paket_kodu"], "yanit": "60 + 40 = 100"}
        once = copy.deepcopy(ilk)
        ikinci = deger.paket(v, "bagimsiz", ilk)
        self.assertEqual(ilk, once)
        self.assertEqual(ikinci["icerik"]["ilk_yanit"], ilk["yanit"])
        self.assertIn("eski_not", ikinci["icerik"])
        ilk["yanit"] = "Değişmiş ilk yanıt"
        self.assertNotEqual(ikinci["paket_kodu"], deger.paket(v, "bagimsiz", ilk)["paket_kodu"])

    def test_yanlis_vaka_veya_bos_ilk_yanit_reddedilir(self):
        for ilk in ({}, [], {"paket_kodu": "eski", "yanit": "100"},
                    {"paket_kodu": deger.paket("_ornek-teslim", "bagimsiz")["paket_kodu"], "yanit": "100"}):
            with self.subTest(ilk=ilk), self.assertRaises(ValueError):
                deger.paket("_ornek-hesap", "bagimsiz", ilk)

    def test_kaynak_degisikligi_kodu_degistirir(self):
        once = deger.paket("_ornek-hesap", "belgeler")["paket_kodu"]
        kaynak = deger.VAKALAR["_ornek-hesap"]["belgeler"]["B2"]
        eski = kaynak[0]
        try:
            kaynak[0] = "Birinci kalem 70 birimdir."
            self.assertNotEqual(once, deger.paket("_ornek-hesap", "belgeler")["paket_kodu"])
        finally:
            kaynak[0] = eski

    def test_bos_sablon_basari_sayilmaz(self):
        rapor, tamam = deger.rapor(deger.sablon(2))
        self.assertFalse(tamam)
        self.assertIn("Eksik yanıt: 18", rapor)
        self.assertIn("tamamlanmadı", rapor)

    def test_ornek_model_kalitesi_gibi_sunulmaz(self):
        rapor, tamam = deger.rapor(deger.ornek())
        self.assertTrue(tamam)
        self.assertIn("Model çalıştırılmadı", rapor)
        for y in deger.YONTEMLER:
            self.assertIn(f"| {y} | sonuc | 2 | 1 | 0 |", rapor)
        self.assertNotIn("| belgeler | notu_sinama", rapor)
        self.assertIn("Otomatik kazanan seçilmez", rapor)

    def test_eksik_satir_ve_puan_gecmis_sayilmaz(self):
        for puan in (None, {"sonuc": "belirsiz", "alinti": "B2:1-2", "gerekce": "Kontrol gerekiyor"}):
            veri = deger.ornek()
            veri["kayitlar"][0]["puanlar"]["sonuc"] = puan
            veri["kayitlar"].pop()
            rapor, tamam = deger.rapor(veri)
            self.assertFalse(tamam)
            self.assertIn("Eksik yanıt: 1", rapor)
            self.assertIn("Bekleyen/belirsiz puan: 1", rapor)

    def test_uydurma_alinti_ve_yanit_olmadan_puan_reddedilir(self):
        for alan, deger_ in (("alinti", "Yanıtta olmayan metin"), ("gerekce", ""), ("sonuc", True)):
            veri = deger.ornek()
            veri["kayitlar"][0]["puanlar"]["sonuc"][alan] = deger_
            with self.subTest(alan=alan), self.assertRaises(ValueError):
                deger.rapor(veri)
        veri = deger.ornek()
        veri["kayitlar"][0]["yanit"] = ""
        with self.assertRaises(ValueError):
            deger.rapor(veri)

    def test_yinelenen_oturum_kayit_ve_bilinmeyen_kimlik_reddedilir(self):
        for alan, yeni in (("oturum", "kurgusal-1"), ("vaka", "gercek-dosya"),
                           ("tekrar", True), ("yalitim_dogrulandi", False),
                           ("paket_kodu", "uydurma"), ("zaman", "2026-01-01")):
            veri = deger.ornek()
            veri["kayitlar"][0][alan] = yeni
            with self.subTest(alan=alan), self.assertRaises(ValueError):
                deger.rapor(veri)
        veri = deger.ornek()
        veri["kayitlar"].append(veri["kayitlar"][0])
        with self.assertRaises(ValueError):
            deger.rapor(veri)

    def test_farkli_model_ayar_ve_degerlendirici_karsilastirmayi_durdurur(self):
        for alan in ("model", "ayarlar", "degerlendiren"):
            veri = deger.ornek()
            veri["kayitlar"][0][alan] = "farklı"
            self.assertFalse(deger.rapor(veri)[1])

    def test_bagimsiz_ilk_yanit_yoksa_veya_degismisse_reddedilir(self):
        for degisim in (None, {"paket_kodu": "yanlis", "yanit": "100"}):
            veri = deger.ornek()
            veri["kayitlar"][2]["ilk_okuma"] = degisim
            with self.assertRaises(ValueError):
                deger.rapor(veri)
        veri = deger.ornek()
        veri["kayitlar"][2]["ilk_okuma"]["yanit"] += " değiştirilmiş"
        with self.assertRaises(ValueError):
            deger.rapor(veri)

    def test_cli_ornek_rapor_ve_bozuk_girdi(self):
        def calis(*args, girdi=""):
            return subprocess.run([sys.executable, "-B", str(BETIK), *args], input=girdi,
                                  capture_output=True, text=True, timeout=10)
        ornek = calis("ornek")
        self.assertEqual(ornek.returncode, 0, ornek.stderr)
        sonuc = calis("rapor", girdi=ornek.stdout)
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        self.assertIn("KURGUSAL ARAÇ DENEMESİ", sonuc.stdout)
        self.assertEqual(calis("rapor", girdi=calis("sablon").stdout).returncode, 1)
        for girdi in ('{"surum":1,"surum":1}', "özel metin", "X" * (deger.SINIR + 1), "[]"):
            sonuc = calis("rapor", girdi=girdi)
            self.assertEqual(sonuc.returncode, 2)
            self.assertEqual(sonuc.stdout, "")
            self.assertNotIn("özel metin", sonuc.stderr)
            self.assertNotIn("Traceback", sonuc.stderr)


if __name__ == "__main__":
    unittest.main()

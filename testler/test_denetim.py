"""Denetim (araclar/denetle.py) ve oturum başı (araclar/oturum_basi.py) testleri.

    python3 -m unittest discover -s testler

Yalnızca standart kütüphaneyi kullanır. Her test deponun şablon hâline indirgenmiş geçici
bir kopyasında çalışır (yardimci.py) ve takip tablolarını kendisi yazar; asıl depoya ve
müvekkil klasörlerine dokunmaz, büronun gerçek kayıtlarından etkilenmez.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from yardimci import DURUSMA_BASLIK, SURE_BASLIK, GeciciKasa, calistir

BUGUN = "2026-02-01"
KONU = "---\ntur: konu\nalan: x\nguncelleme: 2026-01-01\n---\n"
# Sağlaması tutan, kurgusal T.C. kimlik numarası
TC = "10000000146"


class Kasa(GeciciKasa):
    """Takip tablolarını sabit içerikle başlatır; testler kopyadaki veriye bağlı kalmaz."""

    def setUp(self) -> None:
        super().setUp()
        self.sureler()
        self.durusmalar()

    def sureler(self, *satirlar: str) -> None:
        self.yaz("50-takip/sureler.md", SURE_BASLIK + "".join(s + "\n" for s in satirlar))

    def durusmalar(self, *satirlar: str) -> None:
        self.yaz("50-takip/durusmalar.md", DURUSMA_BASLIK + "".join(s + "\n" for s in satirlar))

    def denetle(self, bugun: str = BUGUN) -> subprocess.CompletedProcess:
        return calistir(self.kasa, "araclar/denetle.py", "--bugun", bugun)

    def oturum(self, *arg: str, bugun: str = BUGUN) -> subprocess.CompletedProcess:
        return calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", bugun, *arg)

    def konu(self, ad: str, govde: str) -> None:
        self.yaz(f"30-bilgi/konular/{ad}.md", KONU + govde)
        self.ekle("30-bilgi/dizin.md", f"\n[[{ad}]]\n")


def satir(dosya: str = "2026-011", son: str = "15.01.2026", dogrulama: str = "dogrulandi", durum: str = "acik") -> str:
    return f"| {dosya} | Test | 01.01.2026 | x | {son} | dayanak | {dogrulama} | {durum} |"


class TabloAyristirma(Kasa):
    """#42: hücre sayısı tutmayan satır sessizce atlanmaz; biçim farkları süreyi gizlemez."""

    def test_bes_bicimde_gecmis_sure_gorunur(self) -> None:
        bicimler = {
            "takma adlı bağlantı": "| [[2026-011-kira|2026-011]] | Test | 01.01.2026 | x | 15.01.2026 | dayanak | dogrulandi | acik |",
            "kaçışlı çizgi": "| 2026-011 | Test A\\|B | 01.01.2026 | x | 15.01.2026 | dayanak | dogrulandi | acik |",
            "sonda boşluk": satir() + " ",
            "girinti": " " + satir(),
            "baştaki çizgi yok": satir()[2:],
        }
        for ad, s in bicimler.items():
            with self.subTest(ad):
                self.sureler(s)
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertIn("15.01.2026 GEÇMİŞ", c.stdout)
                self.assertNotIn("okunamayan satır", c.stdout)
                self.assertIn("GEÇMİŞ (15.01.2026)", self.oturum().stdout)

    def test_eksik_hucreli_satir_hata_olur_ve_ozette_en_ustte(self) -> None:
        self.sureler(
            satir("2026-012", "20.01.2026"),
            "| 2026-011 | Test | 01.01.2026 | 15.01.2026 | dayanak | dogrulandi | acik |",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertIn("50-takip/sureler.md: okunamayan satır 6", c.stdout)
        o = self.oturum().stdout.splitlines()
        self.assertTrue(o[1].startswith("UYARI: 50-takip/sureler.md içinde okunamayan satır var (satır 6)"), o)
        self.assertTrue(any("GEÇMİŞ (20.01.2026): 2026-012" in s for s in o))

    def test_durusma_tablosunda_okunamayan_satir(self) -> None:
        self.durusmalar("| 03.02.2026 | 10.00 | 2026-011 | Mahkeme | planli |")
        self.assertIn("50-takip/durusmalar.md: okunamayan satır", self.denetle().stdout)
        self.assertIn("UYARI: 50-takip/durusmalar.md içinde okunamayan satır", self.oturum().stdout)

    def test_bos_satir_ve_ayirici_okunamayan_sayilmaz(self) -> None:
        self.sureler("| | | | | | | | |", "|---|---|---|---|---|---|---|---|", satir(son="20.02.2026"))
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("okunamayan", c.stdout)

    def test_degismis_baslik_bildirilir(self) -> None:
        self.yaz(
            "50-takip/sureler.md",
            "| Dosya | İşlem | Son gün | Dayanak | Doğrulama | Hal |\n|---|---|---|---|---|---|\n"
            "| 2026-011 | Test | 15.01.2026 | d | dogrulandi | acik |\n",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertIn("beklenen sütun yok: Durum", c.stdout)
        self.assertIn("beklenen sütun yok (Durum)", self.oturum().stdout)


class DurumDegerleri(Kasa):
    """#43, #17: durum sadeleştirilerek karşılaştırılır; küme dışı değer hatadır."""

    def test_yazim_farklari_acik_sayilir(self) -> None:
        for durum in ("açık", "Acik", "AÇIK", "`acik`", " acik "):
            with self.subTest(durum):
                self.sureler(satir(durum=durum))
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertIn("GEÇMİŞ", c.stdout)
                self.assertNotIn("tanımsız durum", c.stdout)
                self.assertIn("GEÇMİŞ (15.01.2026)", self.oturum().stdout)

    def test_kapali_durumlar_denetlenmez(self) -> None:
        self.sureler(*(satir(f"2026-02{i}", durum=d) for i, d in enumerate(("yapildi", "Yapıldı", "kacti", "kaçtı", "dustu", "düştü"))))
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("süre:", c.stdout)
        self.assertNotIn("2026-02", self.oturum().stdout)

    def test_tanimsiz_durum_hata_ve_sure_yine_gorunur(self) -> None:
        self.sureler(satir(durum="bekliyor"), satir("2026-012", durum=""))
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertIn("2026-011 / Test: tanımsız durum 'bekliyor'", c.stdout)
        self.assertIn("2026-012 / Test: tanımsız durum ''", c.stdout)
        o = self.oturum().stdout
        self.assertIn("GEÇMİŞ (15.01.2026): 2026-011: Test [tanımsız durum: 'bekliyor']", o)

    def test_durusma_durumlari(self) -> None:
        self.durusmalar(
            "| 03.02.2026 | 10.00 | 2026-031 | M | Ön inceleme | - | Planlı |",
            "| 04.02.2026 | 10.00 | 2026-032 | M | Tahkikat | - | ertelendi |",
            "| 05.02.2026 | 10.00 | 2026-033 | M | Tahkikat | - | iptal |",
            "| 06.02.2026 | 10.00 | 2026-034 | M | Karar | - | belli değil |",
            "| 10.01.2026 | 10.00 | 2026-035 | M | Karar | - | planlı |",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertIn("duruşma: 2026-034: tanımsız durum 'belli değil'", c.stdout)
        self.assertIn("duruşma: 2026-035: 10.01.2026 geçmiş ama durum 'planli'", c.stdout)
        self.assertNotIn("2026-031: tanımsız", c.stdout)
        o = self.oturum().stdout
        self.assertIn("03.02.2026 10.00: 2026-031", o)
        self.assertIn("2026-034", o)
        self.assertNotIn("2026-032", o)
        self.assertNotIn("2026-033", o)


class MahkemeBicimi(Kasa):
    """Planlı duruşmada Mahkeme hücresi 'Yer N. Tür Mahkemesi' biçiminde olmalı (uyarı)."""

    def test_tam_yazim_uyarisiz(self) -> None:
        self.durusmalar(
            "| 03.02.2026 | 10.00 | 2026-041 | Bakırköy 8. Asliye Ceza Mahkemesi | Ön inceleme | - | planli |",
            "| 04.02.2026 | 10.00 | 2026-042 | Silivri Asliye Ceza Mahkemesi | Tahkikat | - | planli |",
            "| 05.02.2026 | 10.00 | 2026-043 | İnegöl Sulh Ceza Hâkimliği | Tahkikat | - | planli |",
            "| 06.02.2026 | 10.00 | 2026-044 | İSTANBUL BAM 3. HUKUK DAİRESİ | Duruşma | - | planlı |",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("mahkeme", c.stdout.lower().replace("mahkemesi", ""))

    def test_eksik_yazim_uyari_hata_degil(self) -> None:
        self.durusmalar(
            "| 03.02.2026 | 10.00 | 2026-051 | 8. Asliye Ceza Mahkemesi | Ön inceleme | - | planli |",
            "| 04.02.2026 | 10.00 | 2026-052 | Gölbaşı 4. AH | Tahkikat | - | planli |",
            "| 05.02.2026 | 10.00 | 2026-053 | - | Tahkikat | - | planli |",
            "| 06.02.2026 | 10.00 | 2026-054 | Bakırköy 8. AC | Karar | - | yapildi |",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("duruşma: 2026-051: mahkeme adı '8. Asliye Ceza Mahkemesi' tam yazılmamış", c.stdout)
        self.assertIn("duruşma: 2026-052: mahkeme adı 'Gölbaşı 4. AH' tam yazılmamış", c.stdout)
        self.assertIn("duruşma: 2026-053: mahkeme yazılmamış", c.stdout)
        self.assertNotIn("2026-054", c.stdout, "yapılmış duruşmanın mahkeme hücresi denetlenmez")


class KaynakKontrolu(Kasa):
    """Konu notundaki kaynak_kontrolu 30 günden eskiyse uyarı; boşsa ya da alan yoksa sessiz."""

    def kaynak_notu(self, deger: str | None) -> str:
        alan = "" if deger is None else f"kaynak_kontrolu: {deger}\n"
        self.yaz("30-bilgi/konular/k.md", f"---\ntur: konu\nalan: x\nguncelleme: 2026-01-01\n{alan}---\nMetin\n")
        self.ekle("30-bilgi/dizin.md", "\n[[k]]\n")
        return self.denetle().stdout

    def test_yakin_tarih_uyarisiz(self) -> None:
        self.assertNotIn("k.md: kaynak", self.kaynak_notu("2026-01-05"))

    def test_eski_tarih_uyari(self) -> None:
        o = self.kaynak_notu("2025-12-01")
        self.assertIn("k.md: kaynak adresleri 30 günden uzun süredir kontrol edilmedi (son: 01.12.2025)", o)
        self.assertIn("Hata yok.", o)

    def test_bos_ve_eksik_sessiz(self) -> None:
        self.assertNotIn("kaynak_kontrolu", self.kaynak_notu('""'))
        self.assertNotIn("kaynak_kontrolu", self.kaynak_notu(None))

    def test_okunamayan_tarih_uyari(self) -> None:
        self.assertIn("k.md: kaynak_kontrolu okunamadı ('geçen ay')", self.kaynak_notu("geçen ay"))


class TarihBicimleri(Kasa):
    """#77: son gün yaygın biçimlerde okunur; okunamayan dolu değer uyarı verir."""

    def test_okunan_bicimler(self) -> None:
        for son in ("2026-01-15", "15.1.2026", "15/01/2026", "15.01.2026 (aday; tatil kontrol edilmedi)"):
            with self.subTest(son):
                self.sureler(satir(son=son))
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertIn("son gün 15.01.2026 GEÇMİŞ", c.stdout)
                self.assertIn("GEÇMİŞ (15.01.2026)", self.oturum().stdout)

    def test_okunamayan_dolu_deger_uyari(self) -> None:
        self.sureler(satir(son="15.01.26"), satir("2026-012", son="ocak ortası"))
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("2026-011 / Test: son gün okunamadı ('15.01.26')", c.stdout)
        self.assertIn("2026-012 / Test: son gün okunamadı", c.stdout)
        o = self.oturum().stdout
        self.assertIn("okunamayan süreler", o)
        self.assertIn("'15.01.26': 2026-011: Test", o)

    def test_gecersiz_takvim_gunu_okunamaz(self) -> None:
        self.sureler(satir(son="31.02.2026"))
        self.assertIn("son gün okunamadı", self.denetle().stdout)


class AdaySureler(Kasa):
    """#35 ve ortak karar 4-6: doğrulanmamış aday geçmişse uyarı, doğrulanmış ise hata."""

    def test_dogrulanmamis_gecmis_aday_uyari(self) -> None:
        self.sureler(satir(dogrulama="dogrulanmadi"))
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("doğrulanmamış aday son gün geçmiş (15.01.2026); avukat teyit etmeli", c.stdout)
        self.assertIn("GEÇMİŞ (15.01.2026): 2026-011: Test (doğrulanmamış aday)", self.oturum().stdout)

    def test_dogrulanmis_gecmis_sure_hata(self) -> None:
        for dogrulama in ("dogrulandi", "Doğrulandı (Av. X, 02.01.2026, UYAP)", "`dogrulandi`"):
            with self.subTest(dogrulama):
                self.sureler(satir(dogrulama=dogrulama))
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertNotIn("Test: doğrulanmamış", c.stdout)

    def test_dogrulandi_ile_baslamayan_dogrulanmamis(self) -> None:
        self.sureler(satir(son="20.02.2026", dogrulama="UYAP'tan bakıldı, dogrulandi"), satir("2026-012", son="20.02.2026", dogrulama=""))
        c = self.denetle()
        self.assertIn("2026-011 / Test: doğrulanmamış", c.stdout)
        self.assertIn("2026-012 / Test: doğrulanmamış", c.stdout)
        self.assertIn("Doğrulanmamış açık süre kaydı: 2", self.oturum().stdout)

    def test_teyit_bekleyen_satir_uyari_hata_degil(self) -> None:
        """Ortak karar 5: Süre ve Son gün boş, dayanak '[teyit edilecek]' satır takipte kalır."""
        self.sureler("| 2026-011 | Fesih bildirimi sonrası süre | 20.01.2026, fesih bildirimi |  |  | [teyit edilecek] | dogrulanmadi | acik |")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("son gün hesaplanmamış; süre ve dayanağı avukat teyit edecek", c.stdout)
        self.assertIn("dayanak yazılmamış", c.stdout)
        o = self.oturum().stdout
        self.assertIn("Son günü hesaplanmamış (teyit bekleyen) açık süre: 1", o)
        self.assertIn("Doğrulanmamış açık süre kaydı: 1", o)


class OrnekSatirlar(Kasa):
    """#11: şablonla gelen '(örnek)' satırları gerçek kayıt gibi sayılmaz."""

    def test_ornek_satir_sayilmaz(self) -> None:
        self.sureler("| 2026-001 (örnek) | Tanık listesi | 12.03.2025 | [süre] | 10.01.2026 | [ara karar] | dogrulanmadi | acik |")
        self.durusmalar("| 12.01.2026 | 10.00 | 2026-001 (örnek) | [Mahkeme] | Ön inceleme | - | planli |")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("süre: 2026-001", c.stdout)
        self.assertNotIn("duruşma: 2026-001", c.stdout)
        self.assertEqual(c.stdout.count("'(örnek)' satırı duruyor"), 2)
        o = self.oturum().stdout
        self.assertNotIn("Doğrulanmamış", o)
        self.assertNotIn("GEÇMİŞ", o)

    def test_ornekler_silinince_uyari_kalmaz(self) -> None:
        self.assertNotIn("(örnek)", self.denetle().stdout.split("UYARILAR")[-1].replace("_ornek", ""))


class OnBilgi(Kasa):
    def setUp(self) -> None:
        super().setUp()
        self.yaz(
            "10-dosyalar/2026-090-x/dosya.md",
            "---\ntur: dosya\ndosya_no: 2026-090\ndurum: acik\nis_turu: dava\n"
            "muvekkil: ornek\nacilis: 2026-01-01\n---\n",
        )
    """#6, #59: ön bilgi denetimi."""

    def emsal(self, on_bilgi: str, bas: str = "") -> subprocess.CompletedProcess:
        self.yaz("30-bilgi/emsal/t.md", bas + on_bilgi)
        self.ekle("30-bilgi/dizin.md", "\n[[t]]\n")
        return self.denetle()

    TAM = (
        '---\ntur: emsal\nmahkeme: "Yargıtay 3. HD"\nesas_no: "2020/1"\nkarar_no: "2021/2"\n'
        "karar_tarihi: 2021-01-01\nkaynak: \"kaynak\"\ndogrulama: dogrulandi\ndogrulama_tarihi: 2026-01-01\n---\nMetin\n"
    )

    def test_tam_emsal_gecer(self) -> None:
        c = self.emsal(self.TAM)
        self.assertEqual(c.returncode, 0, c.stdout)

    def test_maskeli_kopyada_on_bilgi_aranmaz(self) -> None:
        self.yaz("10-dosyalar/2026-090-x/belgeler/maskeli/sozlesme_maskeli.md", "Madde 1\n")
        self.yaz("10-dosyalar/2026-090-x/taslaklar/eski/t.md", "Taslak\n")
        self.yaz("10-dosyalar/2026-090-x/notlar/eksik.md", "Not\n")
        c = self.denetle()
        self.assertNotIn("sozlesme_maskeli.md: ön bilgi yok", c.stdout)
        self.assertNotIn("taslaklar/eski/t.md: ön bilgi yok", c.stdout)
        self.assertIn("notlar/eksik.md: ön bilgi yok", c.stdout)

    def test_bomlu_not_denetlenir(self) -> None:
        c = self.emsal('---\ntur: emsal\nmahkeme: "Yargıtay"\ndogrulama: dogrulandi\n---\n', bas="﻿")
        self.assertEqual(c.returncode, 1)
        self.assertIn("zorunlu alan boş veya eksik: esas_no", c.stdout)

    def test_crlf_satir_sonu_denetlenir(self) -> None:
        p = self.kasa / "30-bilgi/emsal/t.md"
        p.write_bytes(b'---\r\ntur: emsal\r\nmahkeme: "Y"\r\ndogrulama: dogrulandi\r\n---\r\n')
        c = self.denetle()
        self.assertIn("zorunlu alan boş veya eksik: esas_no", c.stdout)

    def test_bilgi_klasorunde_on_bilgisiz_not_hata(self) -> None:
        c = self.emsal("# Karar\n\nÖn bilgisiz emsal.\n")
        self.assertEqual(c.returncode, 1)
        self.assertIn("30-bilgi/emsal/t.md: ön bilgi yok", c.stdout)

    def test_veri_sayfasi_on_bilgisiz_olabilir(self) -> None:
        self.assertNotIn("kanun-baglantilari.md: ön bilgi", self.denetle().stdout)

    def test_tur_yazimi_ve_yanlis_tur(self) -> None:
        c = self.emsal(self.TAM.replace("tur: emsal", "tur: Emsal").replace('esas_no: "2020/1"\n', ""))
        self.assertEqual(c.returncode, 1)
        self.assertIn("tur = 'Emsal' küçük harfle", c.stdout)
        self.assertIn("zorunlu alan boş veya eksik: esas_no", c.stdout)
        c = self.emsal(self.TAM.replace("tur: emsal", "tur: karar"))
        self.assertIn("tur = 'karar' bu klasöre uymuyor; beklenen: emsal", c.stdout)

    def test_bilinmeyen_tur_uyari(self) -> None:
        self.yaz("10-dosyalar/2026-090-x/notlar/n.md", "---\ntur: uydurma\n---\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("bilinmeyen tur 'uydurma'", c.stdout)

    def test_yer_tutucu_ve_null_deger_bos_sayilir(self) -> None:
        c = self.emsal(
            '---\ntur: emsal\nmahkeme: >\nesas_no: "[YYYY/NNN]"\nkarar_no: ~\nkarar_tarihi: [YYYY-AA-GG]\n'
            "kaynak: null\ndogrulama: dogrulandi\ndogrulama_tarihi: ~\n---\n"
        )
        self.assertEqual(c.returncode, 1)
        for alan in ("mahkeme", "esas_no", "karar_no", "karar_tarihi", "kaynak"):
            self.assertIn(f"zorunlu alan boş veya eksik: {alan}", c.stdout)
        self.assertIn("'dogrulandi' ama dogrulama_tarihi boş", c.stdout)

    def test_yaml_aciklamasi_degere_katilmaz(self) -> None:
        c = self.emsal(self.TAM.replace("dogrulama: dogrulandi", "dogrulama: dogrulandi # elle bakıldı"))
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("geçersiz", c.stdout)

    def test_tirnak_icindeki_diyez_korunur(self) -> None:
        c = self.emsal(self.TAM.replace('"kaynak"', '"https://ornek.test/karar #3"').replace("dogrulandi\n", "belirsiz\n", 1))
        self.assertIn("dogrulama = 'belirsiz' geçersiz", c.stdout)

    def test_kontrol_listesi_turu_denetlenir(self) -> None:
        """İş alma ve kapanış kontrol listelerinin dosyadaki kopyası (AGENTS.md: dosya_no, tarih)."""
        yol = "10-dosyalar/2026-090-x/notlar/2026-01-05-is-alma-kontrol-listesi.md"
        self.yaz(yol, "---\ntur: kontrol-listesi\ndosya_no: 2026-090\n---\n- [ ] madde\n")
        cikti = self.denetle().stdout
        self.assertIn("is-alma-kontrol-listesi.md: zorunlu alan boş veya eksik: tarih", cikti)
        self.assertNotIn("bilinmeyen tur", cikti)
        self.yaz(yol, "---\ntur: kontrol-listesi\ndosya_no: 2026-090\ntarih: 2026-01-05\n---\n- [ ] madde\n")
        self.assertNotIn("kontrol-listesi", self.denetle().stdout)

    def test_ornek_notlar_yer_tutucu_tasiyabilir(self) -> None:
        yer_tutuculu = "---\ntur: mevzuat\nkanun: \"[Kanun adı]\"\nmadde: \"[madde]\"\nkaynak: \"[kaynak]\"\n---\n"
        self.yaz("30-bilgi/mevzuat/_ornek-bicim.md", yer_tutuculu)
        self.yaz("30-bilgi/mevzuat/gercek-not.md", yer_tutuculu)
        self.ekle("30-bilgi/dizin.md", "\n[[_ornek-bicim]] [[gercek-not]]\n")
        cikti = self.denetle().stdout
        self.assertNotIn("_ornek-bicim.md: zorunlu", cikti)
        self.assertIn("gercek-not.md: zorunlu alan boş veya eksik: kanun", cikti)


class KisiselVeri(Kasa):
    """#57, #70: anonim bölümde hata, 50-takip altında uyarı; yaygın yazımlar yakalanır."""

    def test_kimlik_yazimlari(self) -> None:
        for yazim in (TC, "100 000 001 46", "100.000.001.46", "1000 0000 146", "100-000-001-46"):
            with self.subTest(yazim):
                self.konu("sizinti", f"Kimlik: {yazim}\n")
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertIn("sizinti.md: geçerli bir T.C. kimlik numarası içeriyor", c.stdout)

    def test_telefon_yazimlari(self) -> None:
        for yazim in (
            "0532 123 45 67", "+905321234567", "0 (532) 123 45 67", "(0532) 123 45 67", "0532.123.45.67",
            "532 123 45 67", "0090 532 123 45 67", "+90 (532) 123-45-67", "0532-123-45-67", "05321234567",
        ):
            with self.subTest(yazim):
                self.konu("sizinti", f"Tel: {yazim}\n")
                c = self.denetle()
                self.assertEqual(c.returncode, 1, c.stdout)
                self.assertIn("sizinti.md: cep telefonu numarası içeriyor", c.stdout)

    def test_iban(self) -> None:
        self.konu("sizinti", "Hesap: TR33 0006 1005 1978 6457 8413 26\n")
        self.assertIn("sizinti.md: IBAN içeriyor", self.denetle().stdout)

    def test_yanlis_alarm_yok(self) -> None:
        self.konu(
            "sayilar",
            "RG 12345678901 sayısı; 01.01.2026 15.01.2026 tarihleri; 12.500.000.000 TL; 5237 sayılı Kanun;\n"
            "E. 2020/12345 K. 2021/54321; https://mevzuat.adalet.gov.tr/mevzuat/105442; 500.000.000 TL;\n"
            "15.01.2026 100 gün; IBAN örneği TR00 0000 0000 0000 0000 0000 00; 2026-001 2026-002 2026-003\n",
        )
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)

    def test_veri_sayfasi_temiz(self) -> None:
        c = self.denetle()
        self.assertNotIn("kanun-baglantilari.md", c.stdout)

    def test_md_disindaki_metin_dosyalari(self) -> None:
        self.yaz("30-bilgi/konular/duz.txt", f"{TC}\n")
        self.yaz("60-buro/liste.csv", "ad;tel\nx;0532 123 45 67\n")
        self.yaz("docs/veri.json", '{"tel": "+90 532 123 45 67"}')
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertIn("30-bilgi/konular/duz.txt: geçerli bir T.C. kimlik numarası", c.stdout)
        self.assertIn("60-buro/liste.csv: cep telefonu", c.stdout)
        self.assertIn("docs/veri.json: cep telefonu", c.stdout)

    def test_takip_klasorunde_uyari(self) -> None:
        self.ekle("50-takip/acik-konular.md", f"\n{TC} 0532 123 45 67\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("50-takip/acik-konular.md: geçerli bir T.C. kimlik numarası içeriyor (50-takip git'te izlenir", c.stdout)
        self.assertIn("50-takip/acik-konular.md: cep telefonu numarası içeriyor (50-takip", c.stdout)

    def test_muvekkil_klasorunde_taranmaz(self) -> None:
        self.yaz("20-muvekkiller/ali-veli.md", f'---\ntur: muvekkil\nad: "Ali Veli"\n---\nTel: 0532 123 45 67, {TC}\n')
        self.assertEqual(self.denetle().returncode, 0)


class TarafAdlari(Kasa):
    """Müvekkil ve karşı taraf adları anonim bölümde hata, 50-takip altında uyarıdır."""

    def setUp(self) -> None:
        super().setUp()
        self.yaz("20-muvekkiller/zeynep-karadeniz.md", '---\ntur: muvekkil\nad: "Zeynep Karadeniz"\n---\n')
        self.yaz("20-muvekkiller/kisa.md", '---\ntur: muvekkil\nad: "Ece"\n---\n')
        self.yaz(
            "10-dosyalar/2026-091-yer-tutucu/dosya.md",
            "---\ntur: dosya\ndosya_no: 2026-091\ndurum: acik\nis_turu: dava\n"
            'muvekkil: "[[kisa]]"\nkarsi_taraf: "[Ad Soyad / Unvan]"\nacilis: 2026-01-01\n---\n',
        )
        self.yaz(
            "10-dosyalar/2026-090-alacak/dosya.md",
            "---\ntur: dosya\ndosya_no: 2026-090\ndurum: acik\ngizlilik: yerel\nis_turu: dava\n"
            'muvekkil: "[[zeynep-karadeniz]]"\nkarsi_taraf: "Öztürk İnşaat A.Ş.; [ŞİRKET_1]"\nacilis: 2026-01-01\n---\n'
            "Gövde: Gizli Tanık Adı\n",
        )

    def test_anonim_bolumde_hata(self) -> None:
        self.konu("ad-sizintisi", "Bu konuda ZEYNEP  KARADENİZ davası örnektir.\nKarşı taraf öztürk inşaat a.ş. idi.\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn(
            "30-bilgi/konular/ad-sizintisi.md: müvekkil veya karşı taraf adı "
            "(kaynak: müvekkil notunun ön bilgisi) satır 6 içinde geçiyor",
            c.stdout,
        )
        self.assertIn("(kaynak: 2026-090 numaralı dosyanın ön bilgisi) satır 7 içinde geçiyor", c.stdout)
        self.assertNotIn("karadeniz", c.stdout.lower(), "ad ve müvekkil notunun yolu çıktıya yazılmaz")

    def test_takipte_uyari(self) -> None:
        self.ekle("50-takip/gunluk.md", "\nZeynep Karadeniz arandı.\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("50-takip/gunluk.md: müvekkil veya karşı taraf adı", c.stdout)

    def test_kisa_ad_yer_tutucu_ornek_ve_govde_alinmaz(self) -> None:
        self.konu("temiz", "Ece; Ad Soyad / Unvan; ŞİRKET_1; Örnek Müvekkil; Örnek Kiracı; Gizli Tanık Adı; Karadenizli\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertNotIn("temiz.md: müvekkil", c.stdout)


class Anahtar(Kasa):
    """#58: anahtar benzeri adlar, harf duyarsız; masum adlar yakalanmaz."""

    def test_anahtar_benzeri_adlar(self) -> None:
        yakalanan = (
            "anahtar.json", "Anahtar.json", "ANAHTAR.JSON", "tebligat_anahtar.json", "anahtar.json.bak",
            "anahtar-2026.json", "anahtar (1).json", "maskeli_anahtar.json",
        )
        for ad in yakalanan:
            self.yaz(f"x/{ad}", "{}")
        for klasor in ("maskeli_anahtar", "Maskeli_Anahtar", "maskeli-anahtar", "maskeli_anahtar_2026"):
            self.yaz(f"y/{klasor}/ic.txt", "x")
        for masum in ("anahtar-kelimeler.md", "anahtarlik.json", "anahtar-teslim-sozlesmesi.md", "anahtar.md"):
            self.yaz(f"z/{masum}", "x")
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        # Harf duyarsız dosya sistemlerinde aynı ada düşenler tek dosyadır; diskteki adlara bakılır
        diskte = [p for k in ("x", "y") for p in (self.kasa / k).iterdir()]
        self.assertGreaterEqual(len(diskte), 9)
        for p in diskte:
            self.assertIn(f"{p.parent.name}/{p.name}: maskeleme anahtarı", c.stdout)
        self.assertNotIn("z/", c.stdout)

    def test_gitignore_harf_duyarsiz(self) -> None:
        try:
            subprocess.run(["git", "--version"], capture_output=True, timeout=30, check=True)
        except (OSError, subprocess.SubprocessError):
            self.skipTest("git yok")
        ortam = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        depo = Path(self._tmp.name) / "depo"
        depo.mkdir()
        (depo / ".gitignore").write_text((self.kasa / ".gitignore").read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(depo)], capture_output=True, timeout=30, env=ortam, check=True)

        def yok_sayilir(yol: str) -> bool:
            c = subprocess.run(
                ["git", "-C", str(depo), "-c", "core.ignorecase=false", "check-ignore", "-q", "--no-index", yol],
                capture_output=True, timeout=30, env=ortam,
            )
            return c.returncode == 0

        for yol in (
            "x/anahtar.json", "x/Anahtar.json", "x/ANAHTAR.JSON", "x/tebligat_anahtar.json", "x/anahtar.json.bak",
            "x/anahtar-2026.json", "x/anahtar (1).json", "x/maskeli_anahtar/k.json", "x/Maskeli_Anahtar/k.json",
            "x/maskeli-anahtar/k.txt", "araclar/__pycache__/denetle.cpython-312.pyc",
        ):
            self.assertTrue(yok_sayilir(yol), f".gitignore yakalamalı: {yol}")
        for yol in ("x/anahtar-kelimeler.md", "x/anahtarlik.json", "30-bilgi/dizin.md", "araclar/denetle.py"):
            self.assertFalse(yok_sayilir(yol), f".gitignore yakalamamalı: {yol}")


class Baglantilar(Kasa):
    """#26, #60: bağlantı ve dizin denetimi."""

    def not_yaz(self, govde: str) -> subprocess.CompletedProcess:
        self.yaz("10-dosyalar/2026-090-x/dosya.md", "---\ntur: dosya\ndosya_no: 2026-090\ndurum: acik\nis_turu: dava\nmuvekkil: \"x\"\nacilis: 2026-01-01\n---\n" + govde)
        self.yaz("10-dosyalar/2026-090-x/kronoloji.md", "# Kronoloji\n")
        self.yaz("10-dosyalar/2026-090-x/belgeler/tapu.pdf", "x")
        return self.denetle()

    def test_yanlis_alarm_vermez(self) -> None:
        self.konu("hedef-konu", "## Özet\nx\n")
        c = self.not_yaz(
            "| Not | Açıklama |\n|---|---|\n| [[hedef-konu\\|takma]] | x |\n\n"
            "[[dizin.md]] ![[belgeler/olmayan-gomme.pdf]] `[[kod-ici]]` [[belgeler/tapu.pdf]] [[kronoloji]]\n"
            "[[2026-090-x/kronoloji|Kronoloji]] [[hedef-konu#Özet]]\n\n```\n[[blok-ici]]\n```\n"
        )
        self.assertNotIn("kopuk bağlantı", c.stdout)

    def test_kopuk_baglantilari_yakalar(self) -> None:
        c = self.not_yaz(
            "[[olmayan-klasor/dosya|y]] [[30-bilgi/emsal/yok-ama/dosya]] [[emsal]] [[hic-yok]] [[belgeler/yok.pdf]]\n"
        )
        for hedef in ("olmayan-klasor/dosya", "30-bilgi/emsal/yok-ama/dosya", "emsal", "hic-yok", "belgeler/yok.pdf"):
            self.assertIn(f"dosya.md: kopuk bağlantı [[{hedef}]]", c.stdout)

    def test_dizin_kacisli_takma_adi_kabul_eder(self) -> None:
        self.yaz("30-bilgi/konular/a-konu.md", KONU)
        self.yaz("30-bilgi/konular/b-konu.md", KONU)
        self.yaz("30-bilgi/konular/c-konu.md", KONU)
        self.ekle("30-bilgi/dizin.md", "\n| [[a-konu\\|A konusu]] | x |\n| [[30-bilgi/konular/b-konu]] | x |\n")
        c = self.denetle()
        self.assertNotIn("a-konu", c.stdout)
        self.assertNotIn("b-konu", c.stdout)
        self.assertIn("30-bilgi/konular/c-konu.md: 30-bilgi/dizin.md içinde yok", c.stdout)


class Saglamlik(Kasa):
    """#48, #61: yol ayırıcısı, UTF-8 olmayan dosya, bozuk --bugun."""

    def test_utf8_olmayan_dosya_cokertmez(self) -> None:
        (self.kasa / "30-bilgi" / "telefon-notu.md").write_bytes("görüşme notu öçşğü".encode("cp1254"))
        self.sureler(satir())
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertNotIn("Traceback", c.stderr)
        self.assertIn("30-bilgi/telefon-notu.md: UTF-8 değil, denetlenemedi", c.stdout)
        self.assertIn("GEÇMİŞ", c.stdout, "öbür denetimler sürmeli")

    def test_ham_ve_yerel_belgeler_denetim_ciktisina_girmez(self) -> None:
        self.yaz(
            "10-dosyalar/2026-090-yerel/dosya.md",
            "---\ntur: dosya\ndosya_no: 2026-090\ndurum: acik\nis_turu: dava\n"
            "muvekkil: ornek\ngizlilik: yerel\nacilis: 2026-01-01\n---\n[[ornek-hedef]]\n",
        )
        for yol in (
            "00-gelen/deneme.md", "10-dosyalar/2026-090-yerel/kronoloji.md",
            "10-dosyalar/2026-090-yerel/belgeler/deneme.md", "20-muvekkiller/ornek.md",
        ):
            self.yaz(yol, "---\ntur: muvekkil\nad: ornek\n---\n[[ornek-hedef]]\n")
        c = self.denetle()
        self.assertNotIn("ornek-hedef", c.stdout)

    def test_bagli_takip_dosyasi_okunmadan_bildirilir(self) -> None:
        gercek = self.yaz("00-gelen/deneme.md", "# Bu kart okunmamalı\n\n## Sınıflanmamış kart\n")
        kart = self.kasa / "50-takip" / "son-oturum.md"
        kart.rename(kart.with_suffix(".md.tmp"))
        try:
            kart.symlink_to(gercek)
        except OSError:
            self.skipTest("simgesel bağ oluşturulamadı")
        c = calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", BUGUN)
        self.assertIn("50-takip/son-oturum.md okunamadı", c.stdout)
        self.assertNotIn("Sınıflanmamış kart", c.stdout)

    def test_yeniden_ayristirma_noktasi_izlenmez(self) -> None:
        self.yaz("30-bilgi/ayristirma/ornek.md", "Örnek dosya\n")
        kod = """
import stat
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, "araclar")
import denetle

hedef = denetle.KOK / "30-bilgi" / "ayristirma"
gercek_bilgi = Path.lstat

def lstat(yol):
    if yol == hedef:
        return SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return gercek_bilgi(yol)

with patch.object(Path, "lstat", lstat):
    assert denetle.bag_mi(hedef)
    assert hedef / "ornek.md" not in denetle.dosya_yollari(denetle.KOK)
    try:
        denetle.guvenli_yol(hedef / "ornek.md")
    except PermissionError:
        pass
    else:
        raise AssertionError("yeniden ayrıştırma noktası izlenmemeli")
"""
        c = calistir(self.kasa, "-c", kod)
        self.assertEqual(c.returncode, 0, c.stderr)

    def test_utf8_olmayan_sure_tablosu(self) -> None:
        (self.kasa / "50-takip" / "sureler.md").write_bytes((SURE_BASLIK + satir(durum="açık")).encode("cp1254"))
        c = self.denetle()
        self.assertEqual(c.returncode, 1)
        self.assertNotIn("Traceback", c.stderr)
        self.assertEqual(c.stdout.count("50-takip/sureler.md: UTF-8 değil"), 1)

    def test_bozuk_bugun_traceback_vermez(self) -> None:
        c = calistir(self.kasa, "araclar/denetle.py", "--bugun", "xx")
        self.assertEqual(c.returncode, 2)
        self.assertNotIn("Traceback", c.stderr)
        self.assertIn("YYYY-AA-GG", c.stderr)

    def test_dar_kodlamali_cikti_cokertmez(self) -> None:
        self.sureler("| 2026-011 | Test ✓ | 01.01.2026 | x | 15.01.2026 | d | dogrulandi | acik |")
        ortam = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="cp1254", PYTHONUTF8="0")
        for betik in ("araclar/denetle.py", "araclar/oturum_basi.py"):
            c = subprocess.run(
                [sys.executable, betik, "--bugun", BUGUN], cwd=self.kasa, capture_output=True, env=ortam, timeout=120
            )
            self.assertNotIn(b"Traceback", c.stderr, betik)
            self.assertIn(b"2026-011", c.stdout, betik)

    def test_yollar_posix_ayiricili(self) -> None:
        """Windows'ta da bölüm adı yolun ilk parçasından bulunur (ters bölü varsayılmaz)."""
        kod = (
            "import sys, pathlib; sys.path.insert(0, 'araclar'); import denetle as d\n"
            "p = d.KOK / '30-bilgi' / 'konular' / 'x.md'\n"
            "assert d.goreli(p) == '30-bilgi/konular/x.md', d.goreli(p)\n"
            "assert d.bolum(p) == '30-bilgi'\n"
            "class W(type(p)):\n"
            "    def relative_to(self, *a):\n"
            "        return pathlib.PureWindowsPath('30-bilgi', 'konular', 'x.md')\n"
            "w = W(p)\n"
            "assert d.goreli(w) == '30-bilgi/konular/x.md', d.goreli(w)\n"
            f"d.gizlilik_denetle(w, '{TC} ve 0532 123 45 67')\n"
            "assert len(d.hatalar) == 2, d.hatalar\n"
        )
        c = calistir(self.kasa, "-c", kod)
        self.assertEqual(c.returncode, 0, c.stderr)


class OturumBasiSaglamlik(Kasa):
    """#44, #62: bölümler ayrı korunur, önemli satırlar düşmez, satırlar kırpılır."""

    def setUp(self) -> None:
        super().setUp()
        self.sureler(satir(), satir("2026-012", son="02.02.2026"))
        self.durusmalar("| 03.02.2026 | 10.00 | 2026-777 | M | Ön inceleme | - | planli |")

    def gecmis_gorunur(self, c: subprocess.CompletedProcess) -> None:
        self.assertEqual(c.returncode, 0)
        self.assertEqual(c.stderr, "")
        self.assertIn("GEÇMİŞ (15.01.2026): 2026-011", c.stdout)
        self.assertIn("1 gün (02.02.2026): 2026-012", c.stdout)
        self.assertIn("2026-777", c.stdout)

    def test_bozuk_durum_dosyasi_ozeti_susturmaz(self) -> None:
        for icerik in ("[]", "{bozuk", '"metin"', '{"degisecek": 1, "kaynak": null, "kurulu": []}'):
            with self.subTest(icerik):
                self.yaz(".sablon-durum.json", icerik)
                self.gecmis_gorunur(self.oturum())
        self.yaz(".sablon-durum.json", "[]")
        self.assertIn("UYARI: .sablon-durum.json okunamadı", self.oturum().stdout)

    def test_surum_bildirimi(self) -> None:
        self.yaz(".sablon-durum.json", '{"degisecek": 3, "kaynak": "9.9.9", "kurulu": "0.1.0", "kontrol_tarihi": "2026-01-30"}')
        self.assertIn("Şablonun yeni sürümü var: 0.1.0 -> 9.9.9", self.oturum().stdout)

    def test_utf8_olmayan_son_oturum(self) -> None:
        (self.kasa / "50-takip" / "son-oturum.md").write_bytes("## 30.01.2026 · görüşme\n- Yapılan: öçşğü\n".encode("cp1254"))
        c = self.oturum()
        self.gecmis_gorunur(c)
        self.assertIn("Son oturum: 30.01.2026", c.stdout)

    def test_okunamayan_sure_tablosu_bildirilir_durusma_kalir(self) -> None:
        (self.kasa / "50-takip" / "sureler.md").write_bytes((SURE_BASLIK + satir(durum="açık")).encode("cp1254"))
        c = self.oturum()
        self.assertEqual(c.returncode, 0)
        satirlar = c.stdout.splitlines()
        self.assertTrue(satirlar[1].startswith("UYARI: 50-takip/sureler.md okunamadı"), satirlar)
        self.assertIn("süreleri elle kontrol edin", satirlar[1])
        self.assertIn("2026-777", c.stdout)

    def test_sure_tablosu_klasorse_bildirilir(self) -> None:
        (self.kasa / "50-takip" / "sureler.md").unlink()
        (self.kasa / "50-takip" / "sureler.md").mkdir()
        c = self.oturum()
        self.assertEqual(c.returncode, 0)
        self.assertIn("UYARI: 50-takip/sureler.md okunamadı", c.stdout)
        self.assertIn("2026-777", c.stdout)

    def test_denetle_yuklenemezse_uyari(self) -> None:
        self.yaz("araclar/denetle.py", "bu geçerli python değil(\n")
        c = self.oturum()
        self.assertEqual(c.returncode, 0)
        self.assertIn("UYARI: oturum başı özeti üretilemedi", c.stdout)
        self.assertEqual(c.stderr, "")

    def test_bugun_degersiz_ya_da_bozuk(self) -> None:
        for arg in (("--bugun",), ("--bugun", "bozuk"), ("--bugun=31.31.2026",), ("--bilinmeyen",)):
            with self.subTest(arg):
                c = calistir(self.kasa, "araclar/oturum_basi.py", *arg)
                self.assertEqual(c.returncode, 0)
                self.assertEqual(c.stderr, "")
                self.assertIn("2026-011", c.stdout, "süreler yine görünmeli")
        self.assertIn("UYARI: --bugun değeri okunamadı", calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", "bozuk").stdout)

    def test_sinir_dolunca_onemli_satirlar_dusmez(self) -> None:
        import datetime as dt

        ileri = [satir(f"2026-1{i:02d}", son=(dt.date(2026, 2, 6) + dt.timedelta(days=i % 9)).strftime("%d.%m.%Y")) for i in range(60)]
        gecmis = [satir(f"2026-2{i:02d}", son="10.01.2026") for i in range(45)]
        self.sureler(*ileri, *gecmis, "| bozuk | satır |")
        self.yaz("50-takip/son-oturum.md", "# Son oturum\n\n## 30.01.2026 · kart\n- Yapılan: x\n")
        c = self.oturum()
        self.assertEqual(c.returncode, 0)
        cikti = c.stdout
        satirlar = cikti.splitlines()
        self.assertTrue(satirlar[1].startswith("UYARI: 50-takip/sureler.md içinde okunamayan satır"), satirlar[:3])
        self.assertEqual(cikti.count("GEÇMİŞ (10.01.2026)"), 45, "geçmiş sürelerin hiçbiri düşmemeli")
        self.assertIn("03.02.2026 10.00: 2026-777", cikti)
        self.assertIn("Son oturum: 30.01.2026 · kart", cikti)
        self.assertIn("14 gün içinde dolacak 60 süre daha var", cikti)
        self.assertLess(satirlar.index("7 gün içindeki duruşmalar:"), next(i for i, s in enumerate(satirlar) if s.startswith("Son oturum")))

    def test_on_dort_gunluk_liste_kisaltilir(self) -> None:
        self.sureler(*(satir(f"2026-1{i:02d}", son="10.02.2026") for i in range(60)))
        cikti = self.oturum().stdout
        satirlar = cikti.splitlines()
        self.assertLessEqual(len(satirlar), 42)  # 40 satır + başlık + kapanış
        self.assertRegex(cikti, r"\(… \d+ süre daha; tümü için: /sure-kontrol\)")
        self.assertIn("2026-777", cikti)
        gosterilen = cikti.count("9 gün (10.02.2026)")
        kalan = int(__import__("re").search(r"… (\d+) süre daha", cikti).group(1))
        self.assertEqual(gosterilen + kalan, 60)

    def test_uzun_satir_kirpilir(self) -> None:
        self.sureler("| 2026-011 | " + "çok uzun işlem " * 100 + "| 01.01.2026 | x | 15.01.2026 | d | dogrulandi | acik |")
        cikti = self.oturum().stdout
        self.assertIn("GEÇMİŞ (15.01.2026): 2026-011", cikti)
        self.assertLessEqual(max(len(s) for s in cikti.splitlines()), 200)

    def test_pyc_yazmaz_ve_dosya_degistirmez(self) -> None:
        def durum() -> dict[str, tuple[int, int]]:
            return {
                str(p.relative_to(self.kasa)): (p.stat().st_size, p.stat().st_mtime_ns)
                for p in self.kasa.rglob("*") if p.is_file()
            }

        once = durum()
        ortam = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        for betik in ("araclar/oturum_basi.py", "araclar/denetle.py"):
            subprocess.run([sys.executable, betik, "--bugun", BUGUN], cwd=self.kasa, capture_output=True, env=ortam, timeout=120)
        self.assertEqual(durum(), once)
        self.assertEqual(list(self.kasa.rglob("__pycache__")), [])

    def test_aga_cikmaz_ve_program_calistirmaz(self) -> None:
        """oturum_basi denetle'yi içe aktarır; ikisinin kaynağı da ağ ve alt süreç modülü anmamalı."""
        for ad in ("oturum_basi.py", "denetle.py"):
            kod = (self.kasa / "araclar" / ad).read_text(encoding="utf-8")
            for yasak in ("urllib", "requests", "socket", "sub" + "process", "http.client", "os.system", "os.popen"):
                self.assertNotIn(yasak, kod, f"{ad}: {yasak} kullanmamalı")
        self.assertIn("import denetle as d", (self.kasa / "araclar" / "oturum_basi.py").read_text(encoding="utf-8"))

    def test_gelen_sayaci(self) -> None:
        self.yaz("00-gelen/tebligat.pdf", "x")
        self.assertRegex(self.oturum().stdout, r"Gelen klasöründe bekleyen öğe: [1-9]")

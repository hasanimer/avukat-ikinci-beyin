"""UDF okuma, kanun dizini ve toplu arama betiklerinin testleri.

    python3 -m unittest discover -s testler

Yalnızca standart kütüphaneyi kullanır. Her test deponun geçici bir kopyasında çalışır
(yardımcılar yardimci.py içindedir); asıl depoya ve müvekkil klasörlerine dokunmaz.
Buradaki "KANARYA-..." metinleri aramanın hiç açmaması gereken dosyalara konur ve
çıktıda asla görünmemelidir.
"""
from __future__ import annotations

import os
import struct
import subprocess
import sys
import warnings
import zipfile
from pathlib import Path

from yardimci import GeciciKasa, calistir

GERCEK_BICIM = (
    '<?xml version="1.0" encoding="UTF-8" ?> \n\n<template format_id="1.8" >\n'
    "<content><![CDATA[¸T.C.\nÖRNEK 1. SULH HUKUK MAHKEMESİ\n\n\nTebliğ tarihi: 01.03.2026\n]]></content>\n"
    '<properties><pageFormat mediaSizeName="1" leftMargin="42.5" /></properties>\n'
    "<elements >\n"
    '<paragraph Alignment="1"><content resolver="hvl-default" bold="true" startOffset="0" length="33" /></paragraph>\n'
    '<paragraph><content startOffset="33" length="20" /></paragraph>\n'
    "</elements>\n</template>"
)


def sar(icerik: str) -> str:
    return f'<?xml version="1.0" encoding="UTF-8"?><template format_id="1.8">{icerik}</template>'


def basliklari_yamala(p: Path, ad: bytes, *, boyut: int | None = None, sifreli: bool = False) -> None:
    """Zip'in yerel ve merkezî başlıklarında beyan edilen boyutu ya da şifre bayrağını değiştirir."""
    veri = bytearray(p.read_bytes())
    for imza, bayrak, boyut_yeri, ad_yeri in ((b"PK\x03\x04", 6, 22, 30), (b"PK\x01\x02", 8, 24, 46)):
        i = veri.find(imza)
        while i != -1:
            if bytes(veri[i + ad_yeri:i + ad_yeri + len(ad)]) == ad:
                if boyut is not None:
                    veri[i + boyut_yeri:i + boyut_yeri + 4] = struct.pack("<I", boyut)
                if sifreli:
                    veri[i + bayrak] |= 1
            i = veri.find(imza, i + 4)
    p.write_bytes(bytes(veri))


class UdfTaban(GeciciKasa):
    def udf(self, ad: str, icerik: dict[str, str | bytes] | str | bytes) -> Path:
        p = self.kasa / ad
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(icerik, str):
            p.write_text(icerik, encoding="utf-8")
        elif isinstance(icerik, bytes):
            p.write_bytes(icerik)
        else:
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
                for k, v in icerik.items():
                    z.writestr(k, v)
        return p

    def oku(self, p: Path, *ek: str) -> subprocess.CompletedProcess:
        return calistir(self.kasa, "araclar/udf_metin.py", str(p), *ek)

    def reddedilir(self, c: subprocess.CompletedProcess, ad: str, *yasak: str) -> None:
        self.assertEqual(c.returncode, 1, f"{ad}: {c.stdout[:200]!r}")
        self.assertEqual(c.stdout, "", ad)
        self.assertTrue(c.stderr.startswith("Okunamadı: "), f"{ad}: {c.stderr[:300]!r}")
        self.assertNotIn("Traceback", c.stderr, ad)
        for y in yasak:
            self.assertNotIn(y, c.stdout + c.stderr, ad)


class UdfBicim(UdfTaban):
    def test_dosya_ve_sikistirma_bicimi_sinirlari(self) -> None:
        self.reddedilir(self.oku(self.kasa / "30-bilgi"), "klasör")
        for yontem in (zipfile.ZIP_STORED, zipfile.ZIP_BZIP2):
            p = self.kasa / "ornek.udf"
            with zipfile.ZipFile(p, "w", yontem) as z:
                z.writestr("content.xml", sar("<content>Örnek metin</content>"))
            sonuc = self.oku(p)
            if yontem == zipfile.ZIP_STORED:
                self.assertEqual(sonuc.stdout, "Örnek metin\n")
            else:
                self.reddedilir(sonuc, "desteklenmeyen sıkıştırma")

    def test_gercek_bicim(self) -> None:
        for ad, icerik in (("zip.udf", {"content.xml": GERCEK_BICIM, "sign.sgn": "x"}), ("duz.udf", GERCEK_BICIM)):
            c = self.oku(self.udf(ad, icerik))
            self.assertEqual(c.returncode, 0, c.stderr)
            self.assertEqual(c.stdout, "T.C.\nÖRNEK 1. SULH HUKUK MAHKEMESİ\n\nTebliğ tarihi: 01.03.2026\n", ad)

    def test_bomlu_duz_xml(self) -> None:
        c = self.oku(self.udf("bom.udf", b"\xef\xbb\xbf" + GERCEK_BICIM.encode("utf-8")))
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertIn("Tebliğ tarihi: 01.03.2026", c.stdout)

    def test_utf16_belge_okunur(self) -> None:
        xml = GERCEK_BICIM.replace('encoding="UTF-8"', 'encoding="UTF-16"').encode("utf-16")
        for ad, icerik in (("u16.udf", {"content.xml": xml}), ("u16duz.udf", xml)):
            c = self.oku(self.udf(ad, icerik))
            self.assertEqual(c.returncode, 0, f"{ad}: {c.stderr}")
            self.assertIn("ÖRNEK 1. SULH HUKUK MAHKEMESİ", c.stdout)

    def test_yalniz_kokun_dogrudan_content_cocugu(self) -> None:
        xml = sar("<properties><content>SAHTE METIN</content></properties><content><![CDATA[GERCEK METIN]]></content>")
        c = self.oku(self.udf("ic.udf", {"content.xml": xml}))
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertEqual(c.stdout, "GERCEK METIN\n")

    def test_karma_icerik_butun_parcalar(self) -> None:
        xml = sar("<content>BIRINCI PARCA<b/>IKINCI PARCA <i>(tebliğ tarihi 01.03.2026)</i> SON</content>")
        c = self.oku(self.udf("karma.udf", {"content.xml": xml}))
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertEqual(c.stdout, "BIRINCI PARCAIKINCI PARCA (tebliğ tarihi 01.03.2026) SON\n")

    def test_belirsiz_icerik_reddedilir(self) -> None:
        self.reddedilir(
            self.oku(self.udf("iki.udf", {"content.xml": sar("<content>BIR</content><content>IKI</content>")})),
            "iki content öğesi", "BIR",
        )
        self.reddedilir(
            self.oku(self.udf("yok.udf", {"content.xml": sar("<elements><content>IC</content></elements>")})),
            "doğrudan content yok", "IC",
        )
        self.reddedilir(self.oku(self.udf("bos.udf", {"content.xml": sar("<content> ¸ \n</content>")})), "boş content")

    def test_cift_content_xml_girdisi(self) -> None:
        p = self.kasa / "cift.udf"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("content.xml", sar("<content>BIRINCI GIRDI</content>"))
                z.writestr("content.xml", sar("<content>IKINCI GIRDI</content>"))
        self.reddedilir(self.oku(p), "çift girdi", "BIRINCI GIRDI", "IKINCI GIRDI")
        p = self.udf("harf.udf", {"content.xml": sar("<content>A</content>"), "CONTENT.XML": sar("<content>B</content>")})
        self.reddedilir(self.oku(p), "harf farkıyla çift girdi")

    def test_imza_ve_bilgi(self) -> None:
        imzali = self.udf("imzali.udf", {"content.xml": GERCEK_BICIM, "sign.sgn": "x"})
        imzasiz = self.udf("imzasiz.udf", {"content.xml": GERCEK_BICIM})
        self.assertEqual(self.oku(imzali, "--imza").stdout, "imza dosyası: var (geçerliliği denetlenmedi)\n")
        self.assertEqual(self.oku(imzasiz, "--imza").stdout, "imza dosyası: yok (geçerliliği denetlenmedi)\n")
        c = self.oku(self.udf("duz.udf", GERCEK_BICIM), "--imza")
        self.assertEqual(c.returncode, 0)
        self.assertIn("imza dosyası: yok", c.stdout)
        c = self.oku(imzali, "--bilgi")
        self.assertEqual(c.returncode, 0)
        self.assertIn("content.xml", c.stdout)
        self.assertIn("sign.sgn", c.stdout)
        self.assertNotIn("MAHKEMESİ", c.stdout, "--bilgi belge metnini yazmamalı")

    def test_azami_karakter(self) -> None:
        p = self.udf("uzun.udf", {"content.xml": sar("<content>" + "abcdefghi\n" * 100 + "SONDAKI</content>")})
        c = self.oku(p, "--azami-karakter", "50")
        self.assertEqual(c.returncode, 0)
        self.assertNotIn("SONDAKI", c.stdout)
        self.assertIn("metin kesildi", c.stdout, "kesme çıktının kendisinde de görünmeli")
        self.assertIn("metin kesildi", c.stderr)
        c = self.oku(p, "--azami-karakter", "0")
        self.assertIn("SONDAKI", c.stdout)
        self.assertEqual(c.stderr, "")


class UdfSaldiri(UdfTaban):
    def test_sahte_boyut_beyani(self) -> None:
        # 35 MB açılan içerik, başlıklarda 1000 bayt yazıyor
        p = self.udf("bomba.udf", {"content.xml": sar("<content>X" + " " * (35 * 1024 * 1024) + "</content>")})
        self.assertLess(p.stat().st_size, 200_000)
        basliklari_yamala(p, b"content.xml", boyut=1000)
        with zipfile.ZipFile(p) as z:
            self.assertEqual(z.getinfo("content.xml").file_size, 1000, "yama tutmadı")
        self.reddedilir(self.oku(p), "sahte boyut")

    def test_buyuk_icerik_ve_cok_oge(self) -> None:
        p = self.udf("buyuk.udf", {"content.xml": sar("<content>X" + " " * (31 * 1024 * 1024) + "</content>")})
        c = self.oku(p)
        self.reddedilir(c, "30 MB üstü")
        self.assertIn("30 MB", c.stderr)
        p = self.udf("oge.udf", {"content.xml": sar("<content>METIN</content><e>" + "<b/>" * 1_000_001 + "</e>")})
        c = self.oku(p)
        self.reddedilir(c, "öğe sayısı", "METIN")
        self.assertIn("öğe", c.stderr)

    def test_doctype_ve_entity_her_kodlamada(self) -> None:
        varlik = '<?xml version="1.0" encoding="{k}"?><!DOCTYPE template [<!ENTITY x "VARLIK-ACILDI">]>' \
                 "<template><content>&x;</content></template>"
        ic_ice = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE t [<!ENTITY a "' + "A" * 30 + '">' \
                 '<!ENTITY b "' + "&a;" * 100 + '"><!ENTITY c "' + "&b;" * 100 + '"><!ENTITY d "' + "&c;" * 100 + \
                 '">]><t><content>&d;</content></t>'
        gec = '<?xml version="1.0"?>' + " " * 5000 + '<!DOCTYPE template SYSTEM "file:///etc/passwd">' \
              "<template><content>gec</content></template>"
        ornekler = [
            ("utf8", varlik.format(k="UTF-8").encode("utf-8")),
            ("utf16", varlik.format(k="UTF-16").encode("utf-16")),
            ("utf16le-bomsuz", varlik.format(k="UTF-16LE").encode("utf-16-le")),
            ("utf16be", b"\xfe\xff" + varlik.format(k="UTF-16").encode("utf-16-be")),
            ("ic-ice-utf16", ic_ice.encode("utf-16")),
            ("gec-doctype", gec.encode("utf-8")),
            ("gec-doctype-utf16", gec.encode("utf-16")),
        ]
        for ad, xml in ornekler:
            for bicim, icerik in (("zip", {"content.xml": xml}), ("duz", xml)):
                c = self.oku(self.udf(f"{ad}-{bicim}.udf", icerik))
                self.reddedilir(c, f"{ad}/{bicim}", "VARLIK-ACILDI", "AAAA", "gec\n")

    def test_hicbir_girdide_traceback_yok(self) -> None:
        sifreli = self.udf("sifreli.udf", {"content.xml": GERCEK_BICIM})
        basliklari_yamala(sifreli, b"content.xml", sifreli=True)
        tam = self.udf("tam.udf", {"content.xml": GERCEK_BICIM}).read_bytes()
        (self.kasa / "klasor.udf").mkdir()
        girdiler = [
            sifreli,
            self.udf("kesik.udf", tam[: len(tam) // 2]),
            self.udf("kuyruk.udf", tam[-60:]),
            self.udf("bos-dosya.udf", b""),
            self.udf("ikili.udf", os.urandom(4096)),
            self.udf("sifir.udf", b"\x00" * 4096),
            self.udf("bozuk-xml.udf", {"content.xml": "<template><content>eksik"}),
            self.udf("bozuk-kodlama.udf", {"content.xml": b'<?xml version="1.0" encoding="UTF-8"?><t><content>\xff\xfe</content></t>'}),
            self.udf("bilinmeyen-kodlama.udf", {"content.xml": b'<?xml version="1.0" encoding="x-yok"?><t><content>a</content></t>'}),
            self.udf("content-yok.udf", {"baska.xml": "<a/>"}),
            self.udf("duz-metin.udf", "ne zip ne xml"),
            self.kasa / "klasor.udf",
            self.kasa / "olmayan.udf",
        ]
        for p in girdiler:
            for ek in ((), ("--bilgi",), ("--imza",)):
                c = self.oku(p, *ek)
                self.assertNotIn("Traceback", c.stderr, f"{p.name} {ek}")
                self.assertIn(c.returncode, (0, 1), f"{p.name} {ek}")
                if c.returncode == 1:
                    self.assertTrue(c.stderr.startswith("Okunamadı: "), f"{p.name} {ek}: {c.stderr[:200]!r}")
            self.reddedilir(self.oku(p), p.name)

    def test_dosyayi_degistirmez_ve_iz_birakmaz(self) -> None:
        p = self.udf("c.udf", {"content.xml": GERCEK_BICIM, "sign.sgn": "x"})
        once = p.read_bytes()
        onceki = sorted(x.name for x in self.kasa.iterdir())
        for ek in ((), ("--bilgi",), ("--imza",)):
            self.oku(p, *ek)
        self.assertEqual(p.read_bytes(), once)
        self.assertEqual(sorted(x.name for x in self.kasa.iterdir()), onceki, "arşiv diske açılmamalı")


SAYFA = "30-bilgi/mevzuat/kanun-baglantilari.md"


class KanunDizini(GeciciKasa):
    def calis(self, dokum: str, *ek: str) -> subprocess.CompletedProcess:
        d = self.yaz("dokum.tsv", dokum)
        return calistir(self.kasa, "araclar/kanun_dizini.py", str(d), "--tarih", "2026-12-11", *ek)

    def sayfa(self) -> str:
        return (self.kasa / SAYFA).read_text(encoding="utf-8")

    @staticmethod
    def satir(mid: object, no: object, tertip: str = "5", rg_t: str = "2011-02-04", rg_s: str = "27836", ad: str = "ÖRNEK KANUN") -> str:
        return f"1\t{mid}\t{no}\t{tertip}\t{rg_t}\t{rg_s}\t{ad}\n"

    def kucuk_sayfa(self, n: int = 20) -> None:
        c = self.calis("".join(self.satir(100000 + i, 1000 + i, ad=f"KANUN {i}") for i in range(n)), "--zorla")
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn(f"**{n} kayıt**", self.sayfa())

    def test_bos_dokum_sayfayi_silmez(self) -> None:
        once = self.sayfa()
        self.assertGreater(once.count("\n| "), 500, "test, dolu sayfayla başlamalı")
        for dokum in ("", "\n\n  \n"):
            c = self.calis(dokum)
            self.assertEqual(c.returncode, 1, c.stdout)
            self.assertIn("kayıt yok", c.stdout)
            self.assertEqual(self.sayfa(), once)
        c = self.calis("", "--zorla")
        self.assertEqual(c.returncode, 1, "boş döküm --zorla ile de yazılmamalı")
        self.assertEqual(self.sayfa(), once)

    def test_eksik_dokum_zorla_ister(self) -> None:
        once = self.sayfa()
        c = self.calis(self.satir(103273, 6098, ad="TÜRK BORÇLAR KANUNU"))
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("--zorla", c.stdout)
        self.assertEqual(self.sayfa(), once)
        self.kucuk_sayfa(20)
        self.assertEqual(self.calis("".join(self.satir(100000 + i, 1000 + i) for i in range(17))).returncode, 1)
        self.assertIn("**20 kayıt**", self.sayfa())
        self.assertEqual(self.calis("".join(self.satir(100000 + i, 1000 + i) for i in range(18))).returncode, 0)
        self.assertIn("**18 kayıt**", self.sayfa())

    def test_koken_notu_korunur(self) -> None:
        self.assertIn("Kimlikler Legaluga bağlayıcısı", self.sayfa())
        self.kucuk_sayfa(3)
        self.assertIn("11.12.2026 tarihinde derlendi. Kimlikler Legaluga bağlayıcısı", self.sayfa())
        c = self.calis("".join(self.satir(100000 + i, 1000 + i) for i in range(3)), "--kaynak-notu", "Yeni | not.")
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("derlendi. Yeni / not.\n", self.sayfa())
        self.assertNotIn("Legaluga", self.sayfa())

    def test_kanun_adi_duz_metin_yazilir(self) -> None:
        c = self.calis(self.satir(1, 2, ad="Örnek [ek] <işaret> _ad_ & başlık"), "--zorla")
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn(r"Örnek \[ek\] \<işaret\> \_ad\_ \& başlık", self.sayfa())

    def test_bagli_cikti_klasoru_reddedilir(self) -> None:
        hedef_klasor = (self.kasa / SAYFA).parent
        dis = hedef_klasor.rename(self.tmp / "ornek-klasor")
        once = (dis / "kanun-baglantilari.md").read_bytes()
        try:
            hedef_klasor.symlink_to(dis, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("simgesel bağ oluşturulamadı")
        sonuc = self.calis(self.satir(1, 2), "--zorla")
        self.assertEqual(sonuc.returncode, 1, sonuc.stdout + sonuc.stderr)
        self.assertIn("simgesel bağ", sonuc.stdout)
        self.assertEqual((dis / "kanun-baglantilari.md").read_bytes(), once)

    def test_alanlar_dogrulanir(self) -> None:
        self.kucuk_sayfa(2)
        once = self.sayfa()
        bozuklar = {
            "tertip çizgili": self.satir(1, 6098, tertip="5|x"),
            "tertip harfli": self.satir(1, 6098, tertip="beş"),
            "RG sayısı çizgili": self.satir(1, 6098, rg_s="27|836"),
            "RG sayısı bağlantılı": self.satir(1, 6098, rg_s="1 ([x](http://a))"),
            "RG tarihi TR biçimli": self.satir(1, 6098, rg_t="04.02.2011"),
            "RG tarihi olmayan gün": self.satir(1, 6098, rg_t="2011-02-30"),
            "numara üst simgeli": self.satir(1, "6098²"),
            "kimlik harfli": self.satir("10327x", 6098),
            "ad boş": self.satir(1, 6098, ad=" "),
            "alan eksik": "1\t2\t3\n",
            "aynı kimlik farklı ad": self.satir(1, 6098, ad="A KANUNU") + self.satir(1, 6098, ad="B KANUNU"),
            "aynı no+tertip iki kimlik": self.satir(1, 6098) + self.satir(2, 6098),
        }
        for ad, dokum in bozuklar.items():
            c = self.calis(dokum + self.satir(9, 9), "--zorla")
            self.assertEqual(c.returncode, 1, f"{ad}: {c.stdout}")
            self.assertIn("SORUN:", c.stdout, ad)
            self.assertNotIn("Traceback", c.stderr, ad)
            self.assertEqual(self.sayfa(), once, ad)
        c = calistir(self.kasa, "araclar/kanun_dizini.py", str(self.yaz("d.tsv", self.satir(1, 2))), "--tarih", "11.12.2026", "--zorla")
        self.assertEqual(c.returncode, 1, "geçersiz --tarih")
        self.assertEqual(self.sayfa(), once)
        c = calistir(self.kasa, "araclar/kanun_dizini.py", str(self.kasa / "olmayan.tsv"), "--zorla")
        self.assertEqual(c.returncode, 1)
        self.assertNotIn("Traceback", c.stderr)

    def test_gecerli_alanlar_ve_tablo_butunlugu(self) -> None:
        dokum = (
            self.satir(103273, 6098, ad="TÜRK | BORÇLAR KANUNU") * 2  # birebir yineleme tek satır
            + self.satir(105442, 7, tertip="3", rg_t="1921-02-14T00:00:00", rg_s="2", ad="ESKİ KANUN")
            + self.satir(104000, 2828, tertip="", rg_t="", rg_s="18059 (Mükerrer)", ad="MÜKERRER KANUN")
            + "1 ||| 104001 ||| 4721 ||| 5 |||  |||  ||| TÜRK MEDENİ KANUNU\n"
        )
        c = self.calis(dokum, "--zorla")
        self.assertEqual(c.returncode, 0, c.stdout)
        sayfa = self.sayfa()
        self.assertIn("**4 kayıt**, 11.12.2026 tarihinde derlendi.", sayfa)
        self.assertIn("| 6098 | 5 | TÜRK / BORÇLAR KANUNU | 04.02.2011 | 27836 | [aç](https://mevzuat.adalet.gov.tr/mevzuat/103273) |", sayfa)
        self.assertIn("| 7 | 3 | ESKİ KANUN | 14.02.1921 | 2 |", sayfa)
        self.assertIn("| 2828 | 5 | MÜKERRER KANUN |  | 18059 (Mükerrer) |", sayfa)
        satirlar = [s for s in sayfa.splitlines() if s.startswith("| ") and "adalet.gov.tr" in s]
        self.assertEqual(len(satirlar), 4)
        for s in satirlar:
            self.assertEqual(s.count("|"), 8, f"sütun sayısı bozuk: {s}")
        self.assertEqual([s.split("|")[1].strip() for s in satirlar], ["7", "2828", "4721", "6098"], "numara sırası")
        self.assertFalse(list((self.kasa / "30-bilgi/mevzuat").glob("*.tmp")), "geçici dosya kalmamalı")


DOSYA = """---
tur: dosya
dosya_no: {no}
durum: acik
{gizlilik}is_turu: dava
muvekkil: "{muvekkil}"
karsi_taraf: "{karsi}"
---

# {no}

ortakifade {govde}
"""

MUVEKKIL = """---
tur: muvekkil
ad: "{ad}"
kisi_turu: gercek
---

# Not

ortakifade {govde}
"""


class Ara(UdfTaban):
    def setUp(self) -> None:
        super().setUp()
        # Bu test dosyası kopyada kalırsa aranan ifadeyi ve kanarya metinlerini kendisi içerir
        (self.kasa / "testler" / "test_araclar.py").unlink()
        d = "10-dosyalar/"
        # yerel dosya: yalnızca dosya.md ön bilgisi aranır
        self.yaz(d + "2026-101-yerel/dosya.md", DOSYA.format(
            no="2026-101", gizlilik="gizlilik: yerel\n", muvekkil="[[20-muvekkiller/yerel-muvekkil|Y. M.]]",
            karsi="Onbilgi Ortakifade Karşı Taraf", govde="KANARYA-YEREL-GOVDE"))
        self.yaz(d + "2026-101-yerel/notlar/gorusme.md", "ortakifade KANARYA-YEREL-NOT\n")
        self.yaz(d + "2026-101-yerel/kronoloji.md", "ortakifade KANARYA-YEREL-KRONOLOJI\n")
        self.yaz(d + "2026-101-yerel/belgeler/maskeli/m.md", "ortakifade KANARYA-YEREL-MASKELI\n")
        self.udf(d + "2026-101-yerel/belgeler/karar.udf", {"content.xml": sar("<content>ortakifade KANARYA-YEREL-UDF</content>")})
        # hassas dosya: belgeler/ açılmaz, belgeler/maskeli/ ve notlar aranır
        self.yaz(d + "2026-102-hassas/dosya.md", DOSYA.format(
            no="2026-102", gizlilik='gizlilik: "Hassas"\n', muvekkil="[[diger-muvekkil]]", karsi="K", govde="HASSAS-GOVDE-ARANIR"))
        self.yaz(d + "2026-102-hassas/Belgeler/asil.md", "ortakifade KANARYA-HASSAS-ASIL\n")
        self.yaz(d + "2026-102-hassas/Belgeler/alt/derin.txt", "ortakifade KANARYA-HASSAS-DERIN\n")
        self.udf(d + "2026-102-hassas/Belgeler/asil.udf", {"content.xml": sar("<content>ortakifade KANARYA-HASSAS-UDF</content>")})
        self.yaz(d + "2026-102-hassas/Belgeler/Maskeli/m.md", "ortakifade [KİŞİ_1] MASKELI-KOPYA-ARANIR\n")
        self.yaz(d + "2026-102-hassas/notlar/n.md", "ortakifade HASSAS-NOT-ARANIR\n")
        # standart dosya: her şey aranır, anahtar dosyaları hariç
        self.yaz(d + "2026-103-standart/dosya.md", DOSYA.format(
            no="2026-103", gizlilik="", muvekkil="[[diger-muvekkil]]", karsi="K", govde="STANDART-GOVDE-ARANIR"))
        self.udf(d + "2026-103-standart/belgeler/karar.udf", {"content.xml": GERCEK_BICIM.replace("T.C.", "T.C. ORTAKİFADE UDF-METNI-ARANIR"), "sign.sgn": "x"})
        self.udf(d + "2026-103-standart/belgeler/bozuk.udf", {"baska.xml": "<a/>"})
        self.yaz(d + "2026-103-standart/belgeler/ANAHTAR.JSON", '{"[KİŞİ_1]": "ortakifade KANARYA-ANAHTAR-JSON"}')
        self.yaz(d + "2026-103-standart/belgeler/Maskeli_Anahtar/a.md", "ortakifade KANARYA-ANAHTAR-KLASOR\n")
        self.yaz(d + "2026-103-standart/belgeler/tarama.pdf", "ortakifade PDF-ARANMAZ\n")
        # düzeyi bilinmeyenler yerel sayılır
        self.yaz(d + "2026-104-kunyesiz/notlar/a.md", "ortakifade KANARYA-KUNYESIZ\n")
        self.yaz(d + "2026-105-taninmayan/dosya.md", DOSYA.format(
            no="2026-105", gizlilik="gizlilik: çok gizli\n", muvekkil="Düz Adlı Müvekkil", karsi="K", govde="KANARYA-TANINMAYAN"))
        self.yaz(d + "2026-106-onbilgisiz/dosya.md", "# Ön bilgisi yok\n\nortakifade KANARYA-ONBILGISIZ\n")
        # ara klasör içindeki dosya klasörü
        self.yaz(d + "kapananlar/2025-001-eski/dosya.md", DOSYA.format(
            no="2025-001", gizlilik="gizlilik: YEREL\n", muvekkil="[[yerel-muvekkil]]", karsi="K", govde="KANARYA-ARA-KLASOR"))
        # müvekkil notları
        self.yaz("20-muvekkiller/yerel-muvekkil.md", MUVEKKIL.format(ad="Yerel Ortakifade Müvekkil", govde="KANARYA-MUVEKKIL-GOVDE"))
        self.yaz("20-muvekkiller/baska-ad.md", MUVEKKIL.format(ad="Düz Adlı Müvekkil", govde="KANARYA-MUVEKKIL-DUZ-AD"))
        self.yaz("20-muvekkiller/diger-muvekkil.md", MUVEKKIL.format(ad="Diğer", govde="DIGER-MUVEKKIL-ARANIR"))
        # kök düzeyinde anahtar ve simgesel bağ
        self.yaz("30-bilgi/Anahtar.json", '{"x": "ortakifade KANARYA-KOK-ANAHTAR"}')
        self.yaz("30-bilgi/konular/deneme.md", "Sözleşmenin FESHİ ve ıslah; ortakifade BILGI-ARANIR\n")
        self.dis = Path(self._tmp.name) / "dis"
        self.dis.mkdir()
        (self.dis / "gizli.md").write_text("ortakifade KANARYA-BAG-DOSYA\n", encoding="utf-8")
        try:
            os.symlink(self.dis / "gizli.md", self.kasa / "30-bilgi" / "bag.md")
            os.symlink(self.dis, self.kasa / "30-bilgi" / "bag-klasor")
            os.symlink(self.kasa / "10-dosyalar" / "2026-101-yerel", self.kasa / "30-bilgi" / "yerele-bag")
            self.bag = True
        except OSError:
            self.bag = False

    def ara(self, *arg: str) -> subprocess.CompletedProcess:
        return calistir(self.kasa, "araclar/ara.py", *arg)

    def temiz(self, c: subprocess.CompletedProcess) -> str:
        self.assertNotIn("Traceback", c.stderr)
        self.assertNotIn("KANARYA", c.stdout + c.stderr, "dışlanan içerik çıktıya sızdı")
        return c.stdout

    def test_dislamalar_ve_taranmayanlar(self) -> None:
        c = self.ara("ortakifade")
        self.assertEqual(c.returncode, 0, c.stderr)
        cikti = self.temiz(c)
        for beklenen in (
            "HASSAS-GOVDE-ARANIR", "HASSAS-NOT-ARANIR", "MASKELI-KOPYA-ARANIR", "STANDART-GOVDE-ARANIR",
            "UDF-METNI-ARANIR", "DIGER-MUVEKKIL-ARANIR", "BILGI-ARANIR",
            'karsi_taraf: "Onbilgi Ortakifade Karşı Taraf"', 'ad: "Yerel Ortakifade Müvekkil"',
        ):
            self.assertIn(beklenen, cikti)
        self.assertNotIn("PDF-ARANMAZ", cikti)
        self.assertRegex(cikti, r"10-dosyalar/2026-103-standart/belgeler/karar\.udf:1: T\.C\. ORTAKİFADE")
        self.assertRegex(cikti, r"10-dosyalar/2026-101-yerel/dosya\.md:\d+: karsi_taraf")
        govde, _, taranmayan = cikti.partition("\nTaranmayanlar:\n")
        self.assertTrue(taranmayan, "Taranmayanlar başlığı yok")
        for yol, neden in (
            ("10-dosyalar/2026-101-yerel/", "yerel dosya"),
            ("10-dosyalar/kapananlar/2025-001-eski/", "yerel dosya"),
            ("10-dosyalar/2026-102-hassas/Belgeler/", "hassas dosyanın belgeleri"),
            ("10-dosyalar/2026-103-standart/belgeler/ANAHTAR.JSON", "anahtar dosyası"),
            ("10-dosyalar/2026-103-standart/belgeler/Maskeli_Anahtar/", "anahtar dosyası"),
            ("30-bilgi/Anahtar.json", "anahtar dosyası"),
            ("10-dosyalar/2026-103-standart/belgeler/bozuk.udf", "okunamadı"),
            ("10-dosyalar/2026-104-kunyesiz/", "yerel sayıldı"),
            ("10-dosyalar/2026-105-taninmayan/", "yerel sayıldı"),
            ("10-dosyalar/2026-106-onbilgisiz/", "yerel sayıldı"),
            ("20-muvekkiller/yerel-muvekkil.md", "yerel dosyası olan müvekkilin notu"),
            ("20-muvekkiller/baska-ad.md", "yerel dosyası olan müvekkilin notu"),
        ):
            self.assertRegex(taranmayan, rf"(?m)^- {yol}: .*{neden}", yol)
        self.assertRegex(taranmayan, r"desteklenmeyen türde \d+ dosya.*\.pdf 1")
        if self.bag:
            for yol in ("30-bilgi/bag.md", "30-bilgi/bag-klasor", "30-bilgi/yerele-bag"):
                self.assertRegex(taranmayan, rf"(?m)^- {yol}: simgesel bağ", yol)
        # dışlanan klasörlerin içinden tek satır bile eşleşme olarak gelmemeli
        self.assertNotRegex(govde, r"(?m)^10-dosyalar/2026-101-yerel/(?!dosya\.md:)")
        self.assertNotRegex(govde, r"(?m)^10-dosyalar/2026-102-hassas/Belgeler/(?!Maskeli/)")
        self.assertNotRegex(govde, r"(?mi)^\S*anahtar")

    def test_turkce_harf_duyarsiz(self) -> None:
        for ifade in ("ORTAKİFADE", "ORTAKIFADE", "ortakıfade", "sozlesmenin feshi", "SÖZLEŞMENİN FESHİ", "ISLAH", "islah"):
            cikti = self.temiz(self.ara(ifade, "--klasor", "30-bilgi/konular"))
            self.assertIn("30-bilgi/konular/deneme.md:1:", cikti, ifade)
        cikti = self.temiz(self.ara("sulh hukuk mahkemesi", "--klasor", "10-dosyalar/2026-103-standart"))
        self.assertIn("karar.udf:2: ÖRNEK 1. SULH HUKUK MAHKEMESİ", cikti)

    def test_klasor_secenegi_dislamayi_asamaz(self) -> None:
        for klasor in (
            "10-dosyalar/2026-101-yerel", "10-dosyalar/2026-101-yerel/notlar", "10-dosyalar/2026-101-yerel/kronoloji.md",
            "10-dosyalar/2026-101-yerel/belgeler/karar.udf", "10-dosyalar/2026-102-hassas/Belgeler",
            "10-dosyalar/2026-102-hassas/belgeler/asil.md", "10-dosyalar/2026-103-standart/belgeler/Maskeli_Anahtar",
            "10-dosyalar/2026-103-standart/belgeler/anahtar.json", "10-dosyalar/2026-104-kunyesiz/notlar",
            "10-DOSYALAR/2026-105-TANINMAYAN", "20-muvekkiller", "20-muvekkiller/yerel-muvekkil.md",
            str(self.kasa / "10-dosyalar" / "2026-101-yerel" / "notlar"),
        ):
            c = self.ara("ortakifade", "--klasor", klasor)
            cikti = self.temiz(c)
            if c.returncode == 0:
                self.assertIn("Taranmayanlar:", cikti, klasor)
                self.assertNotIn("Taranmayanlar:\n- yok", cikti, klasor)
        cikti = self.temiz(self.ara("ortakifade", "--klasor", "10-dosyalar/2026-101-yerel"))
        self.assertIn("karsi_taraf", cikti, "yerel dosyanın ön bilgisi aranabilir")
        cikti = self.temiz(self.ara("ortakifade", "--klasor", "10-dosyalar/2026-102-hassas/Belgeler"))
        self.assertIn("MASKELI-KOPYA-ARANIR", cikti)
        cikti = self.temiz(self.ara("ortakifade", "--klasor", "20-muvekkiller"))
        self.assertIn("DIGER-MUVEKKIL-ARANIR", cikti)
        self.assertIn("Yerel Ortakifade Müvekkil", cikti)
        for klasor in ("..", str(self.dis), "30-bilgi/bag-klasor", "30-bilgi/yerele-bag/notlar", ".git", "olmayan"):
            c = self.ara("ortakifade", "--klasor", klasor)
            self.temiz(c)
            self.assertEqual(c.returncode, 2, klasor)
            self.assertEqual(c.stdout, "", klasor)

    def test_dislamayi_kaldiran_secenek_yok(self) -> None:
        for secenek in ("--tam-erisim", "--hepsi", "--yerel-dahil"):
            c = self.ara("ortakifade", secenek)
            self.temiz(c)
            self.assertEqual(c.returncode, 2, secenek)
        self.assertEqual(self.ara("  ").returncode, 2)

    def test_korunan_yollar_kapsam_daraltilinca_da_atlanir(self) -> None:
        belge = "10-dosyalar/2026-103-standart/belgeler/"
        self.yaz(belge + "karar.xml.txt", "ortakifade KANARYA-MASKESIZ\n")
        self.yaz(belge + "maskeli/karar.txt", "ortakifade MASKELI-KARAR\n")
        self.yaz("30-bilgi/.env.ornek.json", '{"not": "ortakifade KANARYA-AYAR"}')
        self.yaz("30-bilgi/maskeleme_anahtar.json", '{"not": "ortakifade KANARYA-ANAHTAR"}')
        self.yaz("00-gelen/siniflanmamis.txt", "ortakifade KANARYA-GELEN\n")
        self.assertIn("MASKELI-KARAR", self.temiz(self.ara("ortakifade")))
        for yol in (belge + "karar.xml.txt", "30-bilgi/.env.ornek.json", "00-gelen"):
            self.temiz(self.ara("ortakifade", "--klasor", yol))

    def test_gizlilik_alani_tirnakli_veya_belirsizse_govde_korunur(self) -> None:
        for gizlilik in ('"gizlilik": yerel\n', "gizlilik: yerel\ngizlilik: standart\n"):
            with self.subTest(gizlilik=gizlilik):
                self.yaz("10-dosyalar/2026-107-ornek/dosya.md", DOSYA.format(
                    no="2026-107", gizlilik=gizlilik, muvekkil="[[yerel-muvekkil]]",
                    karsi="K", govde="KANARYA-GIZLILIK"))
                self.temiz(self.ara("ortakifade", "--klasor", "10-dosyalar/2026-107-ornek"))

    def test_ic_ice_dosyanin_gizliligi_ve_muvekkil_baglanti_adi(self) -> None:
        alt = "10-dosyalar/2026-103-standart/arsiv/2026-107-ornek"
        self.yaz(alt + "/dosya.md", DOSYA.format(
            no="2026-107", gizlilik="gizlilik: yerel\n",
            muvekkil="[[20-muvekkiller/eski-not|Örnek Birim]]",
            karsi="K", govde="KANARYA-ALT-KUNYE"))
        self.yaz(alt + "/notlar/ornek.md", "ortakifade KANARYA-ALT-NOT\n")
        self.yaz("20-muvekkiller/yeni-not.md", MUVEKKIL.format(ad="Örnek Birim", govde="KANARYA-YENI-NOT"))
        self.assertIn(alt + "/", self.temiz(self.ara("ortakifade")))
        for yol in (alt + "/notlar", "20-muvekkiller/yeni-not.md"):
            c = self.ara("ortakifade", "--klasor", yol)
            self.assertEqual(c.returncode, 0, c.stderr)
            self.temiz(c)

    def test_yalniz_ad_ve_sonuc_siniri(self) -> None:
        self.yaz("30-bilgi/konular/cok.md", "".join(f"ortakifade satır {i}\n" for i in range(250)))
        cikti = self.temiz(self.ara("ortakifade", "--yalniz-ad"))
        self.assertIn("30-bilgi/konular/cok.md: 250 eşleşme", cikti)
        self.assertIn("10-dosyalar/2026-101-yerel/dosya.md: 1 eşleşme", cikti)
        self.assertNotIn("satır 3", cikti, "--yalniz-ad bağlam yazmamalı")
        self.assertIn("Taranmayanlar:", cikti)
        cikti = self.temiz(self.ara("ortakifade", "--klasor", "30-bilgi/konular"))
        self.assertEqual(len([s for s in cikti.splitlines() if s.startswith("30-bilgi/konular/")]), 200)
        self.assertIn("251 eşleşme", cikti)
        self.assertRegex(cikti, r"ilk 200 eşleşme gösterildi; 51 eşleşme daha var")

    def test_uzun_satir_kirpilir_ve_eslesme_yok(self) -> None:
        self.yaz("30-bilgi/konular/uzun.md", "a" * 3000 + " BULUNACAKSOZ " + "b" * 3000 + "\n")
        cikti = self.temiz(self.ara("bulunacaksoz"))
        satir = next(s for s in cikti.splitlines() if s.startswith("30-bilgi/konular/uzun.md:1:"))
        self.assertIn("BULUNACAKSOZ", satir)
        self.assertLess(len(satir), 260)
        c = self.ara("hicbiryerdeolmayanifade")
        self.assertEqual(c.returncode, 0)
        cikti = self.temiz(c)
        self.assertIn("Eşleşme yok", cikti)
        self.assertIn("Taranmayanlar:", cikti)

    def test_salt_okunur_ve_aga_cikmaz(self) -> None:
        def durum() -> dict[str, tuple[int, int]]:
            return {
                str(p.relative_to(self.kasa)): (p.lstat().st_size, p.lstat().st_mtime_ns)
                for p in sorted(self.kasa.rglob("*")) if ".git" not in p.parts
            }
        once = durum()
        ortam = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        subprocess.run([sys.executable, "araclar/ara.py", "ortakifade"], cwd=self.kasa, capture_output=True, env=ortam, timeout=120)
        self.assertEqual(durum(), once, "arama kasada hiçbir şeyi değiştirmemeli (__pycache__ dâhil)")
        kod = (self.kasa / "araclar" / "ara.py").read_text(encoding="utf-8")
        for yasak in ("urllib", "requests", "socket", "subprocess", "http.client", "open(yol, \"w", "write_text", "os.remove", "shutil"):
            self.assertNotIn(yasak, kod, f"arama betiği {yasak} kullanmamalı")


del GeciciKasa, UdfTaban  # yardımcı sınıflar bu modülde ayrıca test olarak toplanmasın

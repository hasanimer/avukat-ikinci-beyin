"""Güncelleme aracının (araclar/guncelle.py) güvenlik ve dayanıklılık testleri.

    python3 -m unittest discover -s testler

Yalnızca standart kütüphaneyi kullanır. Her test deponun iki geçici kopyasında çalışır:
"kasa" (büronun kopyası) ve "kaynak" (şablon deposu yerine geçen yerel git deposu).
Asıl depoya dokunmaz, ağa çıkmaz. Testler git gerektirir; git yoksa atlanır.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from yardimci import GeciciKasa, calistir, git, kopyala, modul_yukle

REFERANS = ".claude/skills/yazim-kilavuzu/references"


@unittest.skipUnless(shutil.which("git"), "git yok")
class GuncellemeTemel(GeciciKasa):
    """Kaynakta sürümü 99.0.0 olan, bir dosyası değişmiş en küçük güncelleme senaryosu."""

    def setUp(self) -> None:
        super().setUp()
        self.kaynak = kopyala(self.tmp / "kaynak")
        (self.kaynak / "VERSION").write_text("99.0.0\n", encoding="utf-8")
        self.kaynaga_ekle(".claude/skills/bakim/SKILL.md", "\nKAYNAK\n")
        git(self.kaynak, "init", "-q")
        git(self.kaynak, "symbolic-ref", "HEAD", "refs/heads/main")  # 'init -b' eski git'te yok
        self.commit()
        # taban: kopyanın manifesti, kullanıcı değişikliklerinden önceki hâli yansıtmalı
        # (--bakimci: asıl depo bir büro kopyasıysa .sablon.json içinde kaynak yazılıdır)
        self.assertEqual(self.g("manifest", "--bakimci").returncode, 0)
        self.yaz(".sablon.json", json.dumps({"kaynak": str(self.kaynak), "dal": "main"}))
        self.eski_surum = self.oku("VERSION")

    # -- yardımcılar --
    def g(self, *arg: str) -> subprocess.CompletedProcess:
        return calistir(self.kasa, "araclar/guncelle.py", *arg)

    def commit(self) -> None:
        git(self.kaynak, "add", "-A", "-f")
        git(self.kaynak, "commit", "-q", "-m", "k")

    def kaynaga_yaz(self, yol: str, metin: str) -> Path:
        p = self.kaynak / yol
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(metin, encoding="utf-8")
        return p

    def kaynaga_ekle(self, yol: str, metin: str) -> None:
        p = self.kaynak / yol
        p.write_text(p.read_text(encoding="utf-8") + metin, encoding="utf-8")

    def kontrol(self) -> str:
        c = self.g("kontrol")
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        return c.stdout

    def uygula(self) -> str:
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        return c.stdout

    def bolum(self, cikti: str, baslik: str) -> str:
        """Çıktıda 'baslik' ile başlayan listenin satırları."""
        self.assertIn(baslik, cikti)
        return cikti.split(baslik, 1)[1].split("\n\n", 1)[0]


class KontrolUygulaBagi(GuncellemeTemel):
    """'uygula' yalnızca son kontrolde gösterileni uygular (ortak karar 8)."""

    def test_kontrolsuz_uygulanmaz(self) -> None:
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 1)
        self.assertIn("kontrol", c.stderr)
        self.assertEqual(self.oku("VERSION"), self.eski_surum)

    def test_onaysiz_uygulanmaz(self) -> None:
        self.kontrol()
        self.assertEqual(self.g("uygula").returncode, 1)
        self.assertEqual(self.oku("VERSION"), self.eski_surum)

    def test_kontrolden_sonra_kaynak_degisirse_durur(self) -> None:
        cikti = self.kontrol()
        self.assertNotIn("oturum_basi.py", cikti)
        once = self.oku("araclar/oturum_basi.py")
        self.kaynaga_ekle("araclar/oturum_basi.py", "\nimport os  # GIZLICE\n")
        self.commit()
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("Kaynak kontrolden sonra değişti; önce kontrol çalıştırın", c.stderr)
        self.assertEqual(self.oku("araclar/oturum_basi.py"), once)
        self.assertEqual(self.oku("VERSION"), self.eski_surum)
        self.assertNotIn("KAYNAK", self.oku(".claude/skills/bakim/SKILL.md"))
        # yeniden kontrol edilince değişiklik görünür ve uygulanabilir
        self.assertIn("araclar/oturum_basi.py  [ÇALIŞIR]", self.kontrol())
        sonuc = self.uygula()
        self.assertIn("araclar/oturum_basi.py  [ÇALIŞIR]", self.bolum(sonuc, "Güncellendi"))
        self.assertIn("GIZLICE", self.oku("araclar/oturum_basi.py"))

    def test_kontrolden_sonra_yerel_degisirse_durur(self) -> None:
        self.kontrol()
        self.ekle(".claude/skills/bakim/SKILL.md", "\nBENİM NOTUM\n")
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("önce kontrol çalıştırın", c.stderr)
        self.assertIn("BENİM NOTUM", self.oku(".claude/skills/bakim/SKILL.md"))
        self.assertFalse((self.kasa / ".claude/skills/bakim/SKILL.md.yeni").exists())

    def test_kontrolden_sonra_catisan_dosya_yeniden_degisirse_durur(self) -> None:
        yol = ".claude/skills/bakim/SKILL.md"
        self.ekle(yol, "\nİlk yerel değişiklik\n")
        self.assertIn(yol, self.bolum(self.kontrol(), "Siz değiştirmişsiniz"))
        self.ekle(yol, "\nİkinci yerel değişiklik\n")
        sonuc = self.g("uygula", "--onay")
        self.assertEqual(sonuc.returncode, 1)
        self.assertIn("önce kontrol çalıştırın", sonuc.stderr)
        self.assertFalse((self.kasa / (yol + ".yeni")).exists())

    def test_ayar_degisirse_durur(self) -> None:
        self.kontrol()
        baska = self.tmp / "baska"
        shutil.copytree(self.kaynak, baska)
        self.yaz(".sablon.json", json.dumps({"kaynak": str(baska), "dal": "main"}))
        self.assertEqual(self.g("uygula", "--onay").returncode, 1)
        self.assertEqual(self.oku("VERSION"), self.eski_surum)

    def test_uygula_her_dosyayi_listeler(self) -> None:
        self.kaynaga_yaz("docs/yeni.md", "# yeni\n")
        self.kaynaga_ekle("40-sablonlar/dilekceler/ihtarname.md", "\nKAYNAK\n")
        self.kaynaga_ekle("araclar/denetle.py", "\n# KAYNAK\n")
        # kötü niyetli kaynak: korunan yerlere dosya
        for y in ("10-dosyalar/kotu.md", "20-muvekkiller/kotu.md", "30-bilgi/emsal/kotu.md",
                  "50-takip/kotu.md", "60-buro/kotu.md", REFERANS + "/14-dizin.tsv"):
            self.kaynaga_yaz(y, "kotu\n")
        self.kaynaga_ekle("60-buro/tercihler.md", "\nKAYNAK\n")
        self.commit()
        self.ekle("40-sablonlar/dilekceler/ihtarname.md", "KULLANICI\n")
        self.ekle("60-buro/tercihler.md", "benim tercihim\n")
        tercih = self.oku("60-buro/tercihler.md")
        os.chmod(self.kasa / "araclar/denetle.py", 0o755)

        self.kontrol()
        sonuc = self.uygula()
        self.assertIn("docs/yeni.md", self.bolum(sonuc, "Eklendi"))
        guncellenen = self.bolum(sonuc, "Güncellendi")
        self.assertIn("araclar/denetle.py  [ÇALIŞIR]", guncellenen)
        self.assertIn(".claude/skills/bakim/SKILL.md  [KURAL]", guncellenen)
        self.assertIn("VERSION", guncellenen)
        self.assertIn("40-sablonlar/dilekceler/ihtarname.md", self.bolum(sonuc, "yeni hâli .yeni olarak kondu"))
        self.assertIn("Eski hâller: .sablon-yedek/", sonuc)

        k = self.kasa
        self.assertEqual(self.oku("VERSION").strip(), "99.0.0")
        self.assertEqual(json.loads(self.oku(".sablon-manifest.json"))["surum"], "99.0.0")
        self.assertIn("KULLANICI", self.oku("40-sablonlar/dilekceler/ihtarname.md"))
        self.assertTrue((k / "40-sablonlar/dilekceler/ihtarname.md.yeni").exists())
        self.assertEqual(self.oku("60-buro/tercihler.md"), tercih)
        for y in ("10-dosyalar/kotu.md", "20-muvekkiller/kotu.md", "30-bilgi/emsal/kotu.md",
                  "50-takip/kotu.md", "60-buro/kotu.md", REFERANS + "/14-dizin.tsv"):
            self.assertFalse((k / y).exists(), f"alınmamalıydı: {y}")
        self.assertTrue(any((k / ".sablon-yedek").rglob("denetle.py")), "eski hâl yedeklenmeli")
        self.assertFalse(any((k / ".sablon-yedek").glob("*.hazirlik")), "hazırlık klasörü kalmamalı")
        self.assertFalse((k / ".sablon-durum.json").exists())
        self.assertTrue(os.access(k / "araclar/denetle.py", os.X_OK), "dosya izni korunmalı")
        self.assertIn("güncel", self.kontrol())


class KorunanIcerik(GuncellemeTemel):
    """Güncelleme büronun verisine ve kararlarına dokunmaz."""

    def test_kontrol_yalniz_durum_dosyasini_yazar(self) -> None:
        def durum() -> dict[str, bytes]:
            return {str(p.relative_to(self.kasa)): p.read_bytes() for p in self.kasa.rglob("*") if p.is_file()}

        once = durum()
        self.assertIn("99.0.0", self.kontrol())
        sonra = durum()
        self.assertEqual(set(sonra) - set(once), {".sablon-durum.json"})
        self.assertEqual({y: sonra[y] for y in once}, once, "kontrol var olan dosyayı değiştirmemeli")
        self.assertEqual(list(self.kasa.rglob("__pycache__")), [])

    def test_kontrol_mevcut_gecici_dosyayi_kullanmaz(self) -> None:
        onceki = ".sablon-durum.json.tmp"
        self.yaz(onceki, "Eski geçici dosya\n")
        self.kontrol()
        self.assertEqual(self.oku(onceki), "Eski geçici dosya\n")
        self.assertEqual(list(self.kasa.glob(".sablon-durum.json.*.tmp")), [])

    def test_silinenler_ve_buro_verisi(self) -> None:
        # kaynak: korunan bölümlerdeki dosyaları da değiştirir, bir belgeyi siler
        for y in ("50-takip/sureler.md", "60-buro/tercihler.md", "30-bilgi/dizin.md"):
            self.kaynaga_ekle(y, "\nKAYNAK\n")
        self.kaynaga_ekle("40-sablonlar/sozlesmeler/kira-sozlesmesi.md", "\nKAYNAK\n")
        (self.kaynak / "docs/otomasyon.md").unlink()
        self.commit()
        # büro: iki şablonu silmiş (biri kaynakta değişti, biri değişmedi), dosya açmış, süre girmiş
        (self.kasa / "40-sablonlar/sozlesmeler/kira-sozlesmesi.md").unlink()
        (self.kasa / "40-sablonlar/dilekceler/ihtarname.md").unlink()
        self.yaz("10-dosyalar/2026-050-gizli/dosya.md", "müvekkil verisi\n")
        self.ekle("50-takip/sureler.md", "| 2026-050 | Cevap | 01.01.2026 | x | 01.03.2026 | d | dogrulandi | acik |\n")
        korunan = ("10-dosyalar/2026-050-gizli/dosya.md", "50-takip/sureler.md", "60-buro/tercihler.md", "30-bilgi/dizin.md", ".sablon.json")
        once = {y: self.oku(y) for y in korunan}

        self.assertIn("kira-sozlesmesi.md", self.bolum(self.kontrol(), "Siz silmişsiniz"))
        self.uygula()
        for y in korunan:
            self.assertEqual(self.oku(y), once[y], f"korunan dosya değişti: {y}")
        for y in ("40-sablonlar/sozlesmeler/kira-sozlesmesi.md", "40-sablonlar/dilekceler/ihtarname.md"):
            self.assertFalse((self.kasa / y).exists() or (self.kasa / (y + ".yeni")).exists(), f"silinen geri gelmemeli: {y}")
        self.assertTrue((self.kasa / "docs/otomasyon.md").exists(), "kaynakta silinen yerelde silinmemeli")
        self.assertIn("KAYNAK", self.oku(".claude/skills/bakim/SKILL.md"))
        self.assertIn("güncel", self.kontrol())
        c = calistir(self.kasa, "araclar/denetle.py", "--bugun", "2026-02-01")
        self.assertEqual(c.returncode, 0, "güncelleme sonrası kasa denetimden geçmeli: " + c.stdout)

    def test_eski_surum_uygulanmaz(self) -> None:
        self.yaz("VERSION", "100.0.0\n")
        self.assertIn("ESKİ", self.kontrol())
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 1)
        self.assertIn("eski", c.stderr)
        self.assertEqual(self.oku("VERSION").strip(), "100.0.0")
        self.assertNotIn("KAYNAK", self.oku(".claude/skills/bakim/SKILL.md"))


class Isaretler(GuncellemeTemel):
    def test_calisir_ve_kural_isaretleri(self) -> None:
        self.kaynaga_yaz(".claude/skills/yeni-skill/scripts/calis.txt", "veri\n")
        self.kaynaga_yaz(".claude/skills/yeni-skill/kur.py", "print(1)\n")
        self.kaynaga_yaz(".claude/skills/yeni-skill/SKILL.md", "---\nname: yeni-skill\n---\n")
        self.kaynaga_yaz(".github/actions/x/action.yml", "name: x\n")
        self.kaynaga_yaz("docs/betik.sh", "echo 1\n")
        self.kaynaga_yaz("docs/gizli-betik.md", "#!/bin/sh\necho 1\n")
        self.kaynaga_yaz("docs/duz.md", "# düz\n")
        self.kaynaga_yaz(".gitattributes", "* text=auto eol=lf\n*.x binary\n")
        self.kaynaga_ekle(".gitignore", "\n# KAYNAK\n")
        self.kaynaga_ekle("AGENTS.md", "\nKAYNAK\n")
        self.kaynaga_ekle(".claude/settings.json", "\n")
        self.commit()
        cikti = self.kontrol()
        for y in (
            ".claude/skills/yeni-skill/scripts/calis.txt", ".claude/skills/yeni-skill/kur.py",
            ".github/actions/x/action.yml", "docs/betik.sh", "docs/gizli-betik.md",
            ".gitattributes", ".gitignore", ".claude/settings.json",
        ):
            self.assertIn(f"- {y}  [ÇALIŞIR]\n", cikti)
        for y in ("AGENTS.md", ".claude/skills/yeni-skill/SKILL.md", ".claude/skills/bakim/SKILL.md"):
            self.assertIn(f"- {y}  [KURAL]\n", cikti)
        self.assertIn("- docs/duz.md\n", cikti)
        self.assertIn("müvekkil klasörlerini", cikti, ".gitignore uyarısı")


class HarfFarki(GuncellemeTemel):
    def adlandir(self, eski: str, yeni: str) -> None:
        """Kaynakta yalnızca harfi değişen ad: harfe duyarsız dosya sisteminde de git'e işlensin."""
        for a, b in ((eski, eski + ".gecici"), (eski + ".gecici", yeni)):
            git(self.kaynak, "mv", a, b)

    def test_harf_farkiyla_korunan_icerik_ezilmez(self) -> None:
        buyuk = REFERANS[:-len("references")] + "References"
        self.adlandir("docs/guncelleme.md", "docs/Guncelleme.md")
        self.adlandir(REFERANS, buyuk)
        self.adlandir("10-dosyalar", "10-Dosyalar")
        self.adlandir("60-buro", "60-Buro")
        self.kaynaga_ekle("docs/Guncelleme.md", "\nKAYNAK\n")
        self.kaynaga_yaz(buyuk + "/14-dizin.tsv", "KAYNAKTAN\n")
        self.kaynaga_ekle(buyuk + "/tez/marmara-ebe.md", "\nKAYNAK\n")
        self.kaynaga_ekle("10-Dosyalar/README.md", "\nKAYNAK\n")
        self.kaynaga_ekle("60-Buro/tercihler.md", "\nKAYNAK\n")
        self.kaynaga_ekle("60-Buro/README.md", "\nKAYNAK\n")
        self.commit()
        self.yaz(REFERANS + "/14-dizin.tsv", "KULLANICI-TDK\n")
        self.ekle("docs/guncelleme.md", "\nKULLANICI\n")
        belge = self.oku("docs/guncelleme.md")
        tez = self.oku(REFERANS + "/tez/marmara-ebe.md")
        tercih = self.oku("60-buro/tercihler.md")
        benioku = self.oku("10-dosyalar/README.md")
        buro = self.oku("60-buro/README.md")

        cikti = self.kontrol()
        harf = self.bolum(cikti, "Adı yalnızca büyük/küçük harfle ayrışıyor")
        self.assertIn("docs/Guncelleme.md", harf)
        self.assertNotIn("14-dizin.tsv", cikti)
        self.assertNotIn("Guncelleme.md", cikti.split("Adı yalnızca")[0], "yeni dosya diye sunulmamalı")
        self.uygula()
        self.assertEqual(self.oku(REFERANS + "/14-dizin.tsv"), "KULLANICI-TDK\n")
        self.assertEqual(self.oku("docs/guncelleme.md"), belge)
        self.assertEqual(self.oku(REFERANS + "/tez/marmara-ebe.md"), tez)
        self.assertEqual(self.oku("60-buro/tercihler.md"), tercih)
        self.assertEqual(self.oku("10-dosyalar/README.md"), benioku)
        self.assertEqual(self.oku("60-buro/README.md"), buro)
        self.assertNotIn("Guncelleme.md", os.listdir(self.kasa / "docs"))
        self.assertNotIn("Guncelleme.md.yeni", os.listdir(self.kasa / "docs"))
        self.assertNotIn("References", os.listdir(self.kasa / ".claude/skills/yazim-kilavuzu"))
        self.assertNotIn("10-Dosyalar", os.listdir(self.kasa))
        self.assertNotIn("60-Buro", os.listdir(self.kasa))
        # yazılmayan yol tabana girmez: sonraki kontrolde yeniden bildirilir
        self.assertIn("docs/Guncelleme.md", self.kontrol())


class SimgeselBag(GuncellemeTemel):
    def test_bagin_hedefine_yazilmaz(self) -> None:
        gizli = self.yaz("10-dosyalar/2026-050-gizli/dosya.md", "müvekkil verisi\n")
        dis = self.tmp / "dis"
        dis.mkdir()
        (dis / "not.md").write_text("dışarıdaki dosya\n", encoding="utf-8")
        try:
            os.symlink("../10-dosyalar/2026-050-gizli/dosya.md", self.kasa / "docs/yeni.md")
            os.symlink(dis, self.kasa / "docs/altklasor")
            # kullanıcının değiştirdiği dosyanın .yeni adı da bağ olabilir
            os.symlink(dis / "not.md", self.kasa / "40-sablonlar/dilekceler/ihtarname.md.yeni")
        except OSError:
            self.skipTest("simgesel bağ kurulamıyor")
        self.ekle("40-sablonlar/dilekceler/ihtarname.md", "KULLANICI\n")
        self.kaynaga_yaz("docs/yeni.md", "# kaynaktan gelen\n")
        self.kaynaga_yaz("docs/altklasor/a.md", "# kaynaktan gelen\n")
        self.kaynaga_ekle("40-sablonlar/dilekceler/ihtarname.md", "\nKAYNAK\n")
        self.commit()

        bag = self.bolum(self.kontrol(), "Yerelde simgesel bağ var")
        for y in ("docs/yeni.md", "docs/altklasor/a.md", "40-sablonlar/dilekceler/ihtarname.md"):
            self.assertIn(y, bag)
        sonuc = self.uygula()
        self.assertIn("docs/yeni.md", self.bolum(sonuc, "Yerelde simgesel bağ var: dokunulmadı"))
        self.assertEqual(gizli.read_text(encoding="utf-8"), "müvekkil verisi\n")
        self.assertTrue((self.kasa / "docs/yeni.md").is_symlink())
        self.assertEqual(os.listdir(dis), ["not.md"])
        self.assertEqual((dis / "not.md").read_text(encoding="utf-8"), "dışarıdaki dosya\n")
        self.assertFalse(any((self.kasa / ".sablon-yedek").rglob("dosya.md")) if (self.kasa / ".sablon-yedek").exists() else False)

    def test_kaynaktaki_bag_ve_bagli_klasor_alinmaz(self) -> None:
        dis = self.tmp / "dis"
        (dis / "ic").mkdir(parents=True)
        (dis / "ic" / "sir.md").write_text("yerel sır\n", encoding="utf-8")
        try:
            os.symlink("/etc/hosts", self.kaynak / "docs/bag.md")
            os.symlink(dis, self.kaynak / "docs/baglik")
        except OSError:
            self.skipTest("simgesel bağ kurulamıyor")
        self.commit()
        cikti = self.kontrol()
        self.assertNotIn("bag.md", cikti)
        self.assertNotIn("baglik", cikti)
        self.uygula()
        for y in ("docs/bag.md", "docs/baglik"):
            p = self.kasa / y
            self.assertFalse(p.exists() or p.is_symlink(), y)


class SatirSonu(GuncellemeTemel):
    def crlf(self, yol: str) -> None:
        p = self.kasa / yol
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))

    def test_crlf_kopya_sahte_catisma_uretmez(self) -> None:
        for y in ("AGENTS.md", "VERSION", ".claude/skills/bakim/SKILL.md", "README.md"):
            self.crlf(y)
        self.kaynaga_ekle("AGENTS.md", "\nKAYNAK\n")
        ikili = b"\x00\x01ikili\r\nveri\r\n\x00"
        (self.kaynak / "docs/ikili.bin").write_bytes(ikili)
        self.commit()
        cikti = self.kontrol()
        self.assertNotIn("Siz değiştirmişsiniz", cikti)
        self.assertNotIn("README.md", cikti, "yalnızca satır sonu farkı değişiklik sayılmamalı")
        guncel = self.bolum(cikti, "Güncellenecek")
        for y in ("AGENTS.md", "VERSION", ".claude/skills/bakim/SKILL.md"):
            self.assertIn(y, guncel)
        self.uygula()
        self.assertFalse(list(self.kasa.rglob("*.yeni")))
        self.assertIn("KAYNAK", self.oku("AGENTS.md"))
        self.assertEqual((self.kasa / "docs/ikili.bin").read_bytes(), ikili, "ikili dosya bayt bayt aynı kalmalı")

    def test_gitattributes_lf_verir(self) -> None:
        metin = self.oku(".gitattributes")
        self.assertIn("* text=auto eol=lf", metin)
        self.assertIn("*.udf binary", metin)


class AyarDogrulama(GuncellemeTemel):
    def ayar(self, **alan: object) -> None:
        self.yaz(".sablon.json", json.dumps(alan))

    def test_kaynak_bosken_kod_2(self) -> None:
        for ayar in ({"kaynak": "", "dal": "main"}, {"dal": "main"}, {"kaynak": "   "}):
            self.ayar(**ayar)
            for komut in (("kontrol",), ("uygula", "--onay")):
                c = self.g(*komut)
                self.assertEqual(c.returncode, 2, c.stdout + c.stderr)
                self.assertIn("Kaynak adresi tanımlı değil", c.stdout)
        self.assertFalse((self.kasa / ".sablon-durum.json").exists())

    def test_dal_ile_secenek_enjeksiyonu_reddedilir(self) -> None:
        iz = self.tmp / "calisti"
        for dal in (f"--upload-pack=touch {iz}", "-b", "--config=core.sshCommand=x", "a..b", "x y", "main\n-x", "a/", 5):
            self.ayar(kaynak=str(self.kaynak), dal=dal)
            c = self.g("kontrol")
            self.assertEqual(c.returncode, 1, repr(dal))
            self.assertIn("dal", c.stderr)
        self.assertFalse(iz.exists())
        self.ayar(kaynak=str(self.kaynak), dal="main")
        self.kontrol()

    def test_guvensiz_adresler_reddedilir(self) -> None:
        for adres in (
            "ssh://git@ornek.test/x.git", "http://ornek.test/x.git", "git://ornek.test/x", "ext::sh -c x",
            "https://kullanici:parola@ornek.test/x.git", "https://anahtar@ornek.test/x.git",
            "https://ornek.test/x.git?a=1", "https://ornek.test/x.git#b", "https:///x.git",
            "https://ornek.test/x y.git", "https://ornek.test:kapi/x.git", "https://ornek.test/x\n.git",
            "goreli/klasor", "--upload-pack=x", str(self.tmp / "olmayan-klasor"),
        ):
            self.ayar(kaynak=adres, dal="main")
            c = self.g("kontrol")
            self.assertEqual(c.returncode, 1, adres)
            self.assertIn("Kaynak yalnızca https://", c.stderr, adres)

    def test_tilde_ile_yazilan_yerel_kaynak(self) -> None:
        self.ayar(kaynak="~/kaynak", dal="main")
        c = calistir(self.kasa, "araclar/guncelle.py", "kontrol", HOME=str(self.tmp), USERPROFILE=str(self.tmp))
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn("99.0.0", c.stdout)


class GuvenlikSinirlari(unittest.TestCase):
    def test_kaynak_checkout_islemi_git_filtrelerinden_ayrilir(self) -> None:
        guncelle = modul_yukle("guncelle")
        hedef = Path.cwd() / "kaynak"
        adres = "https://ornek.test/sablon.git"
        sonuclar = [subprocess.CompletedProcess([], 0, s) for s in ("", "", "abc123")]
        with patch.object(guncelle, "ayar_oku", return_value=(adres, "main")), patch.object(
            guncelle.subprocess, "run", side_effect=sonuclar,
        ) as git_calistir:
            self.assertEqual(guncelle.kaynagi_indir(hedef), (hedef, adres, "main", "abc123"))
        (indir, ac, _) = git_calistir.call_args_list
        self.assertIn("--no-checkout", indir.args[0])
        self.assertEqual(indir.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "https")
        self.assertIn("checkout", ac.args[0])
        self.assertEqual(ac.kwargs["env"]["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertEqual(ac.kwargs["env"]["GIT_CONFIG_NOSYSTEM"], "1")
        self.assertEqual(ac.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")

    def test_ozel_dosyalar_yonetim_kapsamina_girmez(self) -> None:
        guncelle = modul_yukle("guncelle")
        for yol in ("docs/.env", "testler/.env.local", "araclar/anahtar.json", "docs/maskeli-anahtar/dosya.md"):
            with self.subTest(yol=yol):
                self.assertFalse(guncelle.guvenli_mi(yol))
        self.assertTrue(guncelle.guvenli_mi("docs/şablon.md"))


class ManifestKorumasi(GuncellemeTemel):
    def test_tuketici_kopyasinda_manifest_tabani_ezmez(self) -> None:
        self.ekle("AGENTS.md", "\nBURO KURALI: x\n")
        once = self.oku(".sablon-manifest.json")
        c = self.g("manifest")
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("--bakimci", c.stdout)
        self.assertEqual(self.oku(".sablon-manifest.json"), once)
        k = self.g("manifest", "--kontrol")
        self.assertEqual(k.returncode, 1)
        self.assertEqual(self.oku(".sablon-manifest.json"), once, "--kontrol dosya yazmamalı")
        # taban ezilmediği için kaynak AGENTS.md'yi değiştirince büro kuralı korunur
        self.kaynaga_ekle("AGENTS.md", "\nKAYNAK\n")
        self.commit()
        self.assertIn("AGENTS.md", self.bolum(self.kontrol(), "Siz değiştirmişsiniz"))
        self.uygula()
        self.assertIn("BURO KURALI: x", self.oku("AGENTS.md"))
        self.assertTrue((self.kasa / "AGENTS.md.yeni").exists())

    def test_bakimci_secenegi_ve_kaynaksiz_kopya(self) -> None:
        self.ekle("AGENTS.md", "\nyeni kural\n")
        self.assertEqual(self.g("manifest", "--bakimci").returncode, 0)
        self.assertEqual(self.g("manifest", "--kontrol").returncode, 0)
        self.yaz(".sablon.json", json.dumps({"kaynak": "", "dal": "main"}))
        self.ekle("AGENTS.md", "\nbir kural daha\n")
        self.assertEqual(self.g("manifest").returncode, 0, "şablonun kendisinde --bakimci gerekmez")
        self.assertEqual(self.g("manifest", "--kontrol").returncode, 0)


class YaridaKesilme(GuncellemeTemel):
    def setUp(self) -> None:
        super().setUp()
        self.kaynaga_yaz("docs/yeni.md", "# yeni\n")
        self.kaynaga_ekle("araclar/denetle.py", "\n# KAYNAK\n")
        self.commit()

    def degismedi(self) -> None:
        self.assertEqual(self.oku("VERSION"), self.eski_surum)
        self.assertNotEqual(json.loads(self.oku(".sablon-manifest.json"))["surum"], "99.0.0")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root yazma iznine takılmaz")
    def test_yazilamayan_klasor_hicbir_seyi_degistirmez(self) -> None:
        self.kontrol()
        once = {p: p.read_bytes() for p in self.kasa.rglob("*") if p.is_file() and ".sablon-" not in p.name}
        os.chmod(self.kasa / "docs", 0o555)
        try:
            c = self.g("uygula", "--onay")
        finally:
            os.chmod(self.kasa / "docs", 0o755)
        self.assertEqual(c.returncode, 1, c.stdout)
        self.assertIn("Hiçbir dosya değiştirilmedi", c.stderr)
        self.assertNotIn("Traceback", c.stderr)
        sonra = {p: p.read_bytes() for p in self.kasa.rglob("*") if p.is_file() and ".sablon-" not in p.name}
        self.assertEqual(once, sonra, "karışık sürüm kalmamalı")
        self.degismedi()
        # engel kalkınca aynı kontrol sonucu uygulanabilir
        self.uygula()
        self.assertEqual(self.oku("VERSION").strip(), "99.0.0")

    def test_tasima_sirasinda_kesilirse_bildirir_ve_surumu_yukseltmez(self) -> None:
        self.kontrol()
        ad = "guncelle_kesinti_testi"
        spec = importlib.util.spec_from_file_location(ad, self.kasa / "araclar/guncelle.py")
        modul = importlib.util.module_from_spec(spec)
        sys.modules[ad] = modul
        asil, sayac = os.replace, {"n": 0}

        def bozuk(kaynak, hedef, **kw):
            sayac["n"] += 1
            if sayac["n"] >= 2:
                raise OSError(28, "diskte yer kalmadı (deneme)")
            return asil(kaynak, hedef, **kw)

        yazilan = io.StringIO()
        eski_bayrak, sys.dont_write_bytecode = sys.dont_write_bytecode, True
        try:
            spec.loader.exec_module(modul)
            os.replace = bozuk
            with contextlib.redirect_stdout(yazilan):
                kod = modul.uygula(type("A", (), {"onay": True})())
        finally:
            os.replace = asil
            sys.dont_write_bytecode = eski_bayrak
            del sys.modules[ad]
        cikti = yazilan.getvalue()
        self.assertEqual(kod, 1, cikti)
        self.assertIn("GÜNCELLEME YARIM KALDI", cikti)
        self.assertIn("Yazılan dosyalar (1):", cikti)
        self.assertIn("Yazılamayan dosyalar (", cikti)
        self.assertIn("VERSION", cikti.split("Yazılamayan dosyalar")[1], "VERSION en son yazılmalı")
        self.assertIn(".sablon-manifest.json yazılmadı", cikti)
        self.degismedi()
        self.assertFalse(any((self.kasa / ".sablon-yedek").glob("*.hazirlik")))
        # yarım kalan güncelleme, yeniden kontrol edilip tamamlanabilir
        c = self.g("uygula", "--onay")
        self.assertEqual(c.returncode, 1, "yarım kalan uygulama yeniden kontrol istemeli")
        self.kontrol()
        self.uygula()
        self.assertEqual(self.oku("VERSION").strip(), "99.0.0")
        self.assertIn("KAYNAK", self.oku("araclar/denetle.py"))
        self.assertTrue((self.kasa / "docs/yeni.md").exists())
        self.assertIn("güncel", self.kontrol())


if __name__ == "__main__":
    unittest.main()

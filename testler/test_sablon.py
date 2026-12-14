"""Şablonun iç tutarlılık testleri: belgeler, iş akışları ve betikler aynı şeyi söylüyor mu?

    python3 -m unittest discover -s testler

Yalnızca standart kütüphaneyi kullanır; asıl depoya yazmaz. Betiklerin davranış testleri
test_denetim.py, test_guncelleme.py ve test_araclar.py içinde, ortak yardımcılar
yardimci.py içindedir.

Buradaki testler büronun verisine bağlı değildir: müvekkil klasörlerine, takip
tablolarındaki kayıtlara ve ayrı kurulan skill'lere bakmaz. Şablonun kendi deposunda
anlamlı olan bakım testleri (manifest, 50-takip başlık metinleri) yalnızca
SABLON_BAKIM=1 ortam değişkeniyle çalışır; onsuz "atlandı" görünür.
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import unittest
from pathlib import Path

from yardimci import (
    DURUSMA_SUTUNLARI,
    KOK,
    MUVEKKIL,
    MUVEKKIL_SABLON_YOLLARI,
    SURE_SUTUNLARI,
    GeciciKasa,
    bakim_kipi,
    calistir,
    ek_skiller,
    git,
    kopyala,
    modul_yukle,
    ortam,
    tuketici_kopyasi,
)

BUGUN = "2026-02-01"
BAKIM = "şablon bakım testi; SABLON_BAKIM=1 ile çalışır"
# Betiklerin kullanmaması gereken modüller: denetim, özet ve arama ağa çıkmaz, program çalıştırmaz
AG_MODULLERI = {"urllib", "urllib.request", "socket", "http", "requests", "ftplib", "smtplib", "ssl", "asyncio"}
SUREC_MODULLERI = {"subprocess", "multiprocessing", "pty"}


def oku(yol: str) -> str:
    return (KOK / yol).read_text(encoding="utf-8")


def tirnaklilar(metin: str) -> list[str]:
    """Metindeki `ters tırnaklı` sözcükler."""
    return re.findall(r"`([^`\n]+)`", metin)


def parantezsiz(metin: str) -> str:
    return re.sub(r"\([^()]*\)", "", metin)


def takip_basi(ad: str) -> tuple[str, str]:
    """Takip tablosunun açıklamasını ve başlığını kayıtları okumadan alır."""
    aciklama = []
    with (KOK / "50-takip" / ad).open(encoding="utf-8") as f:
        for satir in f:
            if satir.startswith("|"):
                return "".join(aciklama), satir
            aciklama.append(satir)
    return "".join(aciklama), ""


class Statik(unittest.TestCase):
    """Deponun kendi iç tutarlılığı."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.denetle = modul_yukle("denetle")

    def skill_dosyalari(self) -> list[Path]:
        ekler = ek_skiller()
        return [s for s in sorted(KOK.glob(".claude/skills/*/SKILL.md")) if s.parent.name not in ekler]

    def skilller(self) -> dict[str, dict[str, str]]:
        sonuc = {}
        for s in self.skill_dosyalari():
            m = re.match(r"---\n(.*?)\n---\n", s.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(m, f"{s}: ön bilgi yok")
            fm = dict(l.split(":", 1) for l in m.group(1).split("\n") if ":" in l)
            sonuc[s.parent.name] = {k.strip(): v.strip() for k, v in fm.items()}
        return sonuc

    def belgeler(self) -> list[Path]:
        """Kural ve kullanım belgeleri (üçüncü taraf yazım kılavuzu hariç)."""
        kaynaklar = [KOK / ad for ad in ("AGENTS.md", "README.md", "CONTRIBUTING.md")]
        kaynaklar += sorted(KOK.glob("docs/*.md")) + sorted(KOK.glob("60-buro/*.md"))
        kaynaklar += [KOK / "40-sablonlar" / "README.md", *(KOK / b / "README.md" for b in MUVEKKIL)]
        kaynaklar += [s for s in self.skill_dosyalari() if s.parent.name != "yazim-kilavuzu"]
        return [p for p in kaynaklar if p.is_file()]

    # ---------------------------------------------------------- iş akışları

    def test_skill_on_bilgileri(self) -> None:
        for klasor, fm in self.skilller().items():
            self.assertEqual(fm.get("name"), klasor, f"{klasor}: name klasör adıyla aynı olmalı")
            self.assertGreaterEqual(len(fm.get("description", "")), 40, f"{klasor}: açıklama kısa")
            self.assertLessEqual(len(fm.get("description", "")), 1024, f"{klasor}: açıklama uzun")

    def test_skill_adimlari_ardisik(self) -> None:
        """Numaralı adımlar 1'den başlar ve atlamadan gider; her numaralı liste kendi içinde sayılır."""
        for s in self.skill_dosyalari():
            if s.parent.name == "yazim-kilavuzu":
                continue
            beklenen = 1
            for no, satir in enumerate(s.read_text(encoding="utf-8").splitlines(), 1):
                m = re.match(r"(\d+)\. ", satir)
                if m:
                    n = int(m.group(1))
                    if n == 1:
                        beklenen = 1
                    self.assertEqual(n, beklenen, f"{s.parent.name}/SKILL.md satır {no}: adım numarası {beklenen} olmalı")
                    beklenen = n + 1
                elif satir.startswith("#"):
                    beklenen = 1

    def test_agents_tablosu_ve_readme(self) -> None:
        adlar = set(self.skilller())
        self.assertTrue(adlar, "hiç skill bulunamadı")
        agents = oku("AGENTS.md")
        tablo = set(re.findall(r"\| `([a-z-]+)` \|", agents)) - ek_skiller()
        self.assertEqual(tablo, adlar, "AGENTS.md iş akışı tablosu ile skill klasörleri aynı olmalı")
        readme = oku("README.md")
        for ad in sorted(adlar):
            self.assertIn(f"`/{ad}`", readme, f"README komut tablosunda /{ad} yok")
        for ad in set(re.findall(r"^\| `/([a-z-]+)` \|", readme, re.M)) - ek_skiller():
            self.assertIn(ad, adlar, f"README'deki /{ad} komutunun skill klasörü yok")

    def test_skill_atiflari_var(self) -> None:
        """Belgelerde `/ad` biçiminde anılan her iş akışının klasörü vardır."""
        adlar = set(self.skilller()) | ek_skiller()
        for f in self.belgeler():
            for ad in re.findall(r"`/([a-z][a-z-]+)`", f.read_text(encoding="utf-8")):
                self.assertIn(ad, adlar, f"{f.relative_to(KOK)}: /{ad} diye bir iş akışı yok")

    # ------------------------------------------------------- yollar ve komutlar

    def test_anilan_yollar_var(self) -> None:
        desen = re.compile(
            r"`((?:\.claude|\.github|araclar|docs|testler|40-sablonlar|60-buro|50-takip|30-bilgi)/[^`\s<>*\[\]…]+)`"
        )
        uretilen = ("haftalik", "14-dizin.tsv", "settings.local", "/...", "son-oturum.md.yeni")
        for f in self.belgeler():
            for y in desen.findall(f.read_text(encoding="utf-8")):
                y = y.rstrip(".,;:)")
                if any(u in y for u in uretilen) or re.search(r"YYYY|NNN|<|_ornek-|/ornek", y):
                    continue
                self.assertTrue((KOK / y).exists(), f"{f.relative_to(KOK)}: anılan yol yok: {y}")

    def test_anilan_betikler_ve_secenekleri_var(self) -> None:
        """'python3 araclar/x.py --secenek' diye anılan betik vardır ve o seçeneği tanır."""
        sayi = 0
        for f in self.belgeler():
            for betik, kalan in re.findall(r"python3 (araclar/\w+\.py)([^`\n]*)", f.read_text(encoding="utf-8")):
                ad = f.relative_to(KOK)
                self.assertTrue((KOK / betik).is_file(), f"{ad}: anılan betik yok: {betik}")
                kod = oku(betik)
                for secenek in re.findall(r"(?<![\w-])--[a-z][a-z-]+", kalan):
                    self.assertIn(f'"{secenek}"', kod, f"{ad}: {betik} {secenek} seçeneğini tanımıyor")
                    sayi += 1
        self.assertGreater(sayi, 3, "belgelerde seçenekli betik komutu bulunamadı; desen bozulmuş olabilir")

    def test_arama_araci_kurallarda(self) -> None:
        self.assertTrue((KOK / "araclar" / "ara.py").is_file())
        self.assertIn("python3 araclar/ara.py", oku("AGENTS.md"), "AGENTS.md toplu aramada ara.py'yi göstermeli")
        kod = oku("araclar/ara.py")
        for secenek in ("--klasor", "--yalniz-ad"):
            self.assertIn(f'"{secenek}"', kod)
        self.assertNotRegex(kod, r'"--(tam-erisim|hepsi|dislama-yok|zorla)"', "dışlamayı kaldıran seçenek olmamalı")

    def test_betik_listesi_ve_basliklari(self) -> None:
        readme = oku("README.md")
        for p in sorted(KOK.glob("araclar/*.py")):
            self.assertIn(p.name, readme, f"README araç listesinde {p.name} yok")
        for p in sorted(KOK.glob("araclar/*.py")) + sorted(KOK.glob("testler/*.py")):
            kod = p.read_text(encoding="utf-8")
            agac = ast.parse(kod)
            self.assertTrue(ast.get_docstring(agac), f"{p.name}: dosya başında açıklama yok")
            self.assertIn("from __future__ import annotations\n", kod, f"{p.name}: Python 3.9 uyumu için gerekli")

    def test_betikler_aga_cikmaz(self) -> None:
        """Yalnızca guncelle.py program (git) çalıştırır; hiçbir betik ağ modülü içe aktarmaz."""
        for p in sorted(KOK.glob("araclar/*.py")):
            moduller: set[str] = set()
            for d in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(d, ast.Import):
                    moduller |= {a.name for a in d.names}
                elif isinstance(d, ast.ImportFrom) and d.module:
                    moduller.add(d.module)
            # 'urllib.parse' yalnızca adres ayrıştırır; ağa çıkan 'urllib' ve 'urllib.request' yasak
            moduller = {m if m.startswith("urllib") else m.split(".")[0] for m in moduller}
            self.assertFalse(moduller & AG_MODULLERI, f"{p.name}: ağ modülü kullanıyor")
            if p.name != "guncelle.py":
                self.assertFalse(moduller & SUREC_MODULLERI, f"{p.name}: program çalıştırıyor")
                self.assertNotRegex(p.read_text(encoding="utf-8"), r"os\.(system|popen|exec|spawn)", p.name)

    def test_kanca_var_olan_betigi_calistirir(self) -> None:
        ayar = json.loads(oku(".claude/settings.json"))
        komutlar = [
            k["command"] for grup in ayar.get("hooks", {}).values() for g in grup for k in g.get("hooks", [])
        ]
        self.assertTrue(komutlar, "oturum başı kancası tanımlı değil")
        for komut in komutlar:
            for betik in re.findall(r"araclar/\w+\.py", komut):
                self.assertTrue((KOK / betik).is_file(), f"kanca olmayan betiği çağırıyor: {betik}")

    # ------------------------------------------------------------ sürüm, json

    def test_surum_tutarli(self) -> None:
        surum = oku("VERSION").strip()
        self.assertRegex(surum, r"^\d+\.\d+\.\d+$")
        self.assertEqual(re.search(r"^## (\S+)", oku("SURUM-NOTLARI.md"), re.M).group(1), surum)

    def test_json_dosyalari(self) -> None:
        for ad in (".claude/settings.json", ".sablon.json", ".sablon-manifest.json"):
            self.assertIsInstance(json.loads(oku(ad)), dict, ad)

    def test_ci_tanimi(self) -> None:
        ci = oku(".github/workflows/denetim.yml")
        for beklenen in ("araclar/denetle.py", "unittest discover -s testler", "vars.SABLON_BAKIM", '"3.9"', '"3.12"'):
            self.assertIn(beklenen, ci)

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_manifest_guncel(self) -> None:
        """Şablonun kaynak deposunda manifest dosyalarla aynı olmalı (ortak karar 9).

        Eskimiş manifest, şablonu kullananlarda sahte çatışmalara (.yeni dosyaları) yol açar.
        Bu test büro kopyasında çalışmaz: orada dosyaların manifestten farklı olması olağandır
        ve manifesti yeniden üretmek kullanıcı değişikliklerini taban saydırır.
        """
        c = calistir(KOK, "araclar/guncelle.py", "manifest", "--kontrol")
        self.assertEqual(
            c.returncode, 0,
            "Manifest eskimiş. Şablonun bakımcısıysanız: python3 araclar/guncelle.py manifest --bakimci "
            "(büro kopyasında bu komutu çalıştırmayın; SABLON_BAKIM değişkenini kaldırın).",
        )
        m = json.loads(oku(".sablon-manifest.json"))
        self.assertEqual(m["surum"], oku("VERSION").strip(), "manifestteki sürüm VERSION ile aynı olmalı")
        for yol in m["dosyalar"]:
            self.assertTrue((KOK / yol).is_file(), f"manifestte olup diskte olmayan dosya: {yol}")
        for betik in KOK.glob("araclar/*.py"):
            self.assertIn(f"araclar/{betik.name}", m["dosyalar"])
        for test in KOK.glob("testler/*.py"):
            self.assertIn(f"testler/{test.name}", m["dosyalar"])

    # ------------------------------------------------------ şablonlar ve notlar

    def test_sablonlarda_tur_alani(self) -> None:
        sablonlar = [p for p in KOK.glob("40-sablonlar/**/*.md") if p.name != "README.md"]
        self.assertGreater(len(sablonlar), 5)
        for p in sablonlar:
            self.assertTrue(p.read_text(encoding="utf-8").startswith("---\ntur:"), str(p.relative_to(KOK)))

    def test_ceza_dosyasi_ve_sablon_secimi(self) -> None:
        dosya = self.denetle.onbilgi_oku(oku("40-sablonlar/notlar/dosya.md"))
        self.assertIn("ceza", re.findall(r"[a-z]+", dosya["is_turu"]))
        self.assertIn("is_turu: ceza", oku(".claude/skills/yeni-dosya/SKILL.md"))
        self.assertIn("40-sablonlar/README.md", oku(".claude/skills/dilekce-taslak/SKILL.md"))

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_ceza_dilekceleri_dagitimda(self) -> None:
        """Seçim tablosu her başvuruyu ayrı ve güncellemeyle gelen bir iskelete bağlar."""
        tablo = oku("40-sablonlar/README.md").split("## Ceza dilekçeleri\n", 1)[1]
        yollar = re.findall(r"\]\((dilekceler/[a-z-]+\.md)\)", tablo)
        self.assertEqual(len(yollar), len(set(yollar)))
        manifest = json.loads(oku(".sablon-manifest.json"))["dosyalar"]
        for ad in ("sikayet-dilekcesi", "kyok-itiraz", "kdae-itiraz",
                   "ceza-savunma-dilekcesi", "tutuklamaya-itiraz",
                   "tahliye-talebi", "adli-kontrole-itiraz", "adli-kontrol-degisiklik-talebi",
                   "ceza-itiraz-dilekcesi", "ceza-istinaf-dilekcesi", "ceza-temyiz-dilekcesi"):
            self.assertIn(f"dilekceler/{ad}.md", yollar)
        for yol in yollar:
            with self.subTest(yol=yol):
                self.assertIn("40-sablonlar/" + yol, manifest)
                metin = oku("40-sablonlar/" + yol)
                bilgi = self.denetle.onbilgi_oku(metin)
                self.assertEqual(bilgi["tur"], "sablon")
                self.assertEqual(bilgi["belge"], Path(yol).stem)
                self.assertIn("doğrula", bilgi["not"])
                self.assertIn("## SONUÇ VE İSTEM", metin)
                self.assertNotIn("[Ad Soyad", metin)
                self.assertNotIn("**DOSYA NO:**", metin)
                self.assertNotRegex(metin, r"\b(?:\d+|bir|iki|yedi|on)\s+(?:gün|hafta|ay)\b")

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_savcilik_itirazi_genel_itirazdan_ayri(self) -> None:
        for ad in ("kyok-itiraz", "kdae-itiraz"):
            metin = oku(f"40-sablonlar/dilekceler/{ad}.md")
            self.assertIn("SULH CEZA HÂKİMLİĞİ", metin)
            self.assertIn("**TEBLİĞ:**", metin)
            self.assertNotIn("KARARI VEREN HÂKİMLİĞİN", metin)
        erteleme = oku("40-sablonlar/dilekceler/kdae-itiraz.md")
        self.assertIn("Şüpheli adına", erteleme)
        self.assertIn("Suçtan zarar gören adına", erteleme)

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_sikayet_ve_savunma_ayri_kayitlar(self) -> None:
        sikayet = oku("40-sablonlar/dilekceler/sikayet-dilekcesi.md")
        for alan in ("SUÇ TARİHİ VE YERİ", "FİİLİN ÖĞRENİLDİĞİ TARİH",
                     "FAİLİN KİMLİĞİNİN ÖĞRENİLDİĞİ TARİH"):
            self.assertIn(f"**{alan}:**", sikayet)
        self.assertNotIn("**ÖĞRENME TARİHİ:**", sikayet)
        self.assertIn("dava zaman aşımını", sikayet)
        self.assertIn("dava zaman aşımını", oku("40-sablonlar/README.md"))
        savunma = oku("40-sablonlar/dilekceler/ceza-savunma-dilekcesi.md")
        inceleme, istem = savunma.split("## SONUÇ VE İSTEM")
        self.assertIn("EK SAVUNMA", inceleme)
        self.assertIn("ara kararı", inceleme)
        self.assertIn("226/3", istem)
        self.assertIn("süre", istem)

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_savcilik_kararlarinda_dayanaga_gore_secim(self) -> None:
        kyok = oku("40-sablonlar/dilekceler/kyok-itiraz.md")
        kdae = oku("40-sablonlar/dilekceler/kdae-itiraz.md")
        for metin in (kyok, kdae):
            self.assertIn("AĞIR CEZA MAHKEMESİNİN BULUNDUĞU YER", metin)
            self.assertIn("gider riski", metin)
        self.assertIn("173/5", kyok)
        self.assertIn("SYOK", kyok)
        self.assertIn("TCK m. 191/2", kdae)
        self.assertIn("**ERTELEMENİN DAYANAĞI:**", kdae)
        self.assertIn("uzlaştırma", kdae)
        self.assertIn("ön ödeme", kdae)

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_hagb_karar_turu_ve_gecis_kontrolu(self) -> None:
        rehber = oku("40-sablonlar/README.md")
        tablo = rehber.split("### HAGB\n", 1)[1].split("\n### ", 1)[0]
        self.assertIn("01.06.2024 öncesi", tablo)
        self.assertIn("272/3", tablo)
        self.assertIn("231/11", tablo)
        for yol in ("itiraz", "istinaf"):
            metin = oku(f"40-sablonlar/dilekceler/ceza-{yol}-dilekcesi.md")
            self.assertIn("İlk HAGB kararının tarihi", metin)
            self.assertIn("geçici m. 6/2", metin)

    def test_ceza_kanun_yollari_hukuk_sablonlarindan_ayri(self) -> None:
        for yol in ("istinaf", "temyiz"):
            ceza = oku(f"40-sablonlar/dilekceler/ceza-{yol}-dilekcesi.md")
            hukuk = oku(f"40-sablonlar/dilekceler/{yol}-dilekcesi.md")
            self.assertIn("CEZA DAİRESİNE", ceza)
            self.assertNotIn("HUKUK DAİRESİNE", ceza)
            self.assertIn("HUKUK DAİRESİNE", hukuk)
            self.assertNotIn("CEZA DAİRESİNE", hukuk)

    def test_not_sablonlari_zorunlu_alanlari_tasir(self) -> None:
        """40-sablonlar/notlar şablonundan açılan not, denetimin o tür için istediği alanları taşır."""
        d = self.denetle
        for p in sorted(KOK.glob("40-sablonlar/notlar/*.md")):
            alanlar = d.onbilgi_oku(p.read_text(encoding="utf-8")) or {}
            for alan in d.ZORUNLU.get(alanlar.get("tur", ""), []):
                self.assertIn(alan, alanlar, f"{p.name}: '{alan}' alanı şablonda yok")

    def test_on_bilgi_listesi_denetimle_ayni(self) -> None:
        """AGENTS.md'deki zorunlu alan listesi ile denetle.py ZORUNLU tablosu aynıdır."""
        bolum = re.search(r"^## Ön bilgi.*?(?=^## )", oku("AGENTS.md"), re.S | re.M)
        self.assertIsNotNone(bolum, "AGENTS.md'de 'Ön bilgi' bölümü yok")
        belgede: dict[str, list[str]] = {}
        for satir in re.findall(r"^- (`.*)$", bolum.group(), re.M):
            bas, _, govde = satir.partition(":")
            zorunlu = tirnaklilar(parantezsiz(govde.split(";")[0]))
            for tur in tirnaklilar(parantezsiz(bas)):
                belgede[tur] = zorunlu
        self.assertEqual(belgede, {k: list(v) for k, v in self.denetle.ZORUNLU.items()})
        for alan, degerler in self.denetle.GECERLI.items():
            m = re.search(rf"`{alan}`[^(`\n]*\(([^)]*)\)", oku("AGENTS.md"))
            self.assertIsNotNone(m, f"AGENTS.md '{alan}' alanının değerlerini saymıyor")
            self.assertEqual(set(tirnaklilar(m.group(1))), set(degerler), f"AGENTS.md: {alan} değerleri")

    # ------------------------------------------------------------ takip tabloları

    def test_takip_tablosu_sutunlari(self) -> None:
        """50-takip tablolarının sütun adları betiklerin okuduğu adlarla aynıdır."""
        d = self.denetle
        self.assertLessEqual(set(d.SURE_SUTUNLARI), set(SURE_SUTUNLARI))
        self.assertLessEqual(set(d.DURUSMA_SUTUNLARI), set(DURUSMA_SUTUNLARI))
        kod = oku("araclar/oturum_basi.py") + oku("araclar/denetle.py")
        okunan = set(re.findall(r"""\.get\(\s*["']([A-ZÇĞİÖŞÜ][^"']*)["']""", kod))
        self.assertTrue(okunan, "betiklerin okuduğu sütunlar bulunamadı; desen bozulmuş olabilir")
        self.assertLessEqual(okunan, set(SURE_SUTUNLARI) | set(DURUSMA_SUTUNLARI), "betik tabloda olmayan sütun okuyor")
        for ad, beklenen, zorunlu in (
            ("sureler.md", SURE_SUTUNLARI, d.SURE_SUTUNLARI),
            ("durusmalar.md", DURUSMA_SUTUNLARI, d.DURUSMA_SUTUNLARI),
        ):
            basliklar = d._hucreler(takip_basi(ad)[1])
            self.assertLessEqual(set(zorunlu), set(basliklar), f"50-takip/{ad}: betiklerin beklediği sütun yok")
            if bakim_kipi() or not tuketici_kopyasi():
                self.assertEqual(tuple(basliklar), beklenen, f"50-takip/{ad} başlığı ile testler/yardimci.py aynı olmalı")

    def test_durum_degerleri_kurallarla_ayni(self) -> None:
        """Kurallarda sayılan durum değerleri ile denetle.py'deki kümeler aynıdır."""
        d = self.denetle
        self.assertEqual(set(d.SURE_DURUMLARI), {"acik", "yapildi", "kacti", "dustu"})
        self.assertEqual(set(d.DURUSMA_DURUMLARI), {"planli", "yapildi", "ertelendi", "iptal"})
        for deger in d.SURE_DURUMLARI + d.DURUSMA_DURUMLARI:
            self.assertEqual(d.sade(f" `{deger.upper()}` "), deger, "sadeleştirme durum değerini bozuyor")
        agents = oku("AGENTS.md")
        m = re.search(r"durumunu `acik` dışında[^(\n]*\(([^)]*)\)", agents)
        self.assertIsNotNone(m, "AGENTS.md onay kapısı süre durumlarını saymıyor")
        self.assertEqual({"acik", *tirnaklilar(m.group(1))}, set(d.SURE_DURUMLARI))
        kapat = oku(".claude/skills/dosya-kapat/SKILL.md")
        for deger in tirnaklilar(kapat):
            if deger in ("açık", "yapıldı", "kaçtı", "düştü", "planlı"):
                self.fail(f"dosya-kapat: durum değeri Türkçe harfsiz yazılmalı: {deger}")

    @unittest.skipUnless(bakim_kipi() or not tuketici_kopyasi(), "büro kopyasında 50-takip başlıkları şablonla güncellenmez")
    def test_takip_basliklari_durumlari_sayar(self) -> None:
        d = self.denetle
        for ad, kume in (("sureler.md", d.SURE_DURUMLARI), ("durusmalar.md", d.DURUSMA_DURUMLARI)):
            m = re.search(r"^- \*\*Durum:\*\* ([^.]*)\.", takip_basi(ad)[0], re.M)
            self.assertIsNotNone(m, f"50-takip/{ad}: 'Durum' açıklaması yok")
            self.assertEqual(tuple(tirnaklilar(m.group(1))), tuple(kume), f"50-takip/{ad}: durum değerleri")

    # ------------------------------------------------------------------ git

    def test_gitignore_ozel_veriyi_kapsar(self) -> None:
        kurallar = oku(".gitignore").splitlines()
        for beklenen in (".sablon-yedek/", ".sablon-durum.json", "__pycache__/", ".claude/settings.local.json", "50-takip/haftalik/"):
            self.assertIn(beklenen, kurallar, f".gitignore: {beklenen} yok")

    def test_ozel_veri_izlenmiyor(self) -> None:
        """Müvekkil klasörlerinde git yalnızca README ve örnekleri izlemeli.

        Özel kopyasında dosyalarını da sürümleyen büro .gitignore'daki bölümü siler
        (README > Gizlilik); o kopyada ve kaynak adresi yazılmış büro kopyalarında atlanır.
        """
        if "10-dosyalar/*" not in oku(".gitignore").splitlines():
            self.skipTest("müvekkil klasörleri bu kopyada bilerek sürümleniyor")
        if tuketici_kopyasi() and not bakim_kipi():
            self.skipTest("şablonun büro kopyası")
        try:
            c = subprocess.run(
                ["git", "-C", str(KOK), "ls-files", "-z", *MUVEKKIL],
                capture_output=True, timeout=30, env=ortam(),
            )
        except OSError:
            self.skipTest("git yok")
        if c.returncode != 0:
            self.skipTest("git deposu değil")
        izlenen = {Path(y) for y in c.stdout.decode("utf-8", "replace").split("\0") if y}
        self.assertFalse(izlenen - set(MUVEKKIL_SABLON_YOLLARI), "Şablon dışı müvekkil yolu izleniyor")


class TemizKasa(GeciciKasa):
    """Şablonun kendisi denetimden geçer; örnekler silinince de geçer."""

    def denetle(self):
        return calistir(self.kasa, "araclar/denetle.py", "--bugun", BUGUN)

    def test_kopya_buro_verisi_tasimaz(self) -> None:
        for bolum in MUVEKKIL:
            for p in (self.kasa / bolum).iterdir():
                self.assertTrue(p.name == "README.md" or p.name.startswith("_ornek-"), f"kopyaya taşınmış: {p}")
        for ad in ("sureler.md", "durusmalar.md"):
            self.assertEqual(self.denetle_modulu().tablo_oku(self.kasa / "50-takip" / ad).satirlar, [], ad)
        self.assertFalse((self.kasa / ".git").exists())
        self.assertFalse(list(self.kasa.rglob("__pycache__")))

    def test_gitignore_ornek_istisnasi_ve_yerel_ayarlar(self) -> None:
        git(self.kasa, "init")
        for yol in (
            "10-dosyalar/_ornek-2026-001-kira-tahliye/belgeler/ek.txt",
            "10-dosyalar/_ornek-yeni/dosya.md",
            "20-muvekkiller/_ornek-yeni.md",
            ".env", "araclar/.env.local", ".aws/yerel", ".codex/yerel",
        ):
            self.assertEqual(git(self.kasa, "check-ignore", "--no-index", "--", yol).returncode, 0)
        sonuc = subprocess.run(
            ["git", "-C", str(self.kasa), "check-ignore", "--no-index", "--",
             "10-dosyalar/_ornek-2026-001-kira-tahliye/notlar/2026-01-15-muvekkil-gorusmesi.md"],
            capture_output=True, env=ortam(), timeout=30,
        )
        self.assertEqual(sonuc.returncode, 1, sonuc.stderr)

    def test_kopya_yalniz_sablon_girdilerini_alir(self) -> None:
        temiz_hedef = self.tmp / "kopya"
        for yol in (
            "docs/.env.local",
            "docs/maskeli_anahtar/ornek.txt",
            "10-dosyalar/_ornek-2026-001-kira-tahliye/belgeler/ek.txt",
        ):
            self.yaz(yol, "kurgusal test verisi")
        self.yaz("50-takip/sureler.md", "kurgusal test verisi")
        self.yaz("60-buro/buro-profili.md", "kurgusal test verisi")
        bag = self.kasa / "docs" / "bag.md"
        try:
            bag.symlink_to(self.kasa / "README.md")
        except (NotImplementedError, OSError):
            pass
        kopyala(temiz_hedef, kaynak=self.kasa)
        self.assertFalse((temiz_hedef / "docs/.env.local").exists())
        self.assertFalse((temiz_hedef / "docs/maskeli_anahtar").exists())
        self.assertFalse((temiz_hedef / "docs/bag.md").exists())
        self.assertFalse((temiz_hedef / "10-dosyalar/_ornek-2026-001-kira-tahliye/belgeler/ek.txt").exists())
        for yol in ("50-takip/sureler.md", "60-buro/buro-profili.md"):
            self.assertNotIn("kurgusal test verisi", (temiz_hedef / yol).read_text(encoding="utf-8"))

    def denetle_modulu(self):
        return modul_yukle("denetle", self.kasa)

    def test_temiz_kasa_gecer(self) -> None:
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertIn("Hata yok", c.stdout)
        o = calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", BUGUN)
        self.assertEqual((o.returncode, o.stderr), (0, ""))
        self.assertNotIn("UYARI", o.stdout)

    def test_ornekler_silinmis_kasa_gecer(self) -> None:
        """/kurulum örnekleri kaldırdıktan sonra da denetim ve özet temiz kalır."""
        import shutil

        for p in list(self.kasa.rglob("_ornek-*")):
            if p.is_dir():
                shutil.rmtree(p)
            elif p.exists():
                p.unlink()
        self.yaz("30-bilgi/dizin.md", "# Bilgi dizini\n\n| Not | Tek cümle |\n|---|---|\n| [[kanun-baglantilari]] | - |\n")
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertNotIn("UYARILAR", c.stdout, "örnekler gidince uyarı da kalmamalı")
        self.assertEqual(calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", BUGUN).returncode, 0)

    @unittest.skipUnless(bakim_kipi(), BAKIM)
    def test_sablonun_kendi_takip_dosyalari(self) -> None:
        """Şablonla dağıtılan 50-takip dosyaları (örnek satırlarıyla) hatasızdır ve örnekler sayılmaz."""
        for p in (KOK / "50-takip").glob("*.md"):
            self.yaz(f"50-takip/{p.name}", p.read_text(encoding="utf-8"))
        self.yaz("30-bilgi/dizin.md", oku("30-bilgi/dizin.md"))
        c = self.denetle()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertNotRegex(c.stdout, r"(süre|duruşma): 2026-001")
        o = calistir(self.kasa, "araclar/oturum_basi.py", "--bugun", "2027-01-01").stdout
        self.assertNotIn("GEÇMİŞ", o)
        self.assertNotIn("Doğrulanmamış açık süre", o)


if __name__ == "__main__":
    unittest.main()

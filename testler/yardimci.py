"""Test dosyalarının ortak yardımcıları (test değildir; adı bu yüzden test_ ile başlamaz).

Her test deponun geçici bir kopyasında ("kasa") çalışır. Kopya, deponun o anki verisinden
bağımsız olsun diye şablon hâline indirgenir:

- 00-gelen, 10-dosyalar, 20-muvekkiller: yalnızca README ve _ornek- ile başlayanlar kopyalanır.
- 30-bilgi/emsal, konular, mevzuat: yalnızca README, .gitkeep, _ornek- notları ve betikle
  üretilen veri sayfası kopyalanır; dizin.md kopyadaki notlara göre yeniden yazılır.
- 50-takip: bütün dosyalar aşağıdaki sabit içerikle değiştirilir (tablolar boş başlar);
  haftalik/ kopyalanmaz.
- .gitignore'da "ayrı kurulan eklenti" olarak sayılan skill klasörleri kopyalanmaz.

Böylece testler büronun gerçek süre, duruşma, not ve müvekkil kayıtlarını görmez; örnek
dosyaları silinmiş (kurulumu yapılmış) bir kasada da aynı sonucu verir. Alt süreçler
kullanıcının git ayarlarından (imzalama, kancalar, adres yeniden yazımı) etkilenmez.

Yalnızca standart kütüphaneyi kullanır; asıl depoya yazmaz.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
YOKSAY = shutil.ignore_patterns(
    ".git", "__pycache__", "*.py[cod]", ".sablon-yedek", ".sablon-durum.json", "*.yeni", "*.tmp",
    ".obsidian", ".DS_Store",
)
# Müvekkil verisi taşıyan bölümler: kopyaya yalnızca README ve örnekler girer
MUVEKKIL = ("00-gelen", "10-dosyalar", "20-muvekkiller")
BILGI_ALT = ("emsal", "konular", "mevzuat")
BILGI_KALAN = ("README.md", ".gitkeep", "kanun-baglantilari.md")

# Takip tablolarının başlıkları; 50-takip altındaki gerçek başlıklarla aynı olduğunu
# test_sablon.Statik.test_takip_tablosu_sutunlari ölçer.
SURE_SUTUNLARI = ("Dosya", "İşlem", "Başlangıç", "Süre", "Son gün", "Dayanak", "Doğrulama", "Durum")
DURUSMA_SUTUNLARI = ("Tarih", "Saat", "Dosya", "Mahkeme", "İşlem", "Hazırlık notu", "Durum")


def _baslik(ad: str, sutunlar: tuple[str, ...]) -> str:
    return f"# {ad}\n\n| " + " | ".join(sutunlar) + " |\n|" + "---|" * len(sutunlar) + "\n"


SURE_BASLIK = _baslik("Süreler", SURE_SUTUNLARI)
DURUSMA_BASLIK = _baslik("Duruşmalar", DURUSMA_SUTUNLARI)
TAKIP = {
    "sureler.md": SURE_BASLIK,
    "durusmalar.md": DURUSMA_BASLIK,
    "gunluk.md": "# Günlük\n\n| Tarih | İşlem | Ayrıntı |\n|---|---|---|\n",
    "son-oturum.md": "# Son oturum\n",
    "acik-konular.md": "# Açık konular\n\n## Açık\n\n## Kapananlar\n",
}


def ek_skiller() -> set[str]:
    """.gitignore'da sayılan, şablonun parçası olmayan (ayrı kurulan) skill klasörleri."""
    try:
        metin = (KOK / ".gitignore").read_text(encoding="utf-8")
    except OSError:
        return set()
    return set(re.findall(r"^\.claude/skills/([^/\s*]+)/?$", metin, re.M))


def tuketici_kopyasi() -> bool:
    """.sablon.json içinde kaynak adresi yazılıysa bu depo şablonu kullanan bir büro kopyasıdır."""
    try:
        return bool(json.loads((KOK / ".sablon.json").read_text(encoding="utf-8")).get("kaynak"))
    except (OSError, ValueError, AttributeError):
        return False


def bakim_kipi() -> bool:
    """Şablonun bakımcısı testleri SABLON_BAKIM=1 ile çalıştırır (manifest gibi bakım testleri)."""
    return os.environ.get("SABLON_BAKIM", "").strip() not in ("", "0")


def kopyala(hedef: Path) -> Path:
    """Deponun şablon hâline indirgenmiş kopyasını 'hedef' klasörüne yazar."""
    ekler = ek_skiller()

    def yoksay(klasor: str, adlar: list[str]) -> set[str]:
        k = Path(klasor)
        atla = set(YOKSAY(klasor, adlar))
        try:
            parcalar = k.resolve().relative_to(KOK).parts
        except ValueError:
            return atla
        if len(parcalar) == 1 and parcalar[0] in MUVEKKIL:
            atla |= {a for a in adlar if a != "README.md" and not a.startswith("_ornek-")}
        elif len(parcalar) == 2 and parcalar[0] == "30-bilgi" and parcalar[1] in BILGI_ALT:
            atla |= {a for a in adlar if a not in BILGI_KALAN and not a.startswith("_ornek-")}
        elif parcalar == ("50-takip",):
            atla |= {a for a in adlar if a not in TAKIP}
        elif parcalar == (".claude", "skills"):
            atla |= ekler & set(adlar)
        elif parcalar[-2:] == ("yazim-kilavuzu", "references"):
            atla |= {a for a in adlar if re.match(r"\d\d-|ek-kisaltmalar|KURULUM|ek-2023", a)}
        return atla

    shutil.copytree(KOK, hedef, ignore=yoksay)
    takip = hedef / "50-takip"
    takip.mkdir(exist_ok=True)
    for ad, metin in TAKIP.items():
        (takip / ad).write_text(metin, encoding="utf-8")
    bilgi = hedef / "30-bilgi"
    notlar = sorted(
        p.stem for alt in BILGI_ALT if (bilgi / alt).is_dir() for p in (bilgi / alt).glob("*.md") if p.name != "README.md"
    )
    bilgi.mkdir(exist_ok=True)
    (bilgi / "dizin.md").write_text(
        "# Bilgi dizini\n\n| Not | Tek cümle |\n|---|---|\n" + "".join(f"| [[{n}]] | - |\n" for n in notlar),
        encoding="utf-8",
    )
    return hedef


def ortam(**ek: str) -> dict[str, str]:
    """Alt süreç ortamı: .pyc yazılmaz, kullanıcının git ayarları okunmaz."""
    o = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    o.pop("SABLON_BAKIM", None)  # betiklerin davranışı testi kimin çalıştırdığına bağlı olmamalı
    o.update(ek)
    return o


def calistir(kok: Path, *arg: str, **ek_ortam: str) -> subprocess.CompletedProcess:
    """Bir betiği 'kok' klasöründe, testi çalıştıran Python ile çalıştırır."""
    return subprocess.run(
        [sys.executable, *arg], cwd=kok, capture_output=True, text=True, encoding="utf-8",
        env=ortam(PYTHONIOENCODING="utf-8", **ek_ortam), timeout=120,
    )


def git(kok: Path, *arg: str) -> subprocess.CompletedProcess:
    """Testin kendi kurduğu depoda git çalıştırır; imzalama ve kancalar kapalıdır."""
    sabit = [
        "git", "-C", str(kok), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
        "-c", "core.autocrlf=false", "-c", "core.hooksPath=" + os.devnull,
    ]
    return subprocess.run([*sabit, *arg], check=True, capture_output=True, env=ortam(), timeout=120)


def modul_yukle(ad: str, kok: Path = KOK):
    """araclar/<ad>.py dosyasını .pyc yazmadan modül olarak yükler (sabitlerini okumak için)."""
    yol = kok / "araclar" / f"{ad}.py"
    spec = importlib.util.spec_from_file_location(f"_test_{ad}_{abs(hash(str(yol)))}", yol)
    modul = importlib.util.module_from_spec(spec)
    eski, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    sys.modules[spec.name] = modul  # dataclass ve NamedTuple tanımları modülünü arar
    try:
        spec.loader.exec_module(modul)
    finally:
        sys.dont_write_bytecode = eski
        sys.modules.pop(spec.name, None)
    return modul


class GeciciKasa(unittest.TestCase):
    """Her test için deponun şablon hâline indirgenmiş geçici kopyası: self.kasa."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="sablon-test-")
        self.tmp = Path(self._tmp.name).resolve()
        self.kasa = kopyala(self.tmp / "kasa")

    def tearDown(self) -> None:
        # salt okunur bırakılmış klasör temizliği engellemesin
        for p in self.tmp.rglob("*"):
            if p.is_dir() and not p.is_symlink():
                try:
                    os.chmod(p, 0o755)
                except OSError:
                    pass
        self._tmp.cleanup()

    def yaz(self, yol: str, metin: str) -> Path:
        p = self.kasa / yol
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(metin, encoding="utf-8")
        return p

    def ekle(self, yol: str, metin: str) -> None:
        p = self.kasa / yol
        p.write_text(p.read_text(encoding="utf-8") + metin, encoding="utf-8")

    def oku(self, yol: str) -> str:
        return (self.kasa / yol).read_text(encoding="utf-8")

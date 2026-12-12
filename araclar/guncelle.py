#!/usr/bin/env python3
"""Şablon güncelleme aracı.

    python3 araclar/guncelle.py kontrol              # yeni sürüm var mı, ne değişecek
    python3 araclar/guncelle.py uygula --onay        # son kontrolde gösterileni uygula
    python3 araclar/guncelle.py manifest --bakimci   # (şablon bakımcıları) manifesti yeniden üret
    python3 araclar/guncelle.py manifest --kontrol   # manifest güncel mi (dosya yazmaz)

Çıkış kodları: 0 = tamam, 1 = hata veya uygulanmadı, 2 = kaynak adresi tanımlı değil
(hata değildir; güncelleme denetlenmemiştir).

Güvenlik ilkeleri:
- Yalnızca aşağıdaki YÖNETİLEN yollar güncellenir. Dosyalar, müvekkiller, bilgi
  notları, takip tabloları, büro profili ve tercihlere asla dokunulmaz.
- Kaynaktan gelen hiçbir kod bu betik tarafından çalıştırılmaz; yalnızca kopyalanır.
- "kontrol", indirdiği kaynağın commit kimliğini ve planın özetini .sablon-durum.json
  dosyasına yazar. "uygula" yalnızca --onay ile ve yalnızca son kontrolle aynı commit
  ve aynı plan için çalışır; kaynak ya da yerel dosyalar arada değiştiyse durur.
- Sizin değiştirdiğiniz bir dosyanın üzerine yazılmaz; yeni hâli yanına
  "<dosya>.yeni" olarak konur.
- Üzerine yazılan her dosyanın eski hâli .sablon-yedek/ altına kopyalanır.
- Simgesel bağların üzerinden ve yalnızca büyük/küçük harfle ayrışan yollara yazılmaz;
  bunlar listede ayrıca bildirilir.
- Dosyalar önce geçici bir klasörde hazırlanır, sonra yerine taşınır; VERSION ve
  manifest en son yazılır. Yarıda kalırsa neyin yazıldığı ve yedeğin yeri bildirilir.
- Özetler metin dosyalarında satır sonu farkını (CRLF/LF) yok sayar.
- "manifest", kaynak adresi yazılmış bir kopyada (şablonu kullanan büro) --bakimci
  olmadan çalışmaz; aksi hâlde sizin değişiklikleriniz taban sayılır ve sonraki
  güncellemede ezilir.

Harici bağımlılığı yoktur; yalnızca git gerekir.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlsplit

KOK = Path(__file__).resolve().parent.parent
AYAR = ".sablon.json"
MANIFEST = ".sablon-manifest.json"
DURUM = ".sablon-durum.json"
YEDEK = ".sablon-yedek"
KAYNAK_YOK = 2  # çıkış kodu: kaynak adresi tanımlı değil

# Şablonun sahibi olduğu yollar. Bunların dışındaki hiçbir şeye dokunulmaz.
YONETILEN_ONEKLER = (".claude/skills/", "araclar/", "testler/", "docs/", ".github/", "40-sablonlar/")
YONETILEN_DOSYALAR = (
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.md",
    "SURUM-NOTLARI.md",
    "VERSION",
    "ana-sayfa.md",
    ".gitignore",
    ".gitattributes",
    ".claude/settings.json",
    "00-gelen/README.md",
    "10-dosyalar/README.md",
    "20-muvekkiller/README.md",
    "30-bilgi/README.md",
    "60-buro/README.md",
    "60-buro/is-alma-kontrol-listesi.md",
    "60-buro/dosya-kapanis-kontrol-listesi.md",
    # Şablonla gelen başvuru verisi (sizin notunuz değildir)
    "30-bilgi/mevzuat/kanun-baglantilari.md",
)
# İkinci emniyet: bu klasörlerde README ve yukarıda adıyla sayılan dosyalar dışında
# hiçbir şeye yazılmaz. Karşılaştırma büyük/küçük harfe duyarsızdır.
KORUNAN = ("00-gelen/", "10-dosyalar/", "20-muvekkiller/", "30-bilgi/", "50-takip/")
# Kurulumla kullanıcının bilgisayarına inen üçüncü taraf içerik (TDK metinleri vb.) şablonun
# malı değildir: bu klasörde yalnızca aşağıdaki dosyalar yönetilir, gerisine dokunulmaz.
UCUNCU_TARAF = ".claude/skills/yazim-kilavuzu/references/"
UCUNCU_TARAF_IZINLI = (
    "ek-sik-yapilan-hatalar-vikipedi.md",
    "resmi-yazisma/ozet.md",
    "resmi-yazisma/yonetmelik-2646.md",
    "tez/marmara-ebe.md",
    "tez/marmara-sbe.md",
)
# Bilgisayarınızda çalışan, çalışmayı tetikleyen ya da git'in neyi izleyeceğini
# belirleyen dosyalar; listede [ÇALIŞIR] olarak işaretlenir.
CALISIR_ONEKLER = ("araclar/", "testler/", ".github/")
CALISIR_DOSYALAR = (".claude/settings.json", ".gitignore", ".gitattributes")
CALISIR_UZANTILAR = (
    ".py", ".sh", ".bash", ".zsh", ".command", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl",
    ".php", ".lua", ".ps1", ".bat", ".cmd", ".applescript", ".scpt",
)
# Ajanın davranışını belirleyen talimat dosyaları; listede [KURAL] olarak işaretlenir.
KURAL_DOSYALAR = ("AGENTS.md", "CLAUDE.md")
KURAL_ONEKLER = (".claude/",)

DAL_DESENI = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,99}")
SURUM_DESENI = re.compile(r"[0-9]{1,9}(?:\.[0-9]{1,9}){0,4}")
ANAHTAR_DOSYA = re.compile(r"(?:.*[_\-. ])?anahtar(?:[_\-. (].*)?\.json(?:\..*)?")
ANAHTAR_KLASOR = re.compile(r"maskeli[_\-. ]?anahtar.*")


class Kalem(NamedTuple):
    durum: str
    yol: str
    ozet: str  # kaynaktaki dosyanın özeti (kaynakta yoksa boş)
    calisir: bool
    yerel_ozet: str | None = None


def sha(p: Path) -> str:
    """Dosya özeti. Metin dosyalarında CRLF, LF sayılır; ikili dosyalara dokunulmaz."""
    veri = p.read_bytes()
    if b"\0" not in veri:
        veri = veri.replace(b"\r\n", b"\n")
    return hashlib.sha256(veri).hexdigest()


def katla(yol: str) -> str:
    """Büyük/küçük harfe ve Unicode yazım biçimine duyarsız karşılaştırma anahtarı."""
    return unicodedata.normalize("NFC", yol).casefold()


def yonetilen_mi(yol: str) -> bool:
    if yol in YONETILEN_DOSYALAR:
        return True
    if not yol.startswith(YONETILEN_ONEKLER):
        return False
    return "__pycache__" not in yol and not yol.endswith((".pyc", ".yeni", ".DS_Store"))


def ozel_ad_mi(ad: str, klasor: bool) -> bool:
    k = katla(ad)
    anahtar = ANAHTAR_KLASOR if klasor else ANAHTAR_DOSYA
    return (k in (".git", ".env", "settings.local.json") or k.startswith(".env.")
            or anahtar.fullmatch(k) is not None)


def guvenli_mi(yol: str) -> bool:
    if yol.startswith("/") or "\\" in yol or gorunur_metin(yol) != yol:
        return False
    parcalar = Path(yol).parts
    if any(p == ".." or ozel_ad_mi(p, i < len(parcalar) - 1) for i, p in enumerate(parcalar)):
        return False
    if yol in YONETILEN_DOSYALAR:
        return True
    k = katla(yol)
    # Korunan yollar harf farkıyla da korunur ("References/", "10-Dosyalar/" vb.)
    if k.startswith(UCUNCU_TARAF) and yol[len(UCUNCU_TARAF):] not in UCUNCU_TARAF_IZINLI:
        return False
    if k.startswith(KORUNAN) and Path(yol).name != "README.md":
        return False
    if k.startswith("60-buro/"):
        return False
    return yonetilen_mi(yol)


def calisir_mi(yol: str, dosya: Path | None = None) -> bool:
    """Yol (ve verilmişse dosyanın kendisi) çalışan ya da çalışmayı tetikleyen türden mi."""
    k = katla(yol)
    if k.startswith(CALISIR_ONEKLER) or k in CALISIR_DOSYALAR or k.endswith(CALISIR_UZANTILAR):
        return True
    if k.startswith(".claude/skills/") and "/scripts/" in k:
        return True
    if dosya is not None:
        try:
            if os.access(dosya, os.X_OK):
                return True
            with dosya.open("rb") as f:
                return f.read(2) == b"#!"
        except OSError:
            return True  # okunamayanı işaretlemek daha güvenli
    return False


def kural_mi(yol: str) -> bool:
    return yol in KURAL_DOSYALAR or yol.startswith(KURAL_ONEKLER)


def gorunur_metin(metin: str, cok_satir: bool = False) -> str:
    """Kaynak metni önizlemenin satırlarını veya terminal çıktısını gizleyemesin."""
    return "".join(
        c if (c == "\n" and cok_satir) or unicodedata.category(c) not in {"Cc", "Cf", "Cs", "Zl", "Zp"}
        else ascii(c)[1:-1]
        for c in metin
    )


def bag_istatisigi_mi(bilgi: os.stat_result) -> bool:
    return stat.S_ISLNK(bilgi.st_mode) or bool(
        getattr(bilgi, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def bag_mi(yol: Path) -> bool:
    try:
        return bag_istatisigi_mi(yol.lstat())
    except (FileNotFoundError, NotADirectoryError):
        return False


def normal_dosya_mi(yol: Path) -> bool:
    try:
        bilgi = yol.lstat()
        return stat.S_ISREG(bilgi.st_mode) and not bag_istatisigi_mi(bilgi)
    except OSError:
        return False


def bag_var(kok: Path, yol: str) -> bool:
    """Yolun kendisi ya da üst klasörlerinden biri simgesel bağ mı."""
    p = kok
    for parca in Path(yol).parts:
        p = p / parca
        if bag_mi(p):
            return True
    return False


def diskteki_adi(kok: Path, yol: str, onbellek: dict[str, list[str]]) -> str | None:
    """Yolun veya üst klasörünün diskteki farklı harf yazımını bulur."""
    klasor = kok
    for parca in Path(yol).parts:
        anahtar = str(klasor)
        if anahtar not in onbellek:
            try:
                onbellek[anahtar] = os.listdir(klasor)
            except OSError:
                onbellek[anahtar] = []
        adlar = onbellek[anahtar]
        if parca not in adlar:
            ad = next((a for a in adlar if katla(a) == katla(parca)), None)
            return (klasor / ad).relative_to(kok).as_posix() if ad is not None else None
        klasor = klasor / parca
    return None


def yonetilenler(kok: Path) -> dict[str, str]:
    """Kökteki yönetilen dosyaların yol -> özet sözlüğü.

    Simgesel bağlar, simgesel bağ olan klasörlerin içindekiler ve diskteki adı yalnızca
    büyük/küçük harfle ayrışan dosyalar ("10-Dosyalar/README.md") atlanır.
    """
    sonuc: dict[str, str] = {}
    onbellek: dict[str, list[str]] = {}
    adaylar = [kok / d for d in YONETILEN_DOSYALAR]
    for onek in YONETILEN_ONEKLER:
        klasor = kok / onek
        if not bag_var(kok, onek.rstrip("/")) and klasor.is_dir():
            for ust, dizinler, adlar in os.walk(klasor):
                ust_yol = Path(ust)
                dizinler[:] = [ad for ad in dizinler if not ozel_ad_mi(ad, True) and not bag_mi(ust_yol / ad)]
                adaylar.extend(ust_yol / ad for ad in adlar)
    for p in adaylar:
        yol = p.relative_to(kok).as_posix()
        if (guvenli_mi(yol) and not bag_var(kok, yol) and normal_dosya_mi(p)
                and diskteki_adi(kok, yol, onbellek) is None):
            sonuc[yol] = sha(p)
    return sonuc


def json_oku(p: Path) -> dict:
    if not normal_dosya_mi(p):
        return {}
    try:
        veri = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return veri if isinstance(veri, dict) else {}


def json_yaz(p: Path, veri: dict, girinti: int = 2) -> None:
    """Yalnızca bu işleme ait bir dosyaya yazar, sonra yerine taşır."""
    metin = json.dumps(veri, ensure_ascii=False, indent=girinti, sort_keys=True) + "\n"
    gecici = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", prefix=p.name + ".", suffix=".tmp", dir=p.parent, delete=False,
        ) as dosya:
            gecici = Path(dosya.name)
            dosya.write(metin)
        os.replace(gecici, p)
    finally:
        if gecici is not None:
            gecici.unlink(missing_ok=True)


def surum_oku(kok: Path) -> str:
    dosya = kok / "VERSION"
    if not normal_dosya_mi(dosya):
        return "0"
    try:
        with dosya.open(encoding="utf-8") as f:
            surum = f.read(100).strip()
    except (OSError, UnicodeError):
        surum = ""
    if not SURUM_DESENI.fullmatch(surum):
        sys.exit("VERSION dosyasında geçerli bir sürüm numarası yok.")
    return surum


def surum_sayi(s: str) -> tuple[int, ...]:
    if not SURUM_DESENI.fullmatch(s):
        return (0,)
    return tuple(int(parca) for parca in s.split("."))


def ayar_oku() -> tuple[str, str]:
    """(.sablon.json içindeki kaynak, dal). Kaynak boşsa KAYNAK_YOK koduyla çıkar."""
    ayar = json_oku(KOK / AYAR)
    kaynak, dal = ayar.get("kaynak") or "", ayar.get("dal") or "main"
    if not isinstance(kaynak, str) or not isinstance(dal, str):
        sys.exit(f"{AYAR}: \"kaynak\" ve \"dal\" metin olmalı.")
    kaynak, dal = kaynak.strip(), dal.strip()
    if not kaynak:
        print(
            f"Kaynak adresi tanımlı değil; güncelleme denetlenmedi. {AYAR} dosyasındaki "
            "\"kaynak\" alanına şablon deposunun https adresini yazın (docs/guncelleme.md)."
        )
        sys.exit(KAYNAK_YOK)
    if not DAL_DESENI.fullmatch(dal) or ".." in dal or dal.endswith(("/", ".", ".lock")):
        sys.exit(
            f"{AYAR}: \"dal\" değeri geçersiz. Dal adı harf veya rakamla başlamalı; yalnızca harf, "
            "rakam, nokta, alt çizgi, tire ve eğik çizgi içerebilir."
        )
    return kaynak, dal


def kaynak_coz(kaynak: str) -> str:
    """Kaynağı doğrular ve git'e verilecek biçimini döndürür."""
    ret = "Kaynak yalnızca https:// adresi veya var olan bir yerel klasör olabilir."
    if gorunur_metin(kaynak) != kaynak:
        sys.exit(ret + " Adreste denetim karakteri var.")
    if kaynak.startswith("https://"):
        try:
            u = urlsplit(kaynak)
            u.port  # geçersiz kapı numarasında ValueError verir
        except ValueError:
            sys.exit(ret + " Adres çözümlenemedi.")
        if not u.hostname or " " in kaynak or "\\" in kaynak or "?" in kaynak or "#" in kaynak:
            sys.exit(ret + " Adres 'https://sunucu/yol' biçiminde olmalı; boşluk, '?' ve '#' içeremez.")
        if u.username is not None or u.password is not None:
            sys.exit(ret + " Adrese kullanıcı adı, parola veya erişim anahtarı yazmayın.")
        return kaynak
    yerel = Path(kaynak).expanduser()
    if yerel.is_absolute() and yerel.is_dir():
        return str(yerel)  # '~' açılmış hâli: git '~' işaretini kendisi açmaz
    sys.exit(ret)


def git(*arg: str, kok: Path, protokol: str = "", sure: int = 120) -> str:
    # İndirmede kullanıcının ulaşım ayarları geçerli. Checkout yerel filtreleri kullanmaz.
    korunan = {"GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM", "GIT_SSL_CAINFO"}
    ortam = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k in korunan}
    ortam.update(GIT_ALLOW_PROTOCOL=protokol, GIT_TERMINAL_PROMPT="0", GIT_CEILING_DIRECTORIES=str(kok.parent))
    if not protokol:
        ortam.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ATTR_NOSYSTEM="1")
    komut = ["git", "-c", f"core.hooksPath={os.devnull}", *arg]
    c = subprocess.run(komut, cwd=kok, check=True, env=ortam, capture_output=True, text=True, timeout=sure)
    return c.stdout.strip()


def kaynagi_indir(hedef: Path) -> tuple[Path, str, str, str]:
    """Kaynağı hedefe indirir: (kaynak kökü, kaynak adresi, dal, commit kimliği)."""
    kaynak, dal = ayar_oku()
    adres = kaynak_coz(kaynak)
    protokol = "https" if adres.startswith("https://") else "file"
    try:
        git(
            "clone", "--quiet", "--no-checkout", "--no-local", "--template=", "--depth", "1",
            "--branch", dal, "--", adres, str(hedef), kok=hedef.parent, protokol=protokol,
        )
        git("checkout", "--quiet", "--detach", "HEAD", kok=hedef)
        commit = git("rev-parse", "--verify", "HEAD", kok=hedef, sure=30)
    except FileNotFoundError:
        sys.exit("git bulunamadı.")
    except subprocess.TimeoutExpired:
        sys.exit("Kaynak 120 saniyede indirilemedi.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"Kaynak indirilemedi: {gorunur_metin((e.stderr or '').strip(), cok_satir=True)}")
    return hedef, kaynak, dal, commit


YAZILAN = ("yeni", "guncellenecek", "catisma")


def plan_cikar(kaynak_kok: Path) -> tuple[list[Kalem], dict[str, str]]:
    """Plan kalemleri ve uygulama sonrası yazılacak manifest."""
    yukari = yonetilenler(kaynak_kok)
    yerel = yonetilenler(KOK)
    taban = json_oku(KOK / MANIFEST).get("dosyalar", {})
    if not isinstance(taban, dict):
        taban = {}
    plan: list[Kalem] = []
    yeni_manifest: dict[str, str] = {}
    onbellek: dict[str, list[str]] = {}

    # Kaynağın kendi içinde yalnızca harfle ayrışan yollar
    sayim: dict[str, int] = {}
    for yol in yukari:
        sayim[katla(yol)] = sayim.get(katla(yol), 0) + 1

    for yol, up in sorted(yukari.items()):
        loc = yerel.get(yol)
        base = taban.get(yol)
        yeni_manifest[yol] = up
        if up == loc or up == base:
            # aynı, ya da kaynak son eşitlemeden beri değişmedi (sizin değişikliğiniz korunur)
            if up != loc and base is not None:
                yeni_manifest[yol] = base
            continue
        if loc is None:
            durum = "yeni" if base is None else "yerelde-silinmis"
        elif loc == base:
            durum = "guncellenecek"
        else:
            durum = "catisma"
        if durum in YAZILAN or durum == "yerelde-silinmis":
            engel = None
            hedef = yol + ".yeni" if durum == "catisma" else yol
            if bag_var(KOK, yol) or bag_mi(KOK / (yol + ".yeni")):
                engel = "simgesel-bag"
            elif sayim[katla(yol)] > 1 or diskteki_adi(KOK, hedef, onbellek) is not None:
                engel = "harf-farki"
            if engel:
                # yazılmadı: taban eski hâlinde kalır, sonraki kontrolde yeniden bildirilir
                durum = engel
                if base is None:
                    del yeni_manifest[yol]
                else:
                    yeni_manifest[yol] = base
        plan.append(Kalem(durum, yol, up, calisir_mi(yol, kaynak_kok / yol), loc))
    for yol in sorted(set(taban) - set(yukari)):
        if yol in yerel:
            plan.append(Kalem("kaynakta-silinmis", yol, "", calisir_mi(yol), yerel[yol]))
    return plan, yeni_manifest


def plan_ozeti(plan: list[Kalem]) -> str:
    metin = json.dumps(sorted(plan, key=lambda k: (k.yol, k.durum)), ensure_ascii=False)
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()


ACIKLAMA = {
    "yeni": "Yeni dosya eklenecek",
    "guncellenecek": "Güncellenecek",
    "catisma": "Siz değiştirmişsiniz: dokunulmayacak, yeni hâli .yeni olarak konacak",
    "yerelde-silinmis": "Siz silmişsiniz: geri eklenmeyecek",
    "kaynakta-silinmis": "Kaynakta kaldırılmış: silinmeyecek, siz karar verin",
    "harf-farki": "Adı yalnızca büyük/küçük harfle ayrışıyor: dokunulmayacak, siz karar verin",
    "simgesel-bag": "Yerelde simgesel bağ var: dokunulmayacak, siz karar verin",
}
SONUC = {
    "yeni": "Eklendi",
    "guncellenecek": "Güncellendi (eski hâli yedekte)",
    "catisma": "Dokunulmadı; yeni hâli .yeni olarak kondu",
    "yerelde-silinmis": "Siz silmişsiniz: geri eklenmedi",
    "kaynakta-silinmis": "Kaynakta kaldırılmış: silinmedi, siz karar verin",
    "harf-farki": "Adı yalnızca büyük/küçük harfle ayrışıyor: dokunulmadı, siz karar verin",
    "simgesel-bag": "Yerelde simgesel bağ var: dokunulmadı, siz karar verin",
}


def isaret(k: Kalem) -> str:
    if k.calisir:
        return "  [ÇALIŞIR]"
    return "  [KURAL]" if kural_mi(k.yol) else ""


def plan_yazdir(plan: list[Kalem], basliklar: dict[str, str] = ACIKLAMA) -> None:
    for durum in basliklar:
        kalemler = [k for k in plan if k.durum == durum]
        if not kalemler:
            continue
        print(f"\n{basliklar[durum]} ({len(kalemler)}):")
        for k in kalemler:
            print(f"  - {k.yol}{isaret(k)}")
    if basliklar is not ACIKLAMA:
        return  # uygulama sonrası döküm: uyarılar kontrol aşamasında verildi
    yazilan = [k for k in plan if k.durum in YAZILAN]
    if any(k.calisir for k in yazilan):
        print(
            "\n[ÇALIŞIR] işaretli dosyalar bilgisayarınızda çalışan betikler, onları tetikleyen "
            "ayarlar ya da git'in neyi izleyeceğini belirleyen dosyalardır. Uygulamadan önce "
            "değişikliği okuyun."
        )
    if any(not k.calisir and kural_mi(k.yol) for k in yazilan):
        print("[KURAL] işaretli dosyalar ajanın nasıl davranacağını belirleyen talimatlardır.")
    if any(k.yol == ".gitignore" for k in yazilan):
        print(
            ".gitignore değişiyor: müvekkil klasörlerini ve maskeleme anahtarlarını depo dışında "
            "tutan satırların yerinde durduğunu kontrol edin."
        )


def surum_notu(kaynak_kok: Path, yerel_surum: str) -> str:
    p = kaynak_kok / "SURUM-NOTLARI.md"
    if not normal_dosya_mi(p):
        return ""
    satirlar, al = [], False
    with p.open(encoding="utf-8", errors="replace") as f:
        notlar = f.read(65536)
    for s in notlar.splitlines():
        if s.startswith("## "):
            baslik = s[3:].split()[0] if s[3:].split() else ""
            al = surum_sayi(baslik) > surum_sayi(yerel_surum)
        if al:
            satirlar.append(s)
    return "\n".join(f"  | {gorunur_metin(s)}" for s in satirlar[:60])


def kontrol(_args) -> int:
    with tempfile.TemporaryDirectory(prefix="sablon-") as gecici:
        kaynak_kok, kaynak, dal, commit = kaynagi_indir(Path(gecici) / "kaynak")
        yerel_s, kaynak_s = surum_oku(KOK), surum_oku(kaynak_kok)
        plan, _ = plan_cikar(kaynak_kok)
        print(f"Kaynak: {kaynak} (dal: {dal}, commit: {commit[:12]})")
        print(f"Kurulu sürüm: {yerel_s}   Kaynaktaki sürüm: {kaynak_s}")
        if surum_sayi(kaynak_s) < surum_sayi(yerel_s):
            print("Kaynaktaki sürüm kurulu sürümden ESKİ. Güncelleme uygulanmaz.")
        elif not plan:
            print("Şablon güncel; değişecek dosya yok.")
        else:
            not_ = surum_notu(kaynak_kok, yerel_s)
            if not_:
                print("\nSürüm notları:\n" + not_)
            plan_yazdir(plan)
            print(
                "\nUygulamak için: python3 araclar/guncelle.py uygula --onay\n"
                "Yalnızca bu listede gösterilen uygulanır; kaynak ya da dosyalarınız arada "
                "değişirse 'uygula' durur ve yeniden 'kontrol' ister."
            )
        durum = {
            "kontrol_tarihi": dt.date.today().isoformat(),
            "kurulu": yerel_s,
            "kaynak": kaynak_s,
            "degisecek": len([1 for k in plan if k.durum in YAZILAN]),
            "kaynak_adresi": kaynak,
            "dal": dal,
            "commit": commit,
            "plan_ozeti": plan_ozeti(plan),
        }
        json_yaz(KOK / DURUM, durum)
    return 0


def yazilabilir_mi(hedef: Path) -> str | None:
    """Hedefe yazılamayacaksa nedenini döndürür (hiçbir şey yazmadan)."""
    if hedef.is_dir():
        return "aynı adda klasör var"
    if hedef.exists() and not normal_dosya_mi(hedef):
        return "normal dosya değil"
    ust = hedef.parent
    while not ust.exists():
        ust = ust.parent
    if not ust.is_dir():
        return f"{ust.relative_to(KOK)} klasör değil"
    if not os.access(ust, os.W_OK | os.X_OK):
        return f"{ust.relative_to(KOK) if ust != KOK else '.'} klasörüne yazma izni yok"
    return None


def uygula(args) -> int:
    if not args.onay:
        sys.exit("Uygulamak için --onay gerekir. Önce 'kontrol' ile değişiklikleri görün.")
    onceki = json_oku(KOK / DURUM)
    with tempfile.TemporaryDirectory(prefix="sablon-") as gecici:
        kaynak_kok, kaynak, dal, commit = kaynagi_indir(Path(gecici) / "kaynak")
        if not onceki.get("commit") or not onceki.get("plan_ozeti"):
            sys.exit(
                "Önce 'python3 araclar/guncelle.py kontrol' çalıştırın: 'uygula' yalnızca son "
                "kontrolde gösterilen değişiklikleri uygular."
            )
        yerel_s, kaynak_s = surum_oku(KOK), surum_oku(kaynak_kok)
        plan, yeni_manifest = plan_cikar(kaynak_kok)
        if (onceki.get("kaynak_adresi"), onceki.get("dal"), onceki.get("commit")) != (kaynak, dal, commit):
            sys.exit(
                "Kaynak kontrolden sonra değişti; önce kontrol çalıştırın. "
                f"(kontrol edilen: {gorunur_metin(str(onceki['commit'])[:12])}, şimdiki: {commit[:12]}) "
                "Hiçbir dosya değiştirilmedi."
            )
        if onceki.get("plan_ozeti") != plan_ozeti(plan):
            sys.exit(
                "Uygulanacak liste son kontrolde gösterilenle aynı değil (kaynak kontrolden sonra "
                "değişti ya da yerel dosyalar değişti); önce kontrol çalıştırın. "
                "Hiçbir dosya değiştirilmedi."
            )
        if surum_sayi(kaynak_s) < surum_sayi(yerel_s):
            sys.exit("Kaynaktaki sürüm kurulu sürümden eski; uygulanmadı.")
        if not plan:
            print("Şablon güncel; yapılacak bir şey yok.")
            return 0

        yedek_ana = KOK / YEDEK
        if bag_mi(yedek_ana):
            sys.exit(f"Yedek klasörü simgesel bağ: {YEDEK}. Hiçbir dosya değiştirilmedi.")
        if diskteki_adi(KOK, YEDEK, {}) is not None:
            sys.exit(f"Yedek klasöründe harf farkı var: {YEDEK}. Hiçbir dosya değiştirilmedi.")
        try:
            yedek_ana.mkdir(mode=0o700, exist_ok=True)
            damga = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
            yedek_kok = Path(tempfile.mkdtemp(prefix=damga + "-", dir=yedek_ana))
        except OSError as e:
            sys.exit(f"Yedek klasörü oluşturulamadı: {e}. Hiçbir dosya değiştirilmedi.")
        hazirlik = yedek_kok / ".hazirlik"
        # VERSION en sona: yarıda kalırsa kurulu sürüm eski görünmeye devam etsin
        isler = sorted((k for k in plan if k.durum in YAZILAN), key=lambda k: (k.yol == "VERSION", k.yol))

        # 1. Ön denetim ve hazırlık: bu aşamada çalışma dosyalarının hiçbiri değişmez.
        hedefler: dict[str, Path] = {}
        try:
            for k in isler:
                if not guvenli_mi(k.yol) or bag_var(KOK, k.yol):  # asla olmamalı; yine de dur
                    sys.exit(f"Güvenli olmayan yol reddedildi: {k.yol}. Hiçbir dosya değiştirilmedi.")
                hedef = KOK / k.yol
                if k.durum == "catisma":
                    hedef = hedef.with_name(hedef.name + ".yeni")
                    if bag_mi(hedef):
                        sys.exit(f"Simgesel bağ reddedildi: {k.yol}.yeni. Hiçbir dosya değiştirilmedi.")
                neden = yazilabilir_mi(hedef)
                if neden:
                    sys.exit(
                        f"Yazılamıyor: {hedef.relative_to(KOK)} ({neden}). Hiçbir dosya değiştirilmedi; "
                        "nedeni giderip yeniden deneyin."
                    )
                hazir = hazirlik / k.yol
                hazir.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(kaynak_kok / k.yol, hazir, follow_symlinks=False)
                if not normal_dosya_mi(hazir) or sha(hazir) != k.ozet:
                    sys.exit(f"Hazırlanan dosya plandakiyle aynı değil: {k.yol}. Hiçbir dosya değiştirilmedi.")
                if k.durum == "guncellenecek":
                    (yedek_kok / k.yol).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(hedef, yedek_kok / k.yol, follow_symlinks=False)
                    shutil.copymode(hedef, hazir)  # dosya izinleri sizdeki gibi kalır
                hedefler[k.yol] = hedef
            if json_oku(KOK / DURUM) != onceki:
                sys.exit("Son kontrol kaydı değişti, önce kontrol çalıştırın. Hiçbir dosya değiştirilmedi.")
        except (OSError, SystemExit) as e:
            shutil.rmtree(yedek_kok, ignore_errors=True)  # hiçbir şey değişmedi; yedeğe gerek yok
            if isinstance(e, SystemExit):
                raise
            sys.exit(f"Hazırlık yapılamadı: {e}. Hiçbir dosya değiştirilmedi.")

        # 2. Yerine taşıma: her dosya tek adımda değişir; manifest en son yazılır.
        yazilan: list[Kalem] = []
        try:
            for k in isler:
                hedef = hedefler[k.yol]
                yerel = KOK / k.yol
                yerel_ozet = sha(yerel) if not bag_var(KOK, k.yol) and normal_dosya_mi(yerel) else None
                hedef_yolu = hedef.relative_to(KOK).as_posix()
                if (yerel_ozet != k.yerel_ozet or bag_var(KOK, hedef_yolu)
                        or diskteki_adi(KOK, hedef_yolu, {}) is not None):
                    raise OSError(f"Hazırlık sırasında hedef değişti: {hedef_yolu}")
                hedef.parent.mkdir(parents=True, exist_ok=True)
                os.replace(hazirlik / k.yol, hedef)
                yazilan.append(k)
            json_yaz(KOK / MANIFEST, {"surum": kaynak_s, "dosyalar": yeni_manifest}, girinti=1)
        except (OSError, KeyboardInterrupt) as e:
            kalan = [k for k in isler if k not in yazilan]
            print(f"GÜNCELLEME YARIM KALDI: {str(e) or type(e).__name__}")
            print(f"Yazılan dosyalar ({len(yazilan)}):")
            for k in yazilan:
                print(f"  - {hedefler[k.yol].relative_to(KOK)}{isaret(k)}")
            print(f"Yazılamayan dosyalar ({len(kalan)}):")
            for k in kalan:
                print(f"  - {hedefler[k.yol].relative_to(KOK)}{isaret(k)}")
            if any(k.durum == "guncellenecek" for k in yazilan):
                print(f"Üzerine yazılanların eski hâlleri: {yedek_kok.relative_to(KOK)}/")
            print(
                f"{MANIFEST} yazılmadı; kurulu sürüm kaydı eski hâlinde. Nedeni giderin, sonra "
                "sırayla 'kontrol' ve 'uygula --onay' çalıştırın: kalan dosyalar tamamlanır."
            )
            shutil.rmtree(hazirlik, ignore_errors=True)
            return 1
        shutil.rmtree(hazirlik, ignore_errors=True)
        if not any(k.durum == "guncellenecek" for k in yazilan):
            shutil.rmtree(yedek_kok, ignore_errors=True)
        (KOK / DURUM).unlink(missing_ok=True)

        print(f"Sürüm {yerel_s} -> {kaynak_s} (commit: {commit[:12]})")
        plan_yazdir(plan, SONUC)
        say = {d: len([1 for k in plan if k.durum == d]) for d in YAZILAN}
        print(
            f"\nEklenen: {say['yeni']}  Güncellenen: {say['guncellenecek']}  "
            f".yeni olarak bırakılan: {say['catisma']}"
        )
        if say["guncellenecek"]:
            print(f"Eski hâller: {yedek_kok.relative_to(KOK)}/")
        if say["catisma"]:
            print(".yeni dosyalarını kendi sürümünüzle karşılaştırıp birleştirin, sonra .yeni dosyasını silin.")
    return 0


def git_dosyalari() -> set[str] | None:
    """Git'in izlediği veya yok saymadığı dosyalar; git yoksa None."""
    try:
        c = subprocess.run(
            ["git", "-C", str(KOK), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            check=True, capture_output=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return {p for p in c.stdout.decode("utf-8").split("\0") if p}


def manifest(args) -> int:
    dosyalar = yonetilenler(KOK)
    izlenen = git_dosyalari()
    if izlenen is not None:  # kurulumla inen, depoya girmeyen içerik manifeste yazılmaz
        dosyalar = {y: h for y, h in dosyalar.items() if y in izlenen}
    veri = {"surum": surum_oku(KOK), "dosyalar": dosyalar}
    metin = json.dumps(veri, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    hedef = KOK / MANIFEST
    if args.kontrol:
        if not normal_dosya_mi(hedef) or hedef.read_text(encoding="utf-8") != metin:
            print(
                "Manifest güncel değil. Şablon bakımcısıysanız: "
                "python3 araclar/guncelle.py manifest --bakimci"
            )
            return 1
        print("Manifest güncel.")
        return 0
    kaynak = json_oku(KOK / AYAR).get("kaynak")
    if kaynak and not args.bakimci:
        print(
            "Bu komut şablon bakımcıları içindir. Bu kopyada kaynak adresi tanımlı (şablonu "
            "kullanan bir büro kopyası): manifest yeniden üretilirse sizin değişiklikleriniz "
            "taban sayılır ve sonraki güncellemede sorulmadan ezilir. Manifest yazılmadı. "
            "Gerçekten şablonun bakımını yapıyorsanız --bakimci ekleyin."
        )
        return 1
    json_yaz(hedef, veri, girinti=1)
    print(f"{MANIFEST} yazıldı: {len(veri['dosyalar'])} dosya, sürüm {veri['surum']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Şablon güncelleme aracı")
    alt = ap.add_subparsers(dest="komut")
    alt.add_parser("kontrol", help="Yeni sürümü ve değişecek dosyaları göster")
    u = alt.add_parser("uygula", help="Son kontrolde gösterilen değişiklikleri uygula")
    u.add_argument("--onay", action="store_true")
    m = alt.add_parser("manifest", help="Manifesti yeniden üret (şablon bakımcıları)")
    m.add_argument("--kontrol", action="store_true", help="yalnızca güncel mi diye bak; dosya yazma")
    m.add_argument("--bakimci", action="store_true", help="kaynak adresi tanımlı kopyada da yaz")
    args = ap.parse_args()
    return {"uygula": uygula, "manifest": manifest}.get(args.komut, kontrol)(args)


if __name__ == "__main__":
    sys.exit(main())

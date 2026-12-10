#!/usr/bin/env python3
"""Şablon güncelleme aracı.

    python3 araclar/guncelle.py kontrol          # yeni sürüm var mı, ne değişecek
    python3 araclar/guncelle.py uygula --onay    # değişiklikleri uygula
    python3 araclar/guncelle.py manifest         # (şablon bakımcıları) manifesti yeniden üret

Güvenlik ilkeleri:
- Yalnızca aşağıdaki YÖNETİLEN yollar güncellenir. Dosyalar, müvekkiller, bilgi
  notları, takip tabloları, büro profili ve tercihlere asla dokunulmaz.
- Kaynaktan gelen hiçbir kod bu betik tarafından çalıştırılmaz; yalnızca kopyalanır.
- Sizin değiştirdiğiniz bir dosyanın üzerine yazılmaz; yeni hâli yanına
  "<dosya>.yeni" olarak konur.
- Üzerine yazılan her dosyanın eski hâli .sablon-yedek/ altına kopyalanır.
- "uygula" yalnızca --onay ile çalışır.

Harici bağımlılığı yoktur; yalnızca git gerekir.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
AYAR = ".sablon.json"
MANIFEST = ".sablon-manifest.json"
DURUM = ".sablon-durum.json"
YEDEK = ".sablon-yedek"

# Şablonun sahibi olduğu yollar. Bunların dışındaki hiçbir şeye dokunulmaz.
YONETILEN_ONEKLER = (".claude/skills/", "araclar/", "docs/", ".github/", "40-sablonlar/")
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
# İkinci emniyet: bu klasörlerde README dışında hiçbir şeye yazılmaz.
KORUNAN = ("00-gelen/", "10-dosyalar/", "20-muvekkiller/", "30-bilgi/", "50-takip/")
# Bilgisayarınızda çalışan veya çalışmayı tetikleyen dosyalar; listede ayrıca işaretlenir.
CALISIR = ("araclar/", ".claude/settings.json", ".github/workflows/")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def yonetilen_mi(yol: str) -> bool:
    if yol in YONETILEN_DOSYALAR:
        return True
    if not yol.startswith(YONETILEN_ONEKLER):
        return False
    return "__pycache__" not in yol and not yol.endswith((".pyc", ".yeni", ".DS_Store"))


def guvenli_mi(yol: str) -> bool:
    if yol.startswith("/") or ".." in Path(yol).parts:
        return False
    if yol in YONETILEN_DOSYALAR:
        return True
    if yol.startswith(KORUNAN) and Path(yol).name != "README.md":
        return False
    if yol.startswith("60-buro/") and yol not in YONETILEN_DOSYALAR:
        return False
    return yonetilen_mi(yol)


def yonetilenler(kok: Path) -> dict[str, str]:
    """Kökteki yönetilen dosyaların yol -> sha256 sözlüğü. Simgesel bağlar atlanır."""
    sonuc: dict[str, str] = {}
    adaylar = [kok / d for d in YONETILEN_DOSYALAR]
    for onek in YONETILEN_ONEKLER:
        klasor = kok / onek
        if klasor.is_dir():
            adaylar += [p for p in klasor.rglob("*")]
    for p in adaylar:
        if p.is_symlink() or not p.is_file():
            continue
        yol = p.relative_to(kok).as_posix()
        if guvenli_mi(yol):
            sonuc[yol] = sha(p)
    return sonuc


def json_oku(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def surum_oku(kok: Path) -> str:
    try:
        return (kok / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "0"


def surum_sayi(s: str) -> tuple[int, ...]:
    parcalar = []
    for x in s.split("."):
        rakam = "".join(c for c in x if c.isdigit())
        parcalar.append(int(rakam) if rakam else 0)
    return tuple(parcalar)


def kaynagi_indir(hedef: Path) -> tuple[Path, str]:
    ayar = json_oku(KOK / AYAR)
    kaynak = (ayar.get("kaynak") or "").strip()
    dal = (ayar.get("dal") or "main").strip()
    if not kaynak:
        sys.exit(
            f"Kaynak adresi tanımlı değil. {AYAR} dosyasındaki \"kaynak\" alanına şablon "
            "deposunun https adresini yazın."
        )
    yerel = Path(kaynak).expanduser()
    if not (kaynak.startswith("https://") or (yerel.is_absolute() and yerel.is_dir())):
        sys.exit("Kaynak yalnızca https:// adresi veya var olan bir yerel klasör olabilir.")
    ortam = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    komut = [
        "git", "-c", "core.hooksPath=/dev/null", "clone", "--quiet", "--depth", "1",
        "--branch", dal, "--", kaynak, str(hedef),
    ]
    try:
        subprocess.run(komut, check=True, env=ortam, capture_output=True, text=True, timeout=120)
    except FileNotFoundError:
        sys.exit("git bulunamadı.")
    except subprocess.TimeoutExpired:
        sys.exit("Kaynak 120 saniyede indirilemedi.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"Kaynak indirilemedi: {e.stderr.strip() or e}")
    return hedef, kaynak


def plan_cikar(kaynak_kok: Path) -> tuple[list[tuple[str, str]], dict[str, str]]:
    """(durum, yol) listesi ve uygulama sonrası yazılacak manifest."""
    yukari = yonetilenler(kaynak_kok)
    yerel = yonetilenler(KOK)
    taban = json_oku(KOK / MANIFEST).get("dosyalar", {})
    plan: list[tuple[str, str]] = []
    yeni_manifest: dict[str, str] = {}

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
            plan.append(("yeni" if base is None else "yerelde-silinmis", yol))
            if base is not None:
                yeni_manifest[yol] = up
        elif loc == base:
            plan.append(("guncellenecek", yol))
        else:
            plan.append(("catisma", yol))
    for yol in sorted(set(taban) - set(yukari)):
        if yol in yerel:
            plan.append(("kaynakta-silinmis", yol))
    return plan, yeni_manifest


ACIKLAMA = {
    "yeni": "Yeni dosya eklenecek",
    "guncellenecek": "Güncellenecek",
    "catisma": "Siz değiştirmişsiniz: dokunulmayacak, yeni hâli .yeni olarak konacak",
    "yerelde-silinmis": "Siz silmişsiniz: geri eklenmeyecek",
    "kaynakta-silinmis": "Kaynakta kaldırılmış: silinmeyecek, siz karar verin",
}


def plan_yazdir(plan: list[tuple[str, str]]) -> None:
    for durum in ACIKLAMA:
        yollar = [y for d, y in plan if d == durum]
        if not yollar:
            continue
        print(f"\n{ACIKLAMA[durum]} ({len(yollar)}):")
        for y in yollar:
            isaret = "  [ÇALIŞIR]" if y.startswith(CALISIR) or y in CALISIR else ""
            print(f"  - {y}{isaret}")
    if any((y.startswith(CALISIR) or y in CALISIR) for d, y in plan if d in ("yeni", "guncellenecek")):
        print(
            "\n[ÇALIŞIR] işaretli dosyalar bilgisayarınızda çalışan betikler veya onları "
            "tetikleyen ayarlardır. Uygulamadan önce değişikliği okuyun."
        )


def surum_notu(kaynak_kok: Path, yerel_surum: str) -> str:
    p = kaynak_kok / "SURUM-NOTLARI.md"
    if not p.exists():
        return ""
    satirlar, al = [], False
    for s in p.read_text(encoding="utf-8").splitlines():
        if s.startswith("## "):
            baslik = s[3:].split()[0] if s[3:].split() else ""
            al = surum_sayi(baslik) > surum_sayi(yerel_surum)
        if al:
            satirlar.append(s)
    return "\n".join(satirlar[:60]).strip()


def kontrol(_args) -> int:
    with tempfile.TemporaryDirectory(prefix="sablon-") as gecici:
        kaynak_kok, kaynak = kaynagi_indir(Path(gecici) / "kaynak")
        yerel_s, kaynak_s = surum_oku(KOK), surum_oku(kaynak_kok)
        plan, _ = plan_cikar(kaynak_kok)
        print(f"Kaynak: {kaynak}")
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
            print("\nUygulamak için: python3 araclar/guncelle.py uygula --onay")
        durum = {
            "kontrol_tarihi": dt.date.today().isoformat(),
            "kurulu": yerel_s,
            "kaynak": kaynak_s,
            "degisecek": len([1 for d, _ in plan if d in ("yeni", "guncellenecek", "catisma")]),
        }
        (KOK / DURUM).write_text(json.dumps(durum, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


def uygula(args) -> int:
    if not args.onay:
        sys.exit("Uygulamak için --onay gerekir. Önce 'kontrol' ile değişiklikleri görün.")
    with tempfile.TemporaryDirectory(prefix="sablon-") as gecici:
        kaynak_kok, _ = kaynagi_indir(Path(gecici) / "kaynak")
        yerel_s, kaynak_s = surum_oku(KOK), surum_oku(kaynak_kok)
        if surum_sayi(kaynak_s) < surum_sayi(yerel_s):
            sys.exit("Kaynaktaki sürüm kurulu sürümden eski; uygulanmadı.")
        plan, yeni_manifest = plan_cikar(kaynak_kok)
        if not plan:
            print("Şablon güncel; yapılacak bir şey yok.")
            return 0
        yedek_kok = KOK / YEDEK / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        sayac = {"yeni": 0, "guncellenecek": 0, "catisma": 0}
        for durum, yol in plan:
            if durum not in sayac:
                continue
            if not guvenli_mi(yol):  # asla olmamalı; yine de dur
                sys.exit(f"Güvenli olmayan yol reddedildi: {yol}")
            kaynak_dosya, hedef = kaynak_kok / yol, KOK / yol
            hedef.parent.mkdir(parents=True, exist_ok=True)
            if durum == "catisma":
                shutil.copyfile(kaynak_dosya, hedef.with_name(hedef.name + ".yeni"))
            else:
                if hedef.exists():
                    (yedek_kok / yol).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(hedef, yedek_kok / yol)
                shutil.copyfile(kaynak_dosya, hedef)
            sayac[durum] += 1
        (KOK / MANIFEST).write_text(
            json.dumps({"surum": kaynak_s, "dosyalar": yeni_manifest}, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        (KOK / DURUM).unlink(missing_ok=True)
        print(f"Sürüm {yerel_s} -> {kaynak_s}")
        print(f"Eklenen: {sayac['yeni']}  Güncellenen: {sayac['guncellenecek']}  .yeni olarak bırakılan: {sayac['catisma']}")
        if sayac["guncellenecek"]:
            print(f"Eski hâller: {yedek_kok.relative_to(KOK)}/")
        if sayac["catisma"]:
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
        if not hedef.exists() or hedef.read_text(encoding="utf-8") != metin:
            print("Manifest güncel değil. 'python3 araclar/guncelle.py manifest' çalıştırın.")
            return 1
        print("Manifest güncel.")
        return 0
    hedef.write_text(metin, encoding="utf-8")
    print(f"{MANIFEST} yazıldı: {len(veri['dosyalar'])} dosya, sürüm {veri['surum']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Şablon güncelleme aracı")
    alt = ap.add_subparsers(dest="komut")
    alt.add_parser("kontrol", help="Yeni sürümü ve değişecek dosyaları göster")
    u = alt.add_parser("uygula", help="Değişiklikleri uygula")
    u.add_argument("--onay", action="store_true")
    m = alt.add_parser("manifest", help="Manifesti yeniden üret (şablon bakımcıları)")
    m.add_argument("--kontrol", action="store_true")
    args = ap.parse_args()
    return {"uygula": uygula, "manifest": manifest}.get(args.komut, kontrol)(args)


if __name__ == "__main__":
    sys.exit(main())

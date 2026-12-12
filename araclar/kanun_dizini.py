#!/usr/bin/env python3
"""Kanun bağlantıları sayfasını bir TSV dökümünden üretir.

    python3 araclar/kanun_dizini.py DOKUM.tsv --tarih 2026-12-11
    python3 araclar/kanun_dizini.py DOKUM.tsv --zorla     # kayıt sayısı belirgin düşse de yaz

Girdi satırı (TAB veya " ||| " ile ayrılmış):
    [sayfa]  mevzuat_id  kanun_no  tertip  rg_tarihi  rg_sayisi  ad

Çıktı: 30-bilgi/mevzuat/kanun-baglantilari.md

Betik ağa çıkmaz; dökümü siz sağlarsınız (bkz. docs/kaynak-baglama.md).

Doğrulama (bir sorun varsa sayfa yazılmaz, çıkış kodu 1):
- mevzuat_id ve kanun_no yalnızca rakam; tertip boş ya da en çok iki rakam;
  rg_tarihi boş ya da YYYY-AA-GG ile başlar; rg_sayisi boş ya da rakam, ardından
  isteğe bağlı parantezli not ("17619 (Mükerrer)"); ad boş olamaz.
- Aynı mevzuat_id birebir aynı alanlarla yinelenirse tek satır yazılır; farklı alanlarla
  gelirse sorundur. Aynı kanun_no + tertip iki ayrı kimlikle gelirse sorundur.
- Dökümde kayıt yoksa sayfa yazılmaz. Kayıt sayısı mevcut sayfadakinin %90'ının
  altındaysa (eksik döküm olasılığı) "--zorla" olmadan yazılmaz.
- "--kaynak-notu" verilmezse mevcut sayfadaki köken notu korunur.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HEDEF = KOK / "30-bilgi" / "mevzuat" / "kanun-baglantilari.md"
ADALET = "https://mevzuat.adalet.gov.tr/mevzuat/{id}"
RESMI = "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo={no}&MevzuatTur=1&MevzuatTertip={tertip}"
ESIK = 0.9  # yeni kayıt sayısı / mevcut kayıt sayısı bunun altındaysa --zorla gerekir

RAKAM = re.compile(r"[0-9]+")
TERTIP = re.compile(r"[0-9]{0,2}")
RG_SAYI = re.compile(r"(?:[0-9]{1,6}(?: ?\([^()|\[\]<>]{1,30}\))?)?")
SATIR = re.compile(r"^\| [0-9]+ \|.*\(https://mevzuat\.adalet\.gov\.tr/mevzuat/[0-9]+\)", re.M)
NOT = re.compile(r"\*\*[0-9]+ kayıt\*\*, [0-9.]* ?tarihinde derlendi\.[ \t]*(.*)")
MARKDOWN_ISARET = re.compile(r"([\\\x60*_\[\]<>&~!$])")


def iso_tarih(s: str) -> dt.date | None:
    if not re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?![0-9])", s):
        return None
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def oku(yol: Path) -> tuple[list[dict], list[str]]:
    kayitlar: dict[str, dict] = {}
    no_tertip: dict[tuple[str, str], str] = {}
    sorunlar: list[str] = []
    for i, satir in enumerate(yol.read_text(encoding="utf-8-sig").split("\n"), 1):
        satir = satir.rstrip("\r")
        if not satir.strip():
            continue
        alanlar = [a.strip() for a in (satir.split(" ||| ") if " ||| " in satir else satir.split("\t"))]
        if len(alanlar) == 7:
            alanlar = alanlar[1:]
        if len(alanlar) != 6:
            sorunlar.append(f"satır {i}: {len(alanlar)} alan (6 bekleniyor)")
            continue
        mid, no, tertip, rg_t, rg_s, ad = alanlar
        if not RAKAM.fullmatch(mid) or not RAKAM.fullmatch(no):
            sorunlar.append(f"satır {i}: sayısal olmayan kimlik veya numara ({mid!r}, {no!r})")
            continue
        hata = []
        if not TERTIP.fullmatch(tertip):
            hata.append(f"tertip {tertip!r}")
        if rg_t and iso_tarih(rg_t) is None:
            hata.append(f"RG tarihi {rg_t!r} (YYYY-AA-GG bekleniyor)")
        if not RG_SAYI.fullmatch(rg_s):
            hata.append(f"RG sayısı {rg_s!r}")
        # Tablo hücresini bozabilecek her şey (|, satır sonu, denetim karakteri) boşluğa/eğik çizgiye döner
        ad = " ".join("".join(c if c.isprintable() else " " for c in ad.replace("|", "/")).split())
        if not ad:
            hata.append("ad boş")
        if hata:
            sorunlar.append(f"satır {i}: geçersiz alan: " + "; ".join(hata))
            continue
        kayit = {"id": mid, "no": no, "tertip": tertip or "5", "rg_t": rg_t[:10], "rg_s": rg_s, "ad": ad}
        if mid in kayitlar:
            if kayitlar[mid] != kayit:
                farkli = ", ".join(k for k in kayit if kayit[k] != kayitlar[mid][k])
                sorunlar.append(f"satır {i}: {mid} kimliği farklı bilgilerle yineleniyor ({farkli})")
            continue
        anahtar = (no, kayit["tertip"])
        if anahtar in no_tertip:
            sorunlar.append(
                f"satır {i}: {no} sayılı kanun (tertip {kayit['tertip']}) iki ayrı kimlikle geldi "
                f"({no_tertip[anahtar]}, {mid})"
            )
            continue
        no_tertip[anahtar] = mid
        kayitlar[mid] = kayit
    sirali = sorted(kayitlar.values(), key=lambda k: (int(k["no"]), k["tertip"], int(k["id"])))
    return sirali, sorunlar


def tarih_tr(s: str) -> str:
    t = iso_tarih(s)
    return t.strftime("%d.%m.%Y") if t else ""


def hedefi_dogrula() -> None:
    """Çıktı yolu ve üst klasörleri normal dosya sistemi öğeleri olmalı."""
    for p in (HEDEF.parent.parent, HEDEF.parent, HEDEF):
        try:
            bilgi = p.lstat()
        except FileNotFoundError:
            continue
        normal = stat.S_ISREG(bilgi.st_mode) if p == HEDEF else stat.S_ISDIR(bilgi.st_mode)
        yeniden_ayristir = getattr(bilgi, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        if not normal or yeniden_ayristir:
            raise OSError(f"{p.relative_to(KOK)} simgesel bağ ya da beklenmeyen dosya türü")


def duz_metin(metin: str) -> str:
    """Döküm alanlarını bağlantı, görsel veya HTML oluşturmayacak biçimde yazar."""
    return MARKDOWN_ISARET.sub(r"\\\1", metin)


def mevcut_sayfa() -> tuple[int, str]:
    """Mevcut sayfadaki kayıt sayısı ve köken notu (sayfa yoksa 0, "")."""
    try:
        metin = HEDEF.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return 0, ""
    m = NOT.search(metin)
    return len(SATIR.findall(metin)), (m.group(1).strip() if m else "")


def yaz(kayitlar: list[dict], tarih: str, kaynak_notu: str) -> None:
    s = [
        "# Kanun bağlantıları",
        "",
        (f"Adalet Bakanlığı UYAP Mevzuat sitesindeki ({ADALET.format(id='…')}) kanun kayıtlarının bağlantıları. "
         f"**{len(kayitlar)} kayıt**, {tarih_tr(tarih)} tarihinde derlendi. {kaynak_notu}").rstrip(),
        "",
        "- **Ajan için:** Bu sayfayı baştan sona okuma; kanun numarasıyla veya adından bir sözcükle **ara**. "
        "Bağlantı yalnızca kanunun yerini gösterir: madde metni ve yürürlük durumu her kullanımda kaynaktan doğrulanır.",
        "- **Kapsam:** Liste sitenin \"Kanunlar\" türündeki kayıtlarıdır. Mülga kanunlar, KHK'lar, yönetmelikler ve "
        "ayrı kaydı olmayan değişiklik kanunları burada yoktur. Listede olmaması bir kanunun yürürlükte olmadığını göstermez.",
        "- **Aynı numara:** Farklı tertiplerde aynı numarayı taşıyan kanunlar vardır; tertip sütununa bakın.",
        "- **Yenileme:** `python3 araclar/kanun_dizini.py DOKUM.tsv --tarih YYYY-AA-GG`",
        "",
        "| No | Tertip | Kanun | RG tarihi | RG sayısı | UYAP Mevzuat | mevzuat.gov.tr |",
        "|---|---|---|---|---|---|---|",
    ]
    for k in kayitlar:
        s.append(
            f"| {k['no']} | {k['tertip']} | {duz_metin(k['ad'])} | {tarih_tr(k['rg_t'])} | {duz_metin(k['rg_s'])} | "
            f"[aç]({ADALET.format(id=k['id'])}) | [aç]({RESMI.format(no=k['no'], tertip=k['tertip'])}) |"
        )
    HEDEF.parent.mkdir(parents=True, exist_ok=True)
    # Önce yanına yaz, sonra yer değiştir: yarım kalan yazma mevcut sayfayı bozmasın
    gecici = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=HEDEF.parent, suffix=".tmp", delete=False,
        ) as f:
            gecici = Path(f.name)
            f.write("\n".join(s) + "\n")
        os.replace(gecici, HEDEF)
    finally:
        if gecici is not None:
            gecici.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Kanun bağlantıları sayfasını üret")
    ap.add_argument("dokum", type=Path)
    ap.add_argument("--tarih", default=dt.date.today().isoformat(), help="derleme tarihi, YYYY-AA-GG")
    ap.add_argument("--kaynak-notu", default=None,
                    help="giriş paragrafına eklenecek köken notu (verilmezse mevcut not korunur)")
    ap.add_argument("--zorla", action="store_true",
                    help="kayıt sayısı mevcut sayfanın belirgin altında olsa da yaz")
    args = ap.parse_args()
    if iso_tarih(args.tarih) is None or len(args.tarih) != 10:
        print(f"SORUN: --tarih {args.tarih!r} geçerli değil (YYYY-AA-GG bekleniyor); sayfa yazılmadı.")
        return 1
    try:
        kayitlar, sorunlar = oku(args.dokum)
    except (OSError, UnicodeDecodeError) as e:
        print(f"SORUN: döküm okunamadı ({e}); sayfa yazılmadı.")
        return 1
    for x in sorunlar:
        print("SORUN:", x)
    if sorunlar:
        print(f"{len(sorunlar)} sorun var; sayfa yazılmadı.")
        return 1
    if not kayitlar:
        print("Dökümde kayıt yok; sayfa yazılmadı.")
        return 1
    try:
        hedefi_dogrula()
        onceki, eski_not = mevcut_sayfa()
        if onceki and len(kayitlar) < onceki * ESIK and not args.zorla:
            print(
                f"Dökümde {len(kayitlar)} kayıt var, mevcut sayfada {onceki}. Döküm eksik olabilir; sayfa yazılmadı. "
                "Azalma bilerek yapılıyorsa --zorla ekleyin."
            )
            return 1
        notu = eski_not if args.kaynak_notu is None else args.kaynak_notu
        notu = " ".join(notu.replace("|", "/").split())
        yaz(kayitlar, args.tarih, notu)
    except OSError as e:
        print(f"SORUN: bağlantı sayfası yazılamadı ({e}).")
        return 1
    print(f"{HEDEF.relative_to(KOK)} yazıldı: {len(kayitlar)} kayıt" + (f" (önceki: {onceki})" if onceki else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Kanun bağlantıları sayfasını bir TSV dökümünden üretir.

    python3 araclar/kanun_dizini.py DOKUM.tsv --tarih 2026-12-11

Girdi satırı (TAB veya " ||| " ile ayrılmış):
    [sayfa]  mevzuat_id  kanun_no  tertip  rg_tarihi  rg_sayisi  ad

Çıktı: 30-bilgi/mevzuat/kanun-baglantilari.md

Betik ağa çıkmaz; dökümü siz sağlarsınız (bkz. docs/kaynak-baglama.md).
Aynı mevzuat_id iki kez gelirse tek satır yazılır; sayısal olmayan kimlikler reddedilir.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
HEDEF = KOK / "30-bilgi" / "mevzuat" / "kanun-baglantilari.md"
ADALET = "https://mevzuat.adalet.gov.tr/mevzuat/{id}"
RESMI = "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo={no}&MevzuatTur=1&MevzuatTertip={tertip}"


def oku(yol: Path) -> tuple[list[dict], list[str]]:
    kayitlar: dict[str, dict] = {}
    sorunlar: list[str] = []
    for i, satir in enumerate(yol.read_text(encoding="utf-8").splitlines(), 1):
        if not satir.strip():
            continue
        alanlar = [a.strip() for a in (satir.split(" ||| ") if " ||| " in satir else satir.split("\t"))]
        if len(alanlar) == 7:
            alanlar = alanlar[1:]
        if len(alanlar) != 6:
            sorunlar.append(f"satır {i}: {len(alanlar)} alan (6 bekleniyor)")
            continue
        mid, no, tertip, rg_t, rg_s, ad = alanlar
        if not mid.isdigit() or not no.isdigit():
            sorunlar.append(f"satır {i}: sayısal olmayan kimlik veya numara ({mid!r}, {no!r})")
            continue
        if mid in kayitlar:
            if kayitlar[mid]["no"] != no:
                sorunlar.append(f"satır {i}: {mid} kimliği iki farklı numarayla geldi")
            continue
        kayitlar[mid] = {
            "id": mid, "no": no, "tertip": tertip or "5",
            "rg_t": rg_t, "rg_s": rg_s, "ad": " ".join(ad.replace("|", "/").split()),
        }
    sirali = sorted(kayitlar.values(), key=lambda k: (int(k["no"]), k["tertip"], int(k["id"])))
    return sirali, sorunlar


def tarih_tr(s: str) -> str:
    try:
        return dt.date.fromisoformat(s[:10]).strftime("%d.%m.%Y")
    except ValueError:
        return ""


def yaz(kayitlar: list[dict], tarih: str, kaynak_notu: str) -> None:
    s = [
        "# Kanun bağlantıları",
        "",
        f"Adalet Bakanlığı UYAP Mevzuat sitesindeki ({ADALET.format(id='…')}) kanun kayıtlarının bağlantıları. "
        f"**{len(kayitlar)} kayıt**, {tarih_tr(tarih)} tarihinde derlendi. {kaynak_notu}".rstrip(),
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
            f"| {k['no']} | {k['tertip']} | {k['ad']} | {tarih_tr(k['rg_t'])} | {k['rg_s']} | "
            f"[aç]({ADALET.format(id=k['id'])}) | [aç]({RESMI.format(no=k['no'], tertip=k['tertip'])}) |"
        )
    HEDEF.parent.mkdir(parents=True, exist_ok=True)
    HEDEF.write_text("\n".join(s) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Kanun bağlantıları sayfasını üret")
    ap.add_argument("dokum", type=Path)
    ap.add_argument("--tarih", default=dt.date.today().isoformat())
    ap.add_argument("--kaynak-notu", default="")
    args = ap.parse_args()
    kayitlar, sorunlar = oku(args.dokum)
    for x in sorunlar:
        print("SORUN:", x)
    if sorunlar:
        print(f"{len(sorunlar)} sorun var; sayfa yazılmadı.")
        return 1
    yaz(kayitlar, args.tarih, args.kaynak_notu)
    print(f"{HEDEF.relative_to(KOK)} yazıldı: {len(kayitlar)} kayıt")
    return 0


if __name__ == "__main__":
    sys.exit(main())

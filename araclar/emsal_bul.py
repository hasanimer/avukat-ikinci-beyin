#!/usr/bin/env python3
"""Anonim emsal notlarında yerel aday araması. Yalnızca okur, ağa çıkmaz.

Örnek: python3 araclar/emsal_bul.py "ihtiyaç tahliye" --taraf "kiraya veren" --karsi-taraf kiracı
0 tarama tamamlandı (eşleşme olmayabilir), 1 kısmi tarama, 2 geçersiz istek veya kök.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle as d

KOK = d.KOK / "30-bilgi" / "emsal"
GRUPLAR = ("Taraf lehine", "Karşı taraf lehine", "Karma", "Yön incelenmeli")
NO = re.compile(r"[0-9]{4}/[0-9]+(?:-[0-9]+)?")


def sade(s: str) -> str:
    return " ".join(d.sade(unicodedata.normalize("NFC", s)).split())


def sozcukler(s: str) -> list[str]:
    return re.findall(r"[^\W_]+", sade(s))


def yon_grubu(yon: str, taraf: str, karsi: str) -> int:
    """Yalnız açık rol beyanı. Sonuç veya gerekçeden yön çıkarmaya çalışma."""
    yon = sade(yon)
    if yon == "karma":
        return 2
    for i, rol in enumerate((taraf, karsi)):
        if rol and yon == rol + " lehine":
            return i
    return 3


class Aday(NamedTuple):
    yol: str
    tarih: dt.date | None
    yon: str
    kayit: bool
    eslesme: int


def not_yollari(atlanan: list[str]):
    """Bağları ve korunan yolları aşağı inmeden önce ayıkla."""
    for dizin, altlar, adlar in os.walk(KOK, onerror=lambda _: atlanan.append("klasör")):
        p = Path(dizin)
        for ad in list(altlar):
            if d.katla(ad).startswith("_ornek-"):
                altlar.remove(ad)
            elif d.atlanan_ad(ad) or d.anahtar_adi_mi(ad, True) or d.bag_mi(p / ad):
                altlar.remove(ad)
                atlanan.append("klasör")
        for ad in sorted(adlar):
            if ad.lower().endswith(".md") and not d.katla(ad).startswith("_ornek-") and ad.lower() != "readme.md":
                yield p / ad


def var(t: str, kelimeler: set[str]) -> bool:
    """Ekli yazımlar için uzun köklerde ön ek, sayılarda tam eşleşme ara."""
    if t in kelimeler:
        return True
    if len(t) < 4 or not t.isalpha():
        return False
    if any(w.startswith(t) for w in kelimeler):
        return True
    # Harfler sadeleştirilmiş durumda. Örneğin talep → talebi, tanık → tanığı.
    yumusak = {"p": "b", "t": "d", "k": "g"}.get(t[-1])
    if not yumusak:
        return False
    kok = t[:-1] + yumusak
    return any(w.startswith(kok) and len(w) > len(kok) and w[len(kok)] in "aeiou" for w in kelimeler)


def ara(terimler: list[str], esas: str, karar: str):
    """Aynı künyenin öteki notlarını da kontrol et, yalnız eşleşenleri değil."""
    gruplar = defaultdict(list)
    atlanan = []
    for p in not_yollari(atlanan):
        try:
            metin = d.oku(p)
        except (OSError, ValueError):
            atlanan.append("okunamadı")
            continue
        bilgi = d.onbilgi_oku(metin)
        if (not bilgi or bilgi.get("tur") != "emsal" or d.kisisel_veri(d.goreli(p))
                or any(not c.isprintable() for c in d.goreli(p))):
            atlanan.append("geçersiz")
            continue
        e, k = (bilgi.get(a, "") for a in ("esas_no", "karar_no"))
        if (esas and esas != e) or (karar and karar != k):
            continue
        mahkeme, daire = (sade(bilgi.get(a, "")) for a in ("mahkeme", "daire"))
        tam = (all(not d.hucre_bos(x) and x != "bilinmiyor" for x in (mahkeme, daire))
               and NO.fullmatch(e) and NO.fullmatch(k))
        anahtar = (mahkeme, daire, e, k) if tam else (d.goreli(p),)
        tarih = d.tam_tarih(bilgi.get("karar_tarihi", ""))
        kontrol = d.tam_tarih(bilgi.get("dogrulama_tarihi", ""))
        kayit = bool(tam and tarih and kontrol and tarih <= kontrol <= dt.date.today()
                     and bilgi.get("dogrulama") == "dogrulandi"
                     and not d.hucre_bos(bilgi.get("kaynak", ""))
                     and sade(bilgi["kaynak"]) != "bilinmiyor")
        konu = set(sozcukler(bilgi.get("konu", "")))
        govde = re.split(r"^---\s*$", metin, maxsplit=2, flags=re.M)[-1]
        metindeki = konu.union(sozcukler(govde))
        eslesme = -1
        if all(var(t, metindeki) for t in terimler):
            eslesme = sum(var(t, konu) for t in terimler)
        gruplar[anahtar].append(Aday(d.goreli(p), tarih, sade(bilgi.get("yon", "")), kayit, eslesme))
    return [notlar for notlar in gruplar.values() if any(n.eslesme >= 0 for n in notlar)], atlanan


def rapor(gruplar, taraf, karsi, sinir):
    sirali = defaultdict(list)
    for notlar in gruplar:
        en_iyi = max(n.eslesme for n in notlar)
        tarihler = {n.tarih for n in notlar}
        yonler = {n.yon for n in notlar}
        tarih = notlar[0].tarih if len(tarihler) == 1 else None
        celiski = len(yonler) > 1 or len(tarihler) > 1 or len({n.kayit for n in notlar}) > 1
        grup = 3 if celiski else yon_grubu(notlar[0].yon, taraf, karsi)
        if celiski:
            durum = "Notlar uyuşmuyor"
        elif all(n.kayit for n in notlar):
            durum = "Önceki doğrulama kaydı var"
        else:
            durum = "Doğrulama kaydı eksik"
        yollar = ", ".join(sorted(n.yol for n in notlar))
        gun = tarih.strftime("%d.%m.%Y") if tarih else "tarih incelenmeli"
        satir = f"{gun} | {durum} | {yollar}"
        sirali[grup].append((-en_iyi, -(tarih or dt.date.min).toordinal(), satir))
    print(f"Yerel aday grubu sayısı {len(gruplar)}")
    for i, ad in enumerate(GRUPLAR):
        if not sirali[i]:
            continue
        print(f"{ad} ({len(sirali[i])})")
        for _, _, satir in sorted(sirali[i])[:sinir]:
            print("  " + satir)
        if len(sirali[i]) > sinir:
            print(f"  Gösterilmeyen aday grubu sayısı {len(sirali[i]) - sinir}")
    print("Yönler notlardaki etiketlere dayanır. Bu taramada tam metin doğrulanmadı.")


def main() -> int:
    ap = argparse.ArgumentParser(description="Yalnız anonim emsal notlarını tara.")
    ap.add_argument("konu", nargs="?", default="", help="Birlikte aranacak genel terimler")
    ap.add_argument("--taraf", default="", help="Kendi tarafınızın rolü")
    ap.add_argument("--karsi-taraf", default="", help="Karşı tarafın rolü")
    ap.add_argument("--esas", default="", help="Yayımlanmış kararın esas numarası")
    ap.add_argument("--karar", default="", help="Yayımlanmış kararın karar numarası")
    ap.add_argument("--sinir", type=int, default=5, help="Her grup için gösterilecek en çok kayıt")
    args = ap.parse_args()
    sozcuk = set(sozcukler(args.konu))
    terimler = sorted(sozcuk - {"ve", "veya", "ile", "icin", "nedeniyle", "sebebiyle"})
    taraf, karsi = sade(args.taraf), sade(args.karsi_taraf)
    if not (terimler or args.esas or args.karar):
        ap.error("Konu veya yayımlanmış kararın numarasını belirtin.")
    if any(n and not NO.fullmatch(n) for n in (args.esas, args.karar)):
        ap.error("Numara yıl/sıra biçiminde olmalı.")
    if (taraf and taraf == karsi) or args.sinir < 1:
        ap.error("Roller farklı, sınır pozitif olmalı.")
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    try:
        d.guvenli_yol(KOK, klasor=True)
    except OSError:
        print("Emsal klasörü güvenle açılamadı.", file=sys.stderr)
        return 2
    if len(terimler) < len(sozcuk):
        print("Genel bağlayıcı sözcükler aramaya katılmadı.")
    gruplar, atlanan = ara(terimler, args.esas, args.karar)
    if atlanan:
        print(f"Kısmi tarama. Atlanan dosya veya klasör sayısı {len(atlanan)}.")
    rapor(gruplar, taraf, karsi, args.sinir)
    return int(bool(atlanan))


if __name__ == "__main__":
    raise SystemExit(main())

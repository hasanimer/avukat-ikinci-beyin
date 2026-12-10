#!/usr/bin/env python3
"""Oturum başı özeti.

Claude Code'un SessionStart kancası tarafından çalıştırılır (.claude/settings.json);
elle de çalıştırılabilir:

    python3 araclar/oturum_basi.py
    python3 araclar/oturum_basi.py --bugun 2026-03-10

Yalnızca okur: hiçbir dosyayı değiştirmez, ağa çıkmaz. Hata olursa sessizce
0 ile çıkar; oturumun açılmasını asla engellemez.
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

AZAMI_SATIR = 40  # bağlamı şişirmemek için


def ozet(bugun: dt.date) -> list[str]:
    import denetle as d

    kok = d.KOK
    satirlar: list[str] = []

    gecmis, yakin, ileri, dogrulanmamis = [], [], [], 0
    for s in d.tablo_satirlari(kok / "50-takip" / "sureler.md"):
        if s.get("Durum") != "acik":
            continue
        ad = f"{s.get('Dosya', '?')}: {s.get('İşlem', '?')}"
        if s.get("Doğrulama", "dogrulanmadi") == "dogrulanmadi":
            dogrulanmamis += 1
        son = d.tarih_bul(s.get("Son gün", ""))
        if son is None:
            continue
        kalan = (son - bugun).days
        if kalan < 0:
            gecmis.append(f"  - GEÇMİŞ ({son:%d.%m.%Y}): {ad}")
        elif kalan <= 3:
            yakin.append(f"  - {kalan} gün ({son:%d.%m.%Y}): {ad}")
        elif kalan <= 14:
            ileri.append(f"  - {kalan} gün ({son:%d.%m.%Y}): {ad}")

    if gecmis:
        satirlar += ["Son günü GEÇMİŞ açık süreler:"] + gecmis
    if yakin:
        satirlar += ["3 gün içinde dolacak süreler:"] + yakin
    if ileri:
        satirlar += ["14 gün içinde dolacak süreler:"] + ileri
    if dogrulanmamis:
        satirlar.append(f"Doğrulanmamış açık süre kaydı: {dogrulanmamis}")

    durusmalar = []
    for s in d.tablo_satirlari(kok / "50-takip" / "durusmalar.md"):
        if s.get("Durum") != "planli":
            continue
        t = d.tarih_bul(s.get("Tarih", ""))
        if t and 0 <= (t - bugun).days <= 7:
            durusmalar.append(
                f"  - {t:%d.%m.%Y} {s.get('Saat', '')}: {s.get('Dosya', '?')}, {s.get('İşlem', '')}"
            )
    if durusmalar:
        satirlar += ["7 gün içindeki duruşmalar:"] + durusmalar

    gelen = kok / "00-gelen"
    if gelen.is_dir():
        bekleyen = [p for p in gelen.iterdir() if p.name not in ("README.md", ".DS_Store")]
        if bekleyen:
            satirlar.append(f"Gelen klasöründe bekleyen öğe: {len(bekleyen)}")

    son_oturum = kok / "50-takip" / "son-oturum.md"
    if son_oturum.exists():
        kart: list[str] = []
        for satir in son_oturum.read_text(encoding="utf-8").splitlines():
            if satir.startswith("## "):
                if kart:
                    break
                kart.append(satir[3:].strip())
            elif kart and satir.strip():
                kart.append("  " + satir.strip())
        if kart:
            satirlar += ["Son oturum: " + kart[0]] + kart[1:8]

    durum = kok / ".sablon-durum.json"
    if durum.exists():
        import json

        try:
            v = json.loads(durum.read_text(encoding="utf-8"))
            if v.get("degisecek") and d_surum(v.get("kaynak", "")) > d_surum(v.get("kurulu", "")):
                satirlar.append(
                    f"Şablonun yeni sürümü var: {v.get('kurulu')} -> {v.get('kaynak')} "
                    f"({v.get('kontrol_tarihi')} tarihli kontrol). Uygulamak kullanıcının kararıdır: /guncelle"
                )
        except (ValueError, OSError):
            pass

    return satirlar


def d_surum(s: str) -> tuple[int, ...]:
    return tuple(int("".join(c for c in x if c.isdigit()) or 0) for x in str(s).split("."))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bugun")
    args, _ = ap.parse_known_args()
    try:
        bugun = dt.date.fromisoformat(args.bugun) if args.bugun else dt.date.today()
        satirlar = ozet(bugun)
    except Exception:  # kanca oturumu asla engellemez
        return 0
    if not satirlar:
        return 0
    print(f"[Avukat İkinci Beyni, {bugun:%d.%m.%Y}] Depo dosyalarından üretilen oturum başı özeti:")
    for s in satirlar[:AZAMI_SATIR]:
        print(s)
    if len(satirlar) > AZAMI_SATIR:
        print("  (devamı için: /sure-kontrol)")
    print("Bu özet bilgi amaçlıdır; kullanıcı sormadıkça yalnızca geçmiş ve 3 gün içindeki süreleri kısaca hatırlat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

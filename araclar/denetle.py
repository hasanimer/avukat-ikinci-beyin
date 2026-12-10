#!/usr/bin/env python3
"""Avukat İkinci Beyni denetim betiği.

Kullanım:
    python3 araclar/denetle.py            # depoyu denetle
    python3 araclar/denetle.py --bugun 2026-03-01   # süre kontrolünü verilen tarihe göre yap

Hata bulursa 1, yalnızca uyarı varsa 0 ile çıkar. Harici bağımlılığı yoktur.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent

# Müvekkil verisi bulunmaması gereken, herkese açık paylaşılabilen bölümler
ANONIM_BOLUMLER = ("30-bilgi", "40-sablonlar", "60-buro", "docs")
# Ön bilgi denetimi yapılmayan yerler (şablonlar yer tutucu içerir)
ONBILGI_HARIC = ("40-sablonlar", ".claude", "docs", "araclar", ".git", ".github")

ZORUNLU = {
    "dosya": ["dosya_no", "durum", "is_turu", "muvekkil", "acilis"],
    "emsal": ["mahkeme", "esas_no", "karar_no", "karar_tarihi", "kaynak", "dogrulama"],
    "mevzuat": ["kanun", "madde", "kaynak"],
    "konu": ["alan", "guncelleme"],
    "muvekkil": ["ad"],
    "gorusme": ["dosya_no", "tarih"],
    "durusma": ["dosya_no", "tarih"],
    "arastirma": ["dosya_no", "tarih"],
    "belge-ozeti": ["dosya_no", "belge"],
    "kapanis": ["dosya_no", "kapanis"],
}
GECERLI = {
    "durum": {"acik", "beklemede", "kapali"},
    "dogrulama": {"dogrulandi", "dogrulanmadi"},
    "gizlilik": {"standart", "hassas", "yerel"},
}

hatalar: list[str] = []
uyarilar: list[str] = []


def goreli(p: Path) -> str:
    return str(p.relative_to(KOK))


def md_dosyalari() -> list[Path]:
    return sorted(
        p for p in KOK.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts
    )


def onbilgi_oku(metin: str) -> dict[str, str] | None:
    """Basit YAML ön bilgisi okur: yalnızca tek satırlık anahtar: değer çiftleri."""
    if not metin.startswith("---\n"):
        return None
    son = metin.find("\n---", 4)
    if son == -1:
        return None
    alanlar: dict[str, str] = {}
    for satir in metin[4:son].splitlines():
        if ":" not in satir or satir.startswith((" ", "#", "-")):
            continue
        anahtar, _, deger = satir.partition(":")
        alanlar[anahtar.strip()] = deger.strip().strip('"').strip("'")
    return alanlar


def tc_gecerli(s: str) -> bool:
    """T.C. kimlik numarası sağlama denetimi."""
    if len(s) != 11 or not s.isdigit() or s[0] == "0":
        return False
    r = [int(c) for c in s]
    if ((sum(r[0:9:2]) * 7) - sum(r[1:8:2])) % 10 != r[9]:
        return False
    return sum(r[:10]) % 10 == r[10]


def onbilgi_denetle(p: Path, metin: str) -> None:
    yol = goreli(p)
    if yol.split("/")[0] in ONBILGI_HARIC or p.name in ("README.md", "AGENTS.md", "CLAUDE.md"):
        return
    alanlar = onbilgi_oku(metin)
    if alanlar is None:
        # Takip tabloları, dizin ve ana sayfa ön bilgisiz olabilir
        if yol.split("/")[0] in ("10-dosyalar", "20-muvekkiller") and p.parent.name not in (
            "belgeler",
            "taslaklar",
        ) and p.name not in ("kronoloji.md", "yapilacaklar.md"):
            uyarilar.append(f"{yol}: ön bilgi yok")
        return
    tur = alanlar.get("tur", "")
    if not tur:
        uyarilar.append(f"{yol}: 'tur' alanı yok")
        return
    for alan in ZORUNLU.get(tur, []):
        if not alanlar.get(alan):
            hatalar.append(f"{yol}: zorunlu alan boş veya eksik: {alan}")
    for alan, degerler in GECERLI.items():
        if alanlar.get(alan) and alanlar[alan] not in degerler:
            hatalar.append(
                f"{yol}: {alan} = '{alanlar[alan]}' geçersiz; beklenen: {', '.join(sorted(degerler))}"
            )
    if tur == "emsal" and alanlar.get("dogrulama") == "dogrulandi" and not alanlar.get(
        "dogrulama_tarihi"
    ):
        hatalar.append(f"{yol}: 'dogrulandi' ama dogrulama_tarihi boş")
    if tur == "emsal" and alanlar.get("dogrulama") == "dogrulanmadi":
        uyarilar.append(f"{yol}: doğrulanmamış emsal")


def gizlilik_denetle(p: Path, metin: str) -> None:
    yol = goreli(p)
    if yol.split("/")[0] not in ANONIM_BOLUMLER:
        return
    for m in re.finditer(r"(?<!\d)\d{11}(?!\d)", metin):
        if tc_gecerli(m.group()):
            hatalar.append(f"{yol}: geçerli bir T.C. kimlik numarası içeriyor (anonim bölüm)")
            break
    if re.search(r"(?<!\d)(?:\+90|0)\s?5\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?!\d)", metin):
        hatalar.append(f"{yol}: cep telefonu numarası içeriyor (anonim bölüm)")


def baglanti_denetle(dosyalar: list[Path], metinler: dict[Path, str]) -> None:
    adlar = {p.stem for p in dosyalar}
    for p in dosyalar:
        yol = goreli(p)
        if yol.split("/")[0] in ("40-sablonlar", ".claude", "docs") or p.name == "AGENTS.md":
            continue
        for m in re.finditer(r"\[\[([^\]|#]+)", metinler[p]):
            hedef = m.group(1).strip().split("/")[-1]
            if hedef and hedef not in adlar:
                uyarilar.append(f"{yol}: kopuk bağlantı [[{m.group(1).strip()}]]")


def dizin_denetle(dosyalar: list[Path], metinler: dict[Path, str]) -> None:
    dizin = KOK / "30-bilgi" / "dizin.md"
    if not dizin.exists():
        uyarilar.append("30-bilgi/dizin.md yok")
        return
    icerik = metinler.get(dizin, dizin.read_text(encoding="utf-8"))
    for p in dosyalar:
        yol = goreli(p)
        if yol.startswith(("30-bilgi/emsal/", "30-bilgi/mevzuat/", "30-bilgi/konular/")):
            if f"[[{p.stem}]]" not in icerik and f"[[{p.stem}|" not in icerik:
                uyarilar.append(f"{yol}: 30-bilgi/dizin.md içinde yok")


def tablo_satirlari(p: Path) -> list[dict[str, str]]:
    if not p.exists():
        return []
    satirlar = [s for s in p.read_text(encoding="utf-8").splitlines() if s.startswith("|")]
    if len(satirlar) < 3:
        return []
    basliklar = [h.strip() for h in satirlar[0].strip("|").split("|")]
    sonuc = []
    for s in satirlar[2:]:
        hucreler = [h.strip() for h in s.strip("|").split("|")]
        if len(hucreler) == len(basliklar):
            sonuc.append(dict(zip(basliklar, hucreler)))
    return sonuc


def tarih_bul(s: str) -> dt.date | None:
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", s)
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def sure_denetle(bugun: dt.date) -> None:
    for satir in tablo_satirlari(KOK / "50-takip" / "sureler.md"):
        if satir.get("Durum") != "acik":
            continue
        ad = f"{satir.get('Dosya', '?')} / {satir.get('İşlem', '?')}"
        if not satir.get("Dayanak") or satir["Dayanak"].startswith("["):
            uyarilar.append(f"süre: {ad}: dayanak yazılmamış")
        if satir.get("Doğrulama", "dogrulanmadi") == "dogrulanmadi":
            uyarilar.append(f"süre: {ad}: doğrulanmamış")
        son = tarih_bul(satir.get("Son gün", ""))
        if son is None:
            uyarilar.append(f"süre: {ad}: son gün hesaplanmamış")
        elif son < bugun:
            hatalar.append(f"süre: {ad}: son gün {son:%d.%m.%Y} GEÇMİŞ ve durum hâlâ 'acik'")
        elif (son - bugun).days <= 3:
            uyarilar.append(f"süre: {ad}: son gün {son:%d.%m.%Y} ({(son - bugun).days} gün kaldı)")
    for satir in tablo_satirlari(KOK / "50-takip" / "durusmalar.md"):
        if satir.get("Durum") != "planli":
            continue
        t = tarih_bul(satir.get("Tarih", ""))
        if t and t < bugun:
            uyarilar.append(
                f"duruşma: {satir.get('Dosya', '?')}: {t:%d.%m.%Y} geçmiş ama durum 'planli'"
            )


def main() -> int:
    ap = argparse.ArgumentParser(description="Avukat İkinci Beyni denetimi")
    ap.add_argument("--bugun", help="Süre kontrolü için tarih (YYYY-AA-GG); varsayılan bugün")
    args = ap.parse_args()
    bugun = dt.date.fromisoformat(args.bugun) if args.bugun else dt.date.today()

    dosyalar = md_dosyalari()
    metinler = {p: p.read_text(encoding="utf-8") for p in dosyalar}
    for p in dosyalar:
        onbilgi_denetle(p, metinler[p])
        gizlilik_denetle(p, metinler[p])
    baglanti_denetle(dosyalar, metinler)
    dizin_denetle(dosyalar, metinler)
    sure_denetle(bugun)

    print(f"{len(dosyalar)} not denetlendi ({bugun:%d.%m.%Y}).")
    if uyarilar:
        print(f"\nUYARILAR ({len(uyarilar)})")
        for u in uyarilar:
            print(f"  - {u}")
    if hatalar:
        print(f"\nHATALAR ({len(hatalar)})")
        for h in hatalar:
            print(f"  - {h}")
        return 1
    print("\nHata yok.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

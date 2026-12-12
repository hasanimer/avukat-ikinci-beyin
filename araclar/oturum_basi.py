#!/usr/bin/env python3
"""Oturum başı özeti.

Claude Code'un SessionStart kancası tarafından çalıştırılır (.claude/settings.json);
elle de çalıştırılabilir:

    python3 araclar/oturum_basi.py
    python3 araclar/oturum_basi.py --bugun 2026-03-10

Yalnızca okur: hiçbir dosyayı değiştirmez (.pyc de yazmaz), ağa çıkmaz, başka
program çalıştırmaz. Tablo ve tarih ayrıştırmasını araclar/denetle.py içinden alır.

Çıktı sırası: önce asla kırpılmayan satırlar (okunamayan tablo satırı uyarıları,
günü geçmiş ve 3 gün içindeki süreler, son günü okunamayan süreler, 7 gün içindeki
duruşmalar), sonra sayaçlar ve son oturum kartı, en sonda 14 günlük liste. Yalnızca
14 günlük liste AZAMI_SATIR sınırına göre kısaltılır; her satır AZAMI_UZUNLUK
karakterde kırpılır. '(örnek)' işaretli şablon satırları sayılmaz.

Her bölüm ayrı korunur: bir dosya okunamazsa o bölüm için "okunamadı" satırı basılır,
öbür bölümler yine görünür. Çıkış kodu her durumda 0'dır; oturumun açılmasını
asla engellemez.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # denetle içe aktarılırken __pycache__ oluşmasın
sys.path.insert(0, str(Path(__file__).resolve().parent))

AZAMI_SATIR = 40  # bağlamı şişirmemek için; önemli satırlar bu sınıra takılmaz
AZAMI_UZUNLUK = 200


class Ozet:
    def __init__(self) -> None:
        self.uyari: list[str] = []  # en üstte, asla düşmez
        self.onemli: list[str] = []  # asla düşmez
        self.diger: list[str] = []
        self.ileri: list[str] = []  # 14 günlük liste; yalnızca bu kısaltılır


def _ad(s: dict[str, str]) -> str:
    return f"{s.get('Dosya', '?')}: {s.get('İşlem', '?')}"


def sureler(d, bugun: dt.date, o: Ozet) -> None:
    t = d.tablo_oku(d.KOK / "50-takip" / "sureler.md")
    if t.okunamayan:
        nolar = ", ".join(str(no) for no, _ in t.okunamayan[:10])
        o.uyari.append(
            f"UYARI: 50-takip/sureler.md içinde okunamayan satır var (satır {nolar}). "
            "Bu satırlardaki süreler aşağıda YOKTUR; tabloyu açıp düzeltin (hücre sayısı başlıkla tutmuyor)."
        )
    eksik = d.eksik_sutunlar(t, d.SURE_SUTUNLARI)
    if eksik:
        o.uyari.append(
            f"UYARI: 50-takip/sureler.md başlığında beklenen sütun yok ({', '.join(eksik)}); süreleri elle kontrol edin."
        )
    gecmis, yakin, okunmayan = [], [], []
    dogrulanmamis = hesapsiz = 0
    for s in t.satirlar:
        if d.ornek_mi(s):
            continue
        durum, tanimli = d.durum_coz(s.get("Durum", ""), d.SURE_DURUMLARI)
        if tanimli and durum != "acik":
            continue
        ad = _ad(s)
        if not tanimli:  # gözden kaçmasın diye açık sayılır
            ad += f" [tanımsız durum: '{s.get('Durum', '')}']"
        onayli = d.dogrulanmis(s.get("Doğrulama", ""))
        if not onayli:
            dogrulanmamis += 1
        ham = s.get("Son gün", "")
        son = d.tarih_bul(ham)
        if son is None:
            if d.hucre_bos(ham):
                hesapsiz += 1
                if not tanimli:
                    okunmayan.append(f"  - son gün yok: {ad}")
            else:
                okunmayan.append(f"  - '{ham}': {ad}")
            continue
        kalan = (son - bugun).days
        ek = "" if onayli else " (doğrulanmamış aday)"
        if kalan < 0:
            gecmis.append(f"  - GEÇMİŞ ({son:%d.%m.%Y}): {ad}{ek}")
        elif kalan <= 3:
            yakin.append(f"  - {kalan} gün ({son:%d.%m.%Y}): {ad}{ek}")
        elif kalan <= 14:
            o.ileri.append(f"  - {kalan} gün ({son:%d.%m.%Y}): {ad}{ek}")
        elif not tanimli:
            okunmayan.append(f"  - {son:%d.%m.%Y}: {ad}")
    if gecmis:
        o.onemli += ["Son günü GEÇMİŞ açık süreler:"] + gecmis
    if yakin:
        o.onemli += ["3 gün içinde dolacak süreler:"] + yakin
    if okunmayan:
        o.onemli += ["Son günü ya da durumu okunamayan süreler (tabloyu düzeltin):"] + okunmayan
    if dogrulanmamis:
        o.diger.append(f"Doğrulanmamış açık süre kaydı: {dogrulanmamis}")
    if hesapsiz:
        o.diger.append(f"Son günü hesaplanmamış (teyit bekleyen) açık süre: {hesapsiz}")


def durusmalar(d, bugun: dt.date, o: Ozet) -> None:
    t = d.tablo_oku(d.KOK / "50-takip" / "durusmalar.md")
    if t.okunamayan:
        nolar = ", ".join(str(no) for no, _ in t.okunamayan[:10])
        o.uyari.append(
            f"UYARI: 50-takip/durusmalar.md içinde okunamayan satır var (satır {nolar}). "
            "Bu satırlardaki duruşmalar aşağıda YOKTUR; tabloyu açıp düzeltin."
        )
    eksik = d.eksik_sutunlar(t, d.DURUSMA_SUTUNLARI)
    if eksik:
        o.uyari.append(
            f"UYARI: 50-takip/durusmalar.md başlığında beklenen sütun yok ({', '.join(eksik)}); duruşmaları elle kontrol edin."
        )
    yakin = []
    for s in t.satirlar:
        if d.ornek_mi(s):
            continue
        durum, tanimli = d.durum_coz(s.get("Durum", ""), d.DURUSMA_DURUMLARI)
        if tanimli and durum != "planli":
            continue
        ek = "" if tanimli else f" [tanımsız durum: '{s.get('Durum', '')}']"
        ham = s.get("Tarih", "")
        gun = d.tarih_bul(ham)
        if gun is None:
            if not d.hucre_bos(ham) or not tanimli:
                yakin.append(f"  - tarihi okunamadı ('{ham}'): {s.get('Dosya', '?')}, {s.get('İşlem', '')}{ek}")
        elif 0 <= (gun - bugun).days <= 7:
            yakin.append(
                f"  - {gun:%d.%m.%Y} {s.get('Saat', '')}: {s.get('Dosya', '?')}, {s.get('İşlem', '')}{ek}"
            )
    if yakin:
        o.onemli += ["7 gün içindeki duruşmalar:"] + yakin


def gelen(d, bugun: dt.date, o: Ozet) -> None:
    klasor = d.KOK / "00-gelen"
    try:
        girdiler = list(d.guvenli_yol(klasor, klasor=True).iterdir())
    except FileNotFoundError:
        return
    bekleyen = [p for p in girdiler if p.name not in ("README.md", ".DS_Store", ".gitkeep")]
    if bekleyen:
        o.diger.append(f"Gelen klasöründe bekleyen öğe: {len(bekleyen)}")


def son_oturum(d, bugun: dt.date, o: Ozet) -> None:
    p = d.KOK / "50-takip" / "son-oturum.md"
    try:
        satirlar = d.guvenli_yol(p).read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return
    kart: list[str] = []
    for satir in satirlar:
        if satir.startswith("## "):
            if kart:
                break
            kart.append(satir[3:].strip())
        elif kart and satir.strip():
            kart.append("  " + satir.strip())
    if kart:
        o.diger += ["Son oturum: " + kart[0]] + kart[1:8]


def d_surum(s: object) -> tuple[int, ...]:
    return tuple(int("".join(c for c in x if c.isdigit()) or 0) for x in str(s).split("."))


def surum(d, bugun: dt.date, o: Ozet) -> None:
    p = d.KOK / ".sablon-durum.json"
    try:
        metin = d.guvenli_yol(p).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return
    import json

    v = json.loads(metin)
    if not isinstance(v, dict):
        raise ValueError("beklenmeyen yapı")
    if v.get("degisecek") and d_surum(v.get("kaynak", "")) > d_surum(v.get("kurulu", "")):
        o.diger.append(
            f"Şablonun yeni sürümü var: {v.get('kurulu')} -> {v.get('kaynak')} "
            f"({v.get('kontrol_tarihi')} tarihli kontrol). Uygulamak kullanıcının kararıdır: /guncelle"
        )


BOLUMLER = (
    (sureler, "50-takip/sureler.md", "süreleri elle kontrol edin"),
    (durusmalar, "50-takip/durusmalar.md", "duruşmaları elle kontrol edin"),
    (gelen, "00-gelen", ""),
    (son_oturum, "50-takip/son-oturum.md", ""),
    (surum, ".sablon-durum.json", ""),
)


def ozet(bugun: dt.date) -> list[str]:
    """Özet satırlarını öncelik sırasıyla döndürür; hiçbir bölümün hatası öbürünü susturmaz."""
    o = Ozet()
    try:
        import denetle as d
    except Exception:
        return [
            "UYARI: oturum başı özeti üretilemedi (araclar/denetle.py yüklenemedi); "
            "süreleri ve duruşmaları elle kontrol edin: 50-takip/sureler.md, 50-takip/durusmalar.md"
        ]
    for islev, dosya, oneri in BOLUMLER:
        try:
            islev(d, bugun, o)
        except Exception as e:  # tek bozuk dosya özeti susturmasın
            ileti = f"UYARI: {dosya} okunamadı ({e.__class__.__name__})"
            if oneri:
                o.uyari.append(f"{ileti}; {oneri}.")
            else:
                o.diger.append(ileti + ".")
    satirlar = o.uyari + o.onemli + o.diger
    if o.ileri:
        kalan = AZAMI_SATIR - len(satirlar) - 1
        if kalan >= len(o.ileri):
            satirlar += ["14 gün içinde dolacak süreler:"] + o.ileri
        elif kalan >= 2:
            gosterilen = o.ileri[: kalan - 1]
            satirlar += ["14 gün içinde dolacak süreler:"] + gosterilen
            satirlar.append(f"  (… {len(o.ileri) - len(gosterilen)} süre daha; tümü için: /sure-kontrol)")
        else:
            satirlar.append(f"14 gün içinde dolacak {len(o.ileri)} süre daha var; liste için: /sure-kontrol")
    return [kirp(s) for s in satirlar]


def kirp(s: str) -> str:
    s = s.replace("\r", " ").replace("\n", " ")
    return s if len(s) <= AZAMI_UZUNLUK else s[: AZAMI_UZUNLUK - 1] + "…"


def bugun_coz(argv: list[str]) -> tuple[dt.date, str]:
    """'--bugun YYYY-AA-GG' değerini okur; eksik ya da bozuksa bugünü kullanır ve uyarı döndürür."""
    deger = None
    for i, a in enumerate(argv):
        if a == "--bugun":
            deger = argv[i + 1] if i + 1 < len(argv) else ""
        elif a.startswith("--bugun="):
            deger = a.split("=", 1)[1]
    if deger is None:
        return dt.date.today(), ""
    try:
        return dt.date.fromisoformat(deger), ""
    except ValueError:
        return dt.date.today(), "UYARI: --bugun değeri okunamadı (YYYY-AA-GG olmalı); bugünün tarihi kullanıldı."


def main() -> int:
    try:
        for akis in (sys.stdout, sys.stderr):
            try:
                akis.reconfigure(errors="replace")  # dar kodlamalı uçbirimde çökmesin
            except (AttributeError, ValueError):
                pass
        bugun, uyari = bugun_coz(sys.argv[1:])
        satirlar = ozet(bugun)
        if uyari:
            satirlar.insert(0, uyari)
        if not satirlar:
            return 0
        print(f"[Avukat İkinci Beyni, {bugun:%d.%m.%Y}] Depo dosyalarından üretilen oturum başı özeti:")
        for s in satirlar:
            print(s)
        print("Bu özet bilgi amaçlıdır; kullanıcı sormadıkça yalnızca uyarıları, geçmiş ve 3 gün içindeki süreleri kısaca hatırlat.")
    except Exception:  # kanca oturumu asla engellemez
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

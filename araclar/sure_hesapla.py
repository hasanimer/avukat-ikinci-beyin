#!/usr/bin/env python3
"""Verilen başlangıç ve uzunluktan doğrulanmamış aday son günü hesaplar.

    python3 araclar/sure_hesapla.py 30.12.2026 2 gün
    python3 araclar/sure_hesapla.py --tablo
    python3 araclar/sure_hesapla.py --kaydet 21

Kendiliğinden uzatma yapmaz. --ilk-is-gunu yalnızca ilgili kural uygulanıyorsa
kullanılır. --kaydet dışında salt okunurdur. Ağa çıkmaz.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle  # noqa: E402

TATILLER = denetle.KOK / "docs/resmi-tatiller.md"
SURELER = denetle.KOK / "50-takip/sureler.md"
BIR_GUN = dt.timedelta(days=1)
UYARI = ("Aday hesabıdır. Başlangıcı, süreyi, son saati, adli tatili ve özel kuralları "
         "avukat teyit etmelidir. Tatil kaynağı: docs/resmi-tatiller.md")


class Tatiller(NamedTuple):
    tam: set[dt.date]
    yarim: set[dt.date]


class Aday(NamedTuple):
    son: str
    dogrulama: str
    aciklama: str


def tatilleri_oku() -> dict[int, Tatiller]:
    tablo = denetle.tablo_oku(TATILLER, tek_tablo=True)
    baslik = ["Yıl", "Sabit tam günler", "Sabit yarım gün", "Ramazan", "Kurban", "Kaynak", "Kontrol"]
    if tablo.basliklar != baslik or not tablo.satirlar or tablo.okunamayan:
        raise ValueError("Tatil tablosu eksik veya bozuk.")
    yillar = {}
    for s in tablo.satirlar:
        try:
            yil = int(s["Yıl"])
            if (yil in yillar or not re.fullmatch(r"[0-9]{4}", s["Yıl"])
                    or not re.fullmatch(r"\[.+\]\(https://[^ )]+\)", s["Kaynak"])
                    or not denetle.tam_tarih(s["Kontrol"])):
                raise ValueError
            tam, yarim = set(), set()
            for alan, adet in (("Sabit tam günler", 7), ("Sabit yarım gün", 1), ("Ramazan", 4), ("Kurban", 5)):
                gunler = [dt.datetime.strptime(f"{g}.{yil}", "%d.%m.%Y").date() for g in s[alan].split()]
                if len(gunler) != adet or len(set(gunler)) != adet:
                    raise ValueError
                if alan == "Sabit tam günler":
                    tam.update(gunler)
                else:
                    # Bayram dizileri arifeyle başlar. Eksik gün tatil dışı sayılmasın.
                    if any(b - a != BIR_GUN for a, b in zip(gunler, gunler[1:])):
                        raise ValueError
                    yarim.add(gunler[0])
                    tam.update(gunler[1:])
            yillar[yil] = Tatiller(tam, yarim - tam)
        except (KeyError, ValueError):
            raise ValueError(f"Tatil tablosunda eksik veya geçersiz veri (satır {s['_satir']}).") from None
    return yillar


def sure_ekle(baslangic: dt.date, sure: str) -> dt.date:
    """Başlangıç günü sayılmaz. Ay ve yılda karşılık gelen gün yoksa ay sonu alınır."""
    m = re.fullmatch(r"([1-9][0-9]{0,6})\s+(gun|hafta|ay|yil)", denetle.sade(sure))
    if not m:
        raise ValueError("Süreyi pozitif tam sayı ve gün, hafta, ay veya yıl olarak yazın.")
    sayi, birim = int(m[1]), m[2]
    try:
        if birim in ("gun", "hafta"):
            return baslangic + dt.timedelta(days=sayi * (7 if birim == "hafta" else 1))
        yil, ay = divmod(baslangic.month - 1 + sayi * (12 if birim == "yil" else 1), 12)
        yil += baslangic.year
        ay += 1
        return dt.date(yil, ay, min(baslangic.day, calendar.monthrange(yil, ay)[1]))
    except (OverflowError, ValueError):
        raise ValueError("Süre, desteklenen tarih aralığını aşıyor.") from None


def hesapla(baslangic: dt.date, sure: str, yillar: dict[int, Tatiller], ilk_is_gunu: bool) -> Aday:
    ham = gun = sure_ekle(baslangic, sure)
    ilk_nedenler = []
    while True:
        if gun.year not in yillar:
            raise ValueError(f"Takvim hesabı {ham:%d.%m.%Y}. {gun.year} tatil verisi yok, "
                             "tatil etkisi kontrol edilmedi. Kayıt yapılmadı.")
        tatil = yillar[gun.year]
        nedenler = []
        if gun.weekday() >= 5:
            nedenler.append("hafta sonu")
        if gun in tatil.tam:
            nedenler.append("resmî tatil")
        if gun == ham:
            ilk_nedenler = nedenler
            if gun in tatil.yarim and gun.weekday() >= 5:
                ilk_nedenler.append("yarım gün tatil")
        if not nedenler:
            break
        gun += BIR_GUN

    secilen = gun if ilk_is_gunu else ham
    notlar = ["aday"]
    aciklama = ""
    if gun != ham:
        neden = ", ".join(ilk_nedenler)
        notlar.append("ilk iş gününe taşındı" if ilk_is_gunu else neden)
        aciklama = (f"Takvim hesabı {ham:%d.%m.%Y} ({neden}). "
                    f"İlk iş günü kuralı uygulanıyorsa aday {gun:%d.%m.%Y}.")
    if gun in tatil.yarim:
        if secilen == gun:
            notlar.append("yarım gün, saat 13.00'ten itibaren tatil")
        else:
            aciklama += " İlk iş günü yarım gündür."
    if any((7, 20) <= (g.month, g.day) <= (8, 31) for g in (ham, gun)):
        notlar.append("adli tatil etkisini kontrol edin")
    yontem = "başlangıç + süre"
    if secilen != ham:
        yontem += f", {ham:%d.%m.%Y} sonrası ilk iş günü"
    return Aday(f"{secilen:%d.%m.%Y} ({', '.join(notlar)})",
                f"dogrulanmadi (hesap: sure_hesapla.py, {yontem})", aciklama)


def goster(aday: Aday) -> None:
    if aday.aciklama:
        print(aday.aciklama)
    print(f"Son gün: {aday.son}\nDoğrulama: {aday.dogrulama}")


def kaydet(eski: bytes, baslik: list[str], satir: dict[str, str], aday: Aday) -> None:
    """Yalnızca seçilen iki hücreyi değiştir. Satır sonlarını ve diğer hücreleri koru."""
    satirlar = eski.decode("utf-8").splitlines(keepends=True)
    i = int(satir["_satir"]) - 1
    metin = satirlar[i]
    # Hücre içeriklerini olduğu gibi eşleştir. \| ve [[hedef|ad]] içindeki çizgileri bölme.
    desen = r"\|".join(r"([ \t]*" + re.escape(satir[b]) + r"[ \t]*)" for b in baslik)
    eslesme = re.fullmatch(r"\s*\|" + desen + r"\|\s*", metin)
    if not eslesme:
        raise ValueError("Satırın ayraçları güvenle belirlenemedi. Hücreleri elle güncelleyin.")
    yeni = {"Son gün": aday.son, "Doğrulama": aday.dogrulama}
    for alan in sorted(yeni, key=baslik.index, reverse=True):
        bas, son = eslesme.span(1 + baslik.index(alan))
        metin = metin[:bas] + f" {yeni[alan]} " + metin[son:]
    satirlar[i] = metin
    hedef = denetle.guvenli_yol(SURELER)
    gecici = None
    try:
        with tempfile.NamedTemporaryFile(dir=hedef.parent, suffix=".tmp", delete=False) as f:
            gecici = Path(f.name)
            f.write("".join(satirlar).encode("utf-8"))
        if denetle.guvenli_yol(hedef).read_bytes() != eski:
            raise ValueError("Tablo bu sırada değişti. Yeniden kontrol edin.")
        os.chmod(gecici, stat.S_IMODE(hedef.stat().st_mode))
        os.replace(gecici, hedef)
    finally:
        if gecici is not None:
            gecici.unlink(missing_ok=True)


def tablodan(yillar: dict[int, Tatiller], secim: int | None, ilk_is_gunu: bool) -> int:
    eski = denetle.guvenli_yol(SURELER).read_bytes()
    t = denetle.tablo_coz(eski.decode("utf-8-sig"), tek_tablo=True)
    gerekli = (*denetle.SURE_SUTUNLARI, "Başlangıç", "Süre")
    if set(t.basliklar) != set(gerekli) or len(t.basliklar) != len(gerekli):
        raise ValueError("Süre tablosunun sekiz sütun başlığını kontrol edin.")
    for no, _ in t.okunamayan:
        print(f"UYARI: Satır {no} okunamadı. Hücre sayısını kontrol edin.", file=sys.stderr)
    if t.okunamayan and secim is not None:
        raise ValueError("Tabloda okunamayan satır var. Kayıt yapılmadı.")
    sorun = bool(t.okunamayan)
    sayi = 0
    for s in t.satirlar:
        no = int(s["_satir"])
        if (secim is not None and no != secim) or denetle.ornek_mi(s):
            continue
        durum, gecerli = denetle.durum_coz(s.get("Durum", ""), denetle.SURE_DURUMLARI)
        if not gecerli:
            print(f"UYARI: Satır {no} için durum tanımsız.", file=sys.stderr)
            sorun = True
            continue
        if durum != "acik" or s.get("Son gün") not in ("", "[hesaplanacak]"):
            continue
        try:
            if denetle.sade(s.get("Doğrulama", "")) != "dogrulanmadi":
                raise ValueError("Yalnızca Doğrulama hücresi tek başına dogrulanmadi olan kayıt işlenebilir.")
            if not re.fullmatch(r"[0-9]{4}-[0-9]{3}", denetle.sade(s.get("Dosya", ""))):
                raise ValueError("Dosya numarasını kontrol edin.")
            if denetle.hucre_bos(s.get("Dayanak", "")) or denetle.hucre_bos(s.get("İşlem", "")):
                raise ValueError("Dayanak veya işlem eksik.")
            olay = denetle.sade(s["Başlangıç"])
            tarihler = list(denetle._TARIH.finditer(olay))
            if (denetle.hucre_bos(olay) or "teyit edilecek" in olay or "?" in olay
                    or len(tarihler) != 1 or not (baslangic := denetle.tam_tarih(tarihler[0].group()))):
                raise ValueError("Başlangıç için tek bir geçerli tarih gerekli.")
            aday = hesapla(baslangic, s.get("Süre", ""), yillar, ilk_is_gunu)
        except ValueError as e:
            print(f"UYARI: Satır {no} hesaplanamadı. {e}", file=sys.stderr)
            sorun = True
            continue
        print(f"Satır {no}")
        goster(aday)
        sayi += 1
        if secim is not None:
            kaydet(eski, t.basliklar, s, aday)
            print("Aday son gün ve yöntem kaydedildi. Süre doğrulanmadı ve açık kaldı.")
    if not sayi and not sorun:
        if secim is not None:
            raise ValueError("Satır bulunamadı, örnek, kapalı veya son günü dolu. Kayıt yapılmadı.")
        print("Hesaplanacak açık süre yok.")
    return int(sorun)


def main() -> int:
    ap = argparse.ArgumentParser(description="Aday son günü ve tatil uyarılarını gösterir.", allow_abbrev=False)
    kip = ap.add_mutually_exclusive_group()
    kip.add_argument("--tablo", action="store_true", help="Son günü boş açık süreleri yazmadan hesapla")
    kip.add_argument("--kaydet", type=int, metavar="SATIR", help="Seçilen uygun satırın boş son gününü doldur")
    ap.add_argument("--ilk-is-gunu", action="store_true", help="Tam tatili veya hafta sonunu izleyen iş gününü seç")
    ap.add_argument("tarih", nargs="?", help="Başlangıç tarihi (GG.AA.YYYY veya YYYY-AA-GG)")
    ap.add_argument("sayi", nargs="?", help="Pozitif tam sayı")
    ap.add_argument("birim", nargs="?", help="gün, hafta, ay veya yıl")
    a = ap.parse_args()
    tablo = a.tablo or a.kaydet is not None
    if tablo and a.tarih is not None:
        ap.error("Tablo kipinde tarih ve süre tablodan okunur.")
    if not tablo and (not a.birim or not (baslangic := denetle.tam_tarih(a.tarih))):
        ap.error("Geçerli bir başlangıç tarihi, sayı ve birim verin.")
    try:
        yillar = tatilleri_oku()
        print(UYARI)
        if tablo:
            return tablodan(yillar, a.kaydet, a.ilk_is_gunu)
        goster(hesapla(baslangic, f"{a.sayi} {a.birim}", yillar, a.ilk_is_gunu))
        return 0
    except (OSError, UnicodeError):
        print("HATA: Tatil veya süre tablosuna erişilemedi. Dosyaları ve izinleri kontrol edin.", file=sys.stderr)
    except ValueError as e:
        print(f"HATA: {e}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

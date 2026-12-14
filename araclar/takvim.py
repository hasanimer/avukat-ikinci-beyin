#!/usr/bin/env python3
"""Açık süreleri ve planlı duruşmaları yerel bir iCalendar dosyasına aktarır.

    python3 araclar/takvim.py
    python3 araclar/takvim.py --cikti 50-takip/yeni.ics

Yalnızca tablodaki son günü okur. Hesap yapmaz, kayıt değiştirmez, ağa çıkmaz.
Tablo okunamazsa dosya üretmez. Sorunlu satır varsa geçerli kayıtları aktarır,
uyarıları satır numarasıyla bildirir ve 1 döndürür.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
import uuid
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle  # noqa: E402

TAKIP = denetle.KOK / "50-takip"
VARSAYILAN = "50-takip/takvim.ics"


class Etkinlik(NamedTuple):
    dosya: str
    baslangic: dt.date | dt.datetime  # süre için gün, duruşma için UTC anı
    aday: bool


def tarih_oku(hucre: str, sure: bool) -> dt.date | None:
    """Geçersiz bir günün yerine açıklamadaki başka bir tarihi alma."""
    metin = hucre.strip("`").strip()
    eslesme = denetle._TARIH.match(metin)
    if not eslesme:
        return None
    ek = metin[eslesme.end():].strip()
    if ek and (not sure or not re.fullmatch(r"\(.*\)", ek) or denetle._TARIH.search(ek)):
        return None
    return denetle.tam_tarih(eslesme.group())


def durusma_ani(gun: dt.date, hucre: str) -> dt.datetime | None:
    saat = re.fullmatch(r"([01]?[0-9]|2[0-3])[.:]([0-5][0-9])", hucre.strip("`").strip())
    if not saat:
        return None
    try:
        bolge = ZoneInfo("Europe/Istanbul")
    except ZoneInfoNotFoundError:
        # Bazı Windows kurulumlarında saat dilimi veri tabanı yoktur.
        if gun.year < 2017:
            return None
        bolge = dt.timezone(dt.timedelta(hours=3))
    yerel = dt.datetime.combine(gun, dt.time(int(saat[1]), int(saat[2])), tzinfo=bolge)
    if yerel.utcoffset() != yerel.replace(fold=1).utcoffset():
        return None  # Saat değişiminde iki kez yaşanan veya atlanan saat.
    try:
        return yerel.astimezone(dt.timezone.utc)
    except OverflowError:
        return None


def kayitlari_oku(ad: str, uyarilar: list[str]) -> list[Etkinlik]:
    sure = ad == "sureler.md"
    sutunlar = denetle.SURE_SUTUNLARI if sure else (*denetle.DURUSMA_SUTUNLARI, "Saat")
    durumlar = denetle.SURE_DURUMLARI if sure else denetle.DURUSMA_DURUMLARI
    tablo = denetle.tablo_oku(TAKIP / ad, tek_tablo=True)
    if (not tablo.basliklar or denetle.eksik_sutunlar(tablo, sutunlar)
            or len(set(tablo.basliklar)) != len(tablo.basliklar)):
        raise ValueError("Tablo bulunamadı veya sütun başlıkları hatalı.")
    for no, _ in tablo.okunamayan:
        uyarilar.append(f"{ad} satır {no} atlandı. Hücre sayısı başlıkla uyuşmuyor.")
    sonuc = []
    for satir in tablo.satirlar:
        if denetle.ornek_mi(satir):
            continue
        yer = f"{ad} satır {satir['_satir']}"
        durum, tanimli = denetle.durum_coz(satir.get("Durum", ""), durumlar)
        if not tanimli:
            uyarilar.append(f"{yer} atlandı. Durum tanımsız.")
            continue
        if durum != ("acik" if sure else "planli"):
            continue
        dosya = satir.get("Dosya", "").strip("`").strip()
        if not re.fullmatch(r"[0-9]{4}-[0-9]{3}", dosya):
            uyarilar.append(f"{yer} atlandı. Dosya numarası YYYY-NNN biçiminde olmalı.")
            continue
        alan = "Son gün" if sure else "Tarih"
        gun = tarih_oku(satir.get(alan, ""), sure)
        if gun is None or (sure and gun == dt.date.max):
            uyarilar.append(f"{yer} atlandı. {alan} hücresinde tek bir geçerli tarih olmalı.")
            continue
        if sure:
            onay = denetle.sade(satir.get("Doğrulama", ""))
            if not re.fullmatch(r"dogrulan(?:di|madi)(?:\s*\(.*\))?", onay):
                uyarilar.append(f"{yer} aday olarak aktarıldı. Doğrulama hücresini kontrol edin.")
                onay = "dogrulanmadi"
            sonuc.append(Etkinlik(dosya, gun, not denetle.dogrulanmis(onay)))
        else:
            an = durusma_ani(gun, satir.get("Saat", ""))
            if an is None:
                uyarilar.append(f"{yer} atlandı. Duruşma saatini ve Türkiye saat dilimini kontrol edin.")
                continue
            sonuc.append(Etkinlik(dosya, an, False))
    return sonuc


def icalendar(kayitlar: list[Etkinlik]) -> bytes:
    """Tüm satırlar sabit metin ve doğrulanmış kısa alanlarla 75 baytın altında kalır."""
    satirlar = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Avukat Ikinci Beyni//Takvim//TR"]
    damga = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    tekrarlar = Counter()
    for dosya, baslangic, aday in kayitlar:
        # Aynı dosyanın aynı andaki iki kaydını ayır. Onay ve serbest metin UID'yi etkilemez.
        anahtar = f"avukat-ikinci-beyin/{dosya}/{baslangic.isoformat()}"
        tekrarlar[anahtar] += 1
        kimlik = uuid.uuid5(uuid.NAMESPACE_URL, f"{anahtar}/{tekrarlar[anahtar]}")
        satirlar.extend(["BEGIN:VEVENT", f"UID:{kimlik}", f"DTSTAMP:{damga}", "CLASS:PRIVATE"])
        if isinstance(baslangic, dt.datetime):
            zaman = baslangic.replace(tzinfo=None).isoformat().replace("-", "").replace(":", "")
            satirlar.extend([f"DTSTART:{zaman}Z", f"SUMMARY:Duruşma {dosya}"])
        else:
            son = baslangic + dt.timedelta(days=1)  # iCalendar'da bitiş günü etkinliğe dâhil değildir.
            satirlar.extend([
                "DTSTART;VALUE=DATE:" + baslangic.isoformat().replace("-", ""),
                "DTEND;VALUE=DATE:" + son.isoformat().replace("-", ""),
                "TRANSP:TRANSPARENT",
                f"SUMMARY:{'ADAY son gün' if aday else 'Son gün'} {dosya}",
            ])
            if aday:
                satirlar.append("STATUS:TENTATIVE")
        satirlar.append("END:VEVENT")
    satirlar.append("END:VCALENDAR")
    return ("\r\n".join(satirlar) + "\r\n").encode("utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Açık süre ve planlı duruşmalar için yerel takvim dosyası oluşturur.")
    ap.add_argument("--cikti", default=VARSAYILAN,
                    help=f"Kasa kökünde veya 50-takip içinde yeni .ics dosyası (varsayılan {VARSAYILAN})")
    hedef = denetle.KOK / ap.parse_args().cikti
    if (hedef.parent not in (denetle.KOK, TAKIP) or hedef.suffix != ".ics"
            or ":" in hedef.name or denetle.atlanan_ad(hedef.name) or denetle.anahtar_adi_mi(hedef.name, False)):
        ap.error("Kasa kökünde veya 50-takip içinde yeni bir .ics dosyası belirtin.")
    kayitlar = []
    uyarilar = []
    for ad in ("sureler.md", "durusmalar.md"):
        try:
            kayitlar.extend(kayitlari_oku(ad, uyarilar))
        except (OSError, ValueError):
            print(f"HATA: {ad} veya başlıkları okunamadı. Takvim oluşturulmadı.", file=sys.stderr)
            return 1
    for uyari in uyarilar:
        print(f"UYARI: {uyari}", file=sys.stderr)
    if not kayitlar:
        print("Aktarılabilir kayıt yok. Takvim oluşturulmadı.")
        return int(bool(uyarilar))
    veri = icalendar(kayitlar)
    try:
        denetle.guvenli_yol(hedef.parent, klasor=True)
        with open(hedef, "xb", opener=lambda yol, kip: os.open(yol, kip, 0o600)) as f:
            f.write(veri)
    except FileExistsError:
        print("HATA: Dosya zaten var. Üzerine yazılmadı. --cikti ile yeni bir ad verin.", file=sys.stderr)
        return 1
    except OSError:
        print("HATA: Takvim yazılamadı. Çıktı dosyasını ve klasör izinlerini kontrol edin.", file=sys.stderr)
        return 1
    if hedef == denetle.KOK / VARSAYILAN:
        print(f"Takvim dosyası: {VARSAYILAN}")
    print(f"{len(kayitlar)} etkinlik yazıldı. Aday son gün sayısı: {sum(k.aday for k in kayitlar)}.")
    return int(bool(uyarilar))


if __name__ == "__main__":
    sys.exit(main())

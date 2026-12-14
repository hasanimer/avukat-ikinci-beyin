#!/usr/bin/env python3
"""Tek bir Markdown taslağı için yerel ön kontrol. Hukuki doğrulama yapmaz.

Çıkış 0: otomatik bulgu yok, 1: incelenecek bulgu var, 2: taslak okunamadı.
Metni, tarafları ve dosya adını yazdırmaz. Ağa çıkmaz, kayıt değiştirmez.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle
from takvim import tarih_oku

KRITIK, ONEMLI, INCELE, YAZIM = range(4)
ETIKETLER = ("KRİTİK", "ÖNEMLİ", "İNCELE", "YAZIM")
UST = ("dogrulanmayanlar", "acik sorular", "zayif noktalar", "sure")
ALAN = re.compile(r"(?<!\[)\[([^\[\]]*)\](?!\]|\(|\[)")
NUMARA = re.compile(r"\b\d{4}/\d+\b")
SONUC = re.compile(r"^(?:sonuc|netice)(?: ve (?:istem|talep))?\s*(?:$|:)")
KUNYE = re.compile(r"\b(?:e\.|esas(?: no)?\s*:?)\s*(\d{4}/\d+)\b.*?\b(?:k\.|karar(?: no)?\s*:?)\s*(\d{4}/\d+)\b")


class Bulgu(NamedTuple):
    oncelik: int
    kaynak: str
    satir: int
    mesaj: str


def taslak_oku(yol: Path) -> tuple[dict[str, str], str]:
    p = denetle.KOK / yol
    bolumler = p.relative_to(denetle.KOK).parts
    if (len(bolumler) != 4 or bolumler[0] != "10-dosyalar"
            or bolumler[2] != "taslaklar" or p.suffix.lower() != ".md"):
        raise ValueError
    kart = denetle.dosya_kunyesi(p.parent.parent)
    bilgi = denetle.onbilgi_metni(kart) if kart else None
    if not bilgi or denetle.gizlilik_duzeyi(bilgi) == "yerel":
        raise PermissionError
    alan = denetle.onbilgi_oku(bilgi)
    if not alan or alan.get("tur") != "dosya" or denetle.hucre_bos(alan.get("dosya_no", "")):
        raise ValueError
    metin = denetle.oku(p)
    if not metin.strip():
        raise ValueError
    return alan, metin


def emsal_dizini() -> dict[tuple[str, str], list[bool]]:
    """Yalnız anonim emsal ön bilgilerini tara. Bir numara çifti tekil olmayabilir."""
    dizin = {}
    for yol in denetle.dosya_yollari(denetle.KOK / "30-bilgi/emsal"):
        if yol.suffix != ".md" or yol.name.startswith("_ornek-"):
            continue
        notu = denetle.onbilgi_dosyadan(yol)
        if not notu or notu.get("tur") != "emsal":
            continue
        anahtar = (notu.get("esas_no", ""), notu.get("karar_no", ""))
        kayitli = (notu.get("dogrulama") == "dogrulandi"
                   and not denetle.bos_deger(notu.get("kaynak"))
                   and denetle.tam_tarih(notu.get("dogrulama_tarihi", "")) is not None)
        dizin.setdefault(anahtar, []).append(kayitli)
    return dizin


def yazim_bulgulari(govde: list[tuple[int, str]]) -> list[Bulgu]:
    """Sık karışan yalın biçimler. Dizin olmadan öneri üretme."""
    yol = denetle.KOK / ".claude/skills/yazim-kilavuzu/references/14-dizin.tsv"
    try:
        kelimeler = {s.split("\t", 1)[0] for s in denetle.oku(yol).splitlines() if not s.startswith("#")}
        if not kelimeler:
            raise ValueError
    except (OSError, ValueError):
        return [Bulgu(INCELE, "TDK", 0, "Dizin okunamadı. Özet kurallarla son okuma gerekiyor.")]
    bulgular = []
    adaylar = {"herşey": "her şey", "işbirliği": "iş birliği", "önödeme": "ön ödeme",
               "zamanaşımı": "zaman aşımı", "unvan": "ünvan"}
    for eski, dogru in adaylar.items():
        if dogru not in kelimeler or eski in kelimeler:
            continue
        desen = re.compile(r"\b" + eski + r"\b")
        for no, satir in govde:
            if desen.search(satir):
                bulgular.append(Bulgu(YAZIM, "Taslak", no, f"TDK dizinindeki biçim “{dogru}”. Alıntıyı koruyun."))
    return bulgular


def taslak_bulgulari(kart: dict[str, str], metin: str) -> list[Bulgu]:
    bulgular = []

    def ekle(no, mesaj, derece=ONEMLI):
        bulgular.append(Bulgu(derece, "Taslak", no, mesaj))

    emsaller = None
    ust = {}
    govde = []
    esas = NUMARA.search(kart.get("esas_no", ""))
    satirlar = metin.splitlines()
    yazim = []
    for no, ham in enumerate(satirlar, 1):
        s = denetle.sade(ham.replace("**", "")).lstrip("# ").strip()
        if not s:
            continue
        if not govde and s.startswith(">"):
            baslik, _, deger = s[1:].strip().partition(":")
            if baslik.strip() in UST:
                anahtar = baslik.strip()
                if anahtar in ust:
                    ekle(no, "Tekrarlanan üst bilgi alanını kontrol edin.")
                ust[anahtar] = deger.strip()
                if denetle.hucre_bos(deger) or (anahtar != "sure" and deger.strip().rstrip(".") != "yok"):
                    ekle(no, "Üst bilgide boş veya incelenecek bir alan var.")
                elif anahtar == "sure" and re.search(r"bilinmi|teyit|dogrulanma|aday|belirsiz", deger):
                    ekle(no, "Süre belirsiz veya aday. Avukat teyidi gerekiyor.")
            continue
        govde.append((no, s))
        yazim.append((no, ham.replace("İ", "i").replace("I", "ı").lower()))
        for alan in ALAN.findall(ham):
            if re.fullmatch(r"[A-ZÇĞİÖŞÜ]+_\d+", alan):
                ekle(no, "Maske etiketi var. Yerel son kopyayı kontrol edin.", INCELE)
            elif not re.fullmatch(r"\d+|\^\w+|\.\.\.|…", alan):
                ekle(no, "Doldurulmamış alan veya köşeli parantezli açıklama olabilir.")
        if re.match(r"^(?:dosya|esas) (?:no\.?|numarasi)\s*:", s):
            numara = NUMARA.search(s)
            if esas and numara and esas[0] != numara[0]:
                ekle(no, "Numara dosya.md içindeki esas numarasından farklı. İşlem türünü kontrol edin.", KRITIK)
        if re.match(r"^[\w ()/.-]+:\s*[-?–—]?$", s):
            ekle(no, "Alan boş görünüyor. Devam satırını kontrol edin.")
        if not s.startswith(("dosya ", "esas no")):
            for atif in KUNYE.finditer(s):
                if emsaller is None:
                    emsaller = emsal_dizini()
                adaylar = emsaller.get(atif.groups(), [])
                if not adaylar:
                    ekle(no, "E./K. çifti için okunabilen emsal notu bulunamadı.")
                elif len(adaylar) > 1:
                    ekle(no, "Birden çok emsal notu eşleşti. Mahkeme ve daireyi ayırt edin.")
                elif not adaylar[0]:
                    ekle(no, "Eşleşen emsal notunun doğrulama kaydı eksik.", KRITIK)
                else:
                    ekle(no, "Numaralar eşleşti. Künye ve alıntıyı tam metinle doğrulayın.", INCELE)
        if re.search(r"\b(?:m\.|madde(?:si)?)\s*\d+", s):
            ekle(no, "Madde atfını güncel kaynak ve ilgili tarih yönünden doğrulayın.", INCELE)
        if any(not denetle.tam_tarih(m[0]) for m in denetle._TARIH.finditer(s)):
            ekle(no, "Geçersiz tarih veya tarih biçimi.")
    if not denetle.sade(metin).startswith("> taslak") or not all(k in ust for k in UST):
        ekle(1, "Taslak uyarısı veya üst bilgi alanları eksik.")
    if not govde:
        ekle(1, "Dilekçe gövdesi yok.", KRITIK)
        return bulgular
    for i, (no, s) in enumerate(govde):
        if SONUC.match(s):
            icerik = s.partition(":")[2].strip()
            if not icerik and i + 1 < len(govde):
                icerik = govde[i + 1][1]
            if not icerik or icerik in ("-", "?") or re.fullmatch(r"\[[^\]]*\]", icerik) or icerik.startswith("ekler:"):
                ekle(no, "Sonuç bölümünde somut istemi kontrol edin.", KRITIK)
            break
    else:
        ekle(1, "Sonuç başlığı bulunamadı. İstemin açık olduğunu kontrol edin.")
    if denetle.sade(kart.get("is_turu", "")) == "ceza":
        for no, s in govde[:5]:
            if re.search(r"\bhukuk (?:dairesi|mahkemesi)ne\b", s):
                ekle(no, "Ceza dosyasında hukuk merciine hitap var. Başvuru yolunu denetleyin.", KRITIK)
    return bulgular + yazim_bulgulari(yazim)


def sure_bulgulari(dosya: str, metin: str, bugun: dt.date) -> list[Bulgu]:
    """Dosya numarası eşleşse bile işlemi otomatik seçme."""
    bulgular = []

    def ekle(no, mesaj, derece=ONEMLI):
        bulgular.append(Bulgu(derece, "sureler.md", no, mesaj))

    try:
        tablo = denetle.tablo_oku(denetle.KOK / "50-takip/sureler.md", tek_tablo=True)
        gereken = (*denetle.SURE_SUTUNLARI, "Başlangıç", "Süre")
        if any(tablo.basliklar.count(s) != 1 for s in gereken):
            raise ValueError
    except (OSError, ValueError):
        ekle(0, "Süre tablosu okunamadı. Takip kontrolü eksik.", KRITIK)
        return bulgular
    for no, _ in tablo.okunamayan:
        ekle(no, "Satır okunamadı. Hangi dosyaya ait olduğunu denetleyin.", KRITIK)
    tarihler = []
    for satir in tablo.satirlar:
        if denetle.ornek_mi(satir) or denetle.sade(satir["Dosya"]) != denetle.sade(dosya):
            continue
        no = int(satir["_satir"])
        durum, tanimli = denetle.durum_coz(satir["Durum"], denetle.SURE_DURUMLARI)
        if not tanimli:
            ekle(no, "Durum tanımsız. İşlem açık kabul edilerek incelendi.", KRITIK)
        elif durum != "acik":
            continue
        if any(denetle.hucre_bos(satir[k]) for k in ("İşlem", "Başlangıç", "Süre", "Dayanak")):
            ekle(no, "İşlem, başlangıç, süre veya dayanak eksik.")
        son = tarih_oku(satir["Son gün"], sure=True)
        tarihler.append(son)
        if son is None:
            ekle(no, "Son gün eksik veya okunamıyor. Avukat teyidi gerekiyor.")
            continue
        onayli = denetle.dogrulanmis(satir["Doğrulama"])
        ad = "Doğrulanmış son gün" if onayli else "Doğrulanmamış aday son gün"
        if son <= bugun:
            ekle(no, ad + (" geçmiş." if son < bugun else " bugün.") + " İşlemi hemen kontrol edin.", KRITIK)
        elif (son - bugun).days <= 3:
            ekle(no, ad + " yaklaşıyor.")
        elif not onayli:
            ekle(no, ad + " için teyit gerekiyor.")
    if not tarihler:
        ekle(0, "Açık kayıt bulunamadı. Süre gerekip gerekmediğini kontrol edin.", INCELE)
    elif len(tarihler) > 1:
        ekle(0, "Birden çok açık işlem var. Dilekçeyle ilgili satırı belirleyin.")
    elif tarihler[0] is not None:
        for no, satir in enumerate(metin.splitlines(), 1):
            s = denetle.sade(satir).replace("**", "")
            if not s:
                continue
            if not s.startswith(">"):
                break
            if re.match(r"^>\s*sure\s*:", s):
                bulunan = list(denetle._TARIH.finditer(s))
                if len(bulunan) > 1:
                    ekle(0, "Üst bilgide birden çok tarih var. Son günü ayrıca karşılaştırın.")
                elif bulunan and denetle.tam_tarih(bulunan[0][0]) != tarihler[0]:
                    bulgular.append(Bulgu(KRITIK, "Taslak", no,
                                         "Süre tarihi açık kayıttan farklı. İşlemi ve başlangıç olayını doğrulayın."))
    return bulgular


def main() -> int:
    ap = argparse.ArgumentParser(description="Dilekçe taslağını değiştirmeden ön kontrol yapar.")
    ap.add_argument("yol", type=Path, help="10-dosyalar/<dosya>/taslaklar/<ad>.md")
    ap.add_argument("--bugun", type=dt.date.fromisoformat, help="Kontrol tarihi (YYYY-AA-GG)")
    args = ap.parse_args()
    try:
        kart, metin = taslak_oku(args.yol)
    except (OSError, ValueError):
        print("Okunamadı. Taslak yolunu, metni ve dosya ön bilgisini kontrol edin. "
              "Yerel veya gizliliği belirsiz dosyalar ve bağlantılar açılmaz.", file=sys.stderr)
        return 2
    bugun = args.bugun or dt.date.today()
    bulgular = sure_bulgulari(kart["dosya_no"], metin, bugun) + taslak_bulgulari(kart, metin)
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    print(f"Yerel ön kontrol ({bugun:%d.%m.%Y}) · {len(set(bulgular))} bulgu")

    def sira(b):
        return b.oncelik, b.kaynak != "sureler.md", b.satir, b.mesaj

    for derece, kaynak, no, mesaj in sorted(set(bulgular), key=sira):
        konum = f" satır {no}" if no else ""
        print(f"{ETIKETLER[derece]} | {kaynak}{konum} | {mesaj}")
    print("İşlem eşleşmesi, merci, vakıalar, hukuki kaynaklar ve yazım ayrıca incelenmelidir.")
    return int(bool(bulgular))


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Seçilen maskeli belgelerde karşılıklı kontrol gerektiren ifadeleri bulur.

Yalnızca belge sırası, satır ve karşılaştırılan değerler gösterilir.
0 aday yok, 1 inceleme gerekli, 2 seçim okunamadı.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from zipfile import BadZipFile
from zlib import error as ZlibError

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bagimsiz_inceleme as belge
from denetle import katla

ORNEK = (
    "Kurgusal dilekçe\nAnahtar 12.03.2026 tarihinde teslim edildi.\n"
    "Depozito bedeli: 15.000 TL.\nTeslim tutanağı imzalandı.",
    "Kurgusal tanık beyanı\nAnahtar 14 Mart 2026'da teslim edildi.\nTeslim tutanağı imzalanmadı.",
    "Kurgusal makbuz\nDepozito bedeli: 12.500,50 TL.",
)
AYLAR = "ocak subat mart nisan mayis haziran temmuz agustos eylul ekim kasim aralik".split()
TARIH = re.compile(
    r"(?<![\w./-])(?:[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}([./-])[0-9]{1,2}\1[0-9]{4}"
    r"|[0-9]{1,2} (?:" + "|".join(AYLAR) + r") [0-9]{4})"
    r"(?:['’][dt][ae]| tarihinde| gunu)?(?!\w)"
)
SAYI = r"(?:[0-9]{1,3}(?:\.[0-9]{3}){1,4}|[0-9]{1,15})(?:,[0-9]{1,2})?"
TUTAR = re.compile(
    r"(?<![\w.,/+%-])(?:" + SAYI + r" *(?:tl\b|₺|turk lirasi\b)|₺ *" + SAYI + r"(?![\w,]|\.\d))"
)
# Noktalı yazım tek başına para veya başka bir sayı olabilir.
SAAT = re.compile(
    r"(?<![\w.:/–-])(?:saat(?:i)? *:? *[0-9]{1,2}[.:][0-9]{2}|[0-9]{1,2}:[0-9]{2})"
    r"(?:['’][dt][ae])?(?![\w:–-]|\.[0-9])"
)
KIRA = re.compile(
    r"\b(" + "|".join(AYLAR) + r") (?:ayi |ayina ait )?(?:kira bedeli|kirasi)\b"
)
SIRA = "birinci ikinci ucuncu dorduncu besinci altinci yedinci sekizinci dokuzuncu onuncu".split()
SIRALI_TAKSIT = re.compile(r"\b(" + "|".join(SIRA) + r") taksit\b")
SABIT_KONU = re.compile(r"\b(?:[0-9]+\. taksit|(?:" + "|".join(AYLAR) + r") kirasi)\b")
CIFTLER = (
    ("teslim edildi", "teslim edilmedi"), ("teslim aldı", "teslim almadı"),
    ("teslim etti", "teslim etmedi"), ("teslim alındı", "teslim alınmadı"),
    ("tebliğ edildi", "tebliğ edilmedi"), ("kabul etti", "kabul etmedi"),
    ("ödendi", "ödenmedi"), ("ödedi", "ödemedi"), ("yapıldı", "yapılmadı"),
    ("imzalandı", "imzalanmadı"), ("imzaladı", "imzalamadı"),
    ("geldi", "gelmedi"), ("gördü", "görmedi"), ("aldı", "almadı"),
    ("bulunmaktadır", "bulunmamaktadır"),
    ("gerçekleşti", "gerçekleşmedi"), ("yatırıldı", "yatırılmadı"),
    ("gönderildi", "gönderilmedi"), ("vardı", "yoktu"), ("var", "yok"),
)
# Anahtarda anlam yönünü, raporda kaynaktaki çekimi koru.
YUKLEM = {katla(soz): (cift[0], cift[i], soz) for cift in CIFTLER for i, soz in enumerate(cift)}
OLUMSUZ = dict(CIFTLER)
for kok, olumlu, olumsuz in (
    ("ödendi", "ödenmiştir", "ödenmemiştir"),
    ("teslim edildi", "teslim edilmiştir", "teslim edilmemiştir"),
    ("imzalandı", "imzalanmıştır", "imzalanmamıştır"),
    ("tebliğ edildi", "tebliğ edilmiştir", "tebliğ edilmemiştir"),
    ("yapıldı", "yapılmıştır", "yapılmamıştır"),
    ("gerçekleşti", "gerçekleşmiştir", "gerçekleşmemiştir"),
):
    for i, soz in enumerate((olumlu, olumsuz)):
        YUKLEM[katla(soz)] = (kok, OLUMSUZ[kok] if i else kok, soz)
FIIL = re.compile(r"\b(" + "|".join(YUKLEM) + r")$")
# Yalnızca tam eşleşen, kimin ne söylediği açık aktarım kalıpları.
AKTARIM = re.compile(
    r"(?:tanik|davaci|davali),? (.+?) "
    r"(?:soyledi|soylemistir|beyan etti|beyan etmistir|bildirdi|bildirmistir)"
)
KONULAR = {
    "anahtarin": "anahtar", "anahtarlarin": "anahtarlar", "senedin": "senet",
    "sozlesmenin": "sozlesme", "tutanagin": "tutanak", "teslim tutanaginin": "teslim tutanagi",
    "depozitonun": "depozito", "kiranin": "kira",
    **{ay + " kirasinin": ay + " kirasi" for ay in AYLAR},
}
AKTARILAN = {
    katla(soz): (OLUMSUZ[kok] if i else kok, soz)
    for kok, olumlu, olumsuz in (
        ("teslim edildi", "teslim edildiğini", "teslim edilmediğini"),
        ("imzalandı", "imzalandığını", "imzalanmadığını"),
        ("ödendi", "ödendiğini", "ödenmediğini"),
        ("tebliğ edildi", "tebliğ edildiğini", "tebliğ edilmediğini"),
    )
    for i, soz in enumerate((olumlu, olumsuz))
}
BELIRSIZ = re.compile(
    r"\b(?:veya|yahut|degil\w*|olabilir|belki|yaklasik|iddia|eger|muhtemelen|sanirim|"
    r"duydum|hatirlamiyorum|arasi|civarinda|sularinda|tahminen|kadar|once|sonra|en az|en cok)\b"
)
COKLU = "Birlikte değişen alanlar"
SORU = {
    COKLU: "Aynı ödemeyi mi anlatıyorlar? Ayrı taksit veya kısmi ödeme ihtimalini kontrol edin.",
    "Saat": "Aynı gün ve olay mı? Kayıtların saat ayarını ve saat dilimini kontrol edin.",
    "Tarih": "Aynı olay mı? Hangi tarihli asıl kayıt bunu gösteriyor?",
    "Tutar": "Dönem, taksit ve brüt/net ayrımı aynı mı? Makbuzla karşılaştırın.",
    "İfade": "Özne ve zaman aynı mı? Beyanları çevreleyen cümleleri kontrol edin.",
}
SINIR = 50


def tarih(s: str) -> str:
    s = re.split(r"['’]| tarihinde| gunu", s)[0]
    if " " in s:
        gun, ay, yil = s.split()
        ay = str(AYLAR.index(ay) + 1)
    elif s.find("-") == 4:
        yil, ay, gun = s.split("-")
    else:
        gun, ay, yil = re.split(r"[./-]", s)
    return dt.date(int(yil), int(ay), int(gun)).strftime("%d.%m.%Y")


def tutar(s: str) -> str:
    tam, _, kesir = re.search(SAYI, s)[0].partition(",")
    lira = format(int(tam.replace(".", "")), ",").replace(",", ".")
    return f"{lira},{kesir.ljust(2, '0')} TL"


def saat(s: str) -> str:
    h, m = re.findall(r"[0-9]+", s)
    return dt.time(int(h), int(m)).strftime("%H:%M")


def alanlar(cumle: str):
    """Anahtar, değişen alan dışındaki sözcükleri ve diğer değerleri korur."""
    s = " ".join(katla(unicodedata.normalize("NFC", cumle)).split())
    s = s.strip(" \t*#•“”\".!|")
    s = re.sub(r"^(?:tanik(?: beyani)?|davaci|davali|beyan|dilekce) *: *", "", s)
    if not s or "?" in s or BELIRSIZ.search(s):
        return
    s = KIRA.sub(r"\1 kirasi", s)
    s = SIRALI_TAKSIT.sub(lambda m: f"{SIRA.index(m[1]) + 1}. taksit", s)
    # "saati" konu etiketine ait. Saat deseninden önce ayır.
    s = re.sub(r"\b(teslim|imza|teblig|odeme) saati *: *(?=[0-9])", r"\1 saati: saat ", s)
    degerler = {}
    cekim = None
    for tur, desen, cevir in (("Tarih", TARIH, tarih), ("Saat", SAAT, saat), ("Tutar", TUTAR, tutar)):
        m = desen.search(s)
        if not m:
            continue
        if tur == "Tutar" and re.search(r"[0-9] $", s[:m.start()]):
            return  # 12 500 TL gibi bir yazımın yalnızca son bölümünü alma.
        if desen.search(s, m.end()):
            return  # Birden fazla taksit veya olayın eşleştirmesi belirsiz.
        try:
            degerler[tur] = cevir(m[0])
        except ValueError:
            return
        s = s[:m.start()] + " " + s[m.end():]
    s = " ".join(s.split()).strip(" :|*")
    if re.search(r"\b(?:tl|turk lirasi)\b|₺", s):
        return  # Belirsiz tutarı başka bir alanın kanıtı olarak da kullanma.
    aktarim = AKTARIM.fullmatch(s)
    aktarilan = ""
    if aktarim:
        for son, (fiil_metni, asil) in AKTARILAN.items():
            if aktarim[1].endswith(" " + son):
                konu = KONULAR.get(aktarim[1].removesuffix(" " + son))
                if not konu:
                    return
                s = konu + " " + katla(fiil_metni)
                aktarilan = asil
                break
        if not aktarilan:
            return
    # Olay adıyla yazılan tarih ve saatleri beyanlarla karşılaştır.
    # Form alanından olumlu/olumsuz beyan türetme.
    if len(degerler) == 1 and ("Tarih" in degerler or "Saat" in degerler):
        tur = next(iter(degerler))
        for ad, eylem in (("teslim", "teslim edildi"), ("imza", "imzalandı"),
                          ("teblig", "tebliğ edildi"), ("odeme", "ödendi")):
            etiket = ad + (" tarihi" if tur == "Tarih" else " saati")
            if s.endswith(" " + etiket):
                konu = s.removesuffix(" " + etiket)
                yield (tur, konu, eylem, (("İfade", eylem),)), degerler[tur], degerler[tur]
                return
    fiil = FIIL.search(s)
    if fiil:
        kok, deger, cekim = YUKLEM[fiil[0]]
        s = s[:fiil.start()].strip(" :|*")
        if "Tutar" in degerler:
            s = s.removesuffix(" olarak").rstrip()
        if not s:
            return
        degerler["İfade"] = deger
        if deger != kok:
            # İki inkâr, iki farklı gerçekleşme tarihi veya bedeli göstermez.
            turler = ["İfade"]
        else:
            turler = list(degerler)
    else:
        kok = ""
        turler = list(degerler)
    if not re.search("[a-z]", s) or s in {"tarih", "tutar", "bedel", "toplam", "o", "bu"}:
        return
    # Tek alan anahtarları dışında, açıkça aynı döneme veya taksite bağlı
    # olumlu kayıtları birlikte de sınayabiliriz. Eksik değerleri doldurmayız.
    if "Tutar" in turler and "Tarih" in turler and SABIT_KONU.search(s):
        sayisal = tuple(t for t in turler if t != "İfade")
        deger = tuple(degerler[t] for t in sayisal)
        yield (COKLU, s, kok, sayisal), deger, " · ".join(deger) + (" (aktarım)" if aktarilan else "")
    for tur in turler:
        diger = tuple((k, v) for k, v in degerler.items() if k != tur)
        gosterim = (aktarilan or cekim) if tur == "İfade" else degerler[tur]
        if aktarilan:
            gosterim += " (aktarım)"
        yield (tur, s, kok, diger), degerler[tur], gosterim


def cumleler(metin: str):
    """Sıra sayılarını koru. Yalnızca açık bir yüklem devamını birleştir."""
    satirlar = metin.splitlines()
    i = 0
    while i < len(satirlar):
        i += 1
        satir = satirlar[i - 1].strip()
        if not satir:
            continue
        no = str(i)
        if i < len(satirlar) and satir[-1] not in ".?!;:|":
            devam = satirlar[i].strip()
            if (devam and devam[0].islower() and katla(devam.rstrip(".!")) in YUKLEM
                    and not satir.startswith(("#", "|")) and not FIIL.search(katla(satir))):
                satir += " " + devam
                i += 1
                no += f"–{i}"
        # "1. taksit" içindeki nokta sıra bildirir. "₺12,50." cümleyi bitirir.
        bas = 0
        for ayirac in re.finditer(r"(?<=[.!?;])\s+", satir):
            son = ayirac.start()
            if re.search(r"(?:^|\s)[0-9]{1,3}\.$", satir[max(0, son-6):son]):
                continue
            yield no.split("–")[0], satir[bas:son].rstrip(";")
            bas = ayirac.end()
        yield no, satir[bas:].rstrip(";")


def toplu_fark(degerler):
    """En az iki sütun değişmeli. Aynı değeri yineleyen üçüncü belge sonucu gizlemez."""
    return sum(len(set(sutun)) > 1 for sutun in zip(*degerler)) >= 2


def rapor(metinler: list[str]) -> tuple[int, str]:
    # alan -> belge -> farklı değer -> ilk geçtiği konum
    gruplar = defaultdict(lambda: defaultdict(dict))
    satirlar = []
    for i, metin in enumerate(metinler, 1):
        sayi = 0
        for no, cumle in cumleler(metin):
            for anahtar, deger, gosterim in alanlar(cumle):
                if anahtar[0] != COKLU:
                    sayi += 1
                gruplar[anahtar][i].setdefault(deger, (no, gosterim))
        satirlar.append(f"B{i} · {sayi} alan")
    sonuc = ["ÇELİŞKİ AVCISI · Yalnızca inceleme adayları",
             "Komuttaki belge sırası: " + " | ".join(satirlar)]
    aday = belirsiz = ortak = 0
    ic = []
    for (tur, _, _, _), belgeler in gruplar.items():
        tekil = {}
        for i, kayitlar in belgeler.items():
            if len(kayitlar) == 1:
                tekil[i] = next(iter(kayitlar))
            elif tur != COKLU or toplu_fark(kayitlar):
                ic.append((tur, i, kayitlar))
        if len(belgeler) < 2:
            continue
        if len(tekil) < len(belgeler) and tur != COKLU:
            belirsiz += 1
        if len(tekil) < 2:
            continue
        if tur == COKLU and not toplu_fark(tekil.values()):
            continue
        ortak += 1
        if len(set(tekil.values())) == 1:
            continue
        aday += 1
        if aday <= SINIR:
            baslik = COKLU if tur == COKLU else f"{tur} farkı"
            sonuc.append(f"\n{aday}. {baslik}")
            for i, deger in tekil.items():
                no, gosterim = belgeler[i][deger]
                sonuc.append(f"   B{i} · satır {no} → {gosterim}")
            sonuc.append("   " + SORU[tur])
    if aday > SINIR:
        sonuc.append(f"Yalnızca ilk {SINIR} aday gösterildi.")
    if ic:
        sonuc.append(f"\nBelge içi · {len(ic)} çok değerli alan")
        sonuc.append("Ayrı olay, düzeltme veya aktarılan karşı görüş olabilir. Bağlamı kontrol edin.")
        for tur, i, kayitlar in ic[:SINIR]:
            sonuc.append(f"   {tur} · {len(kayitlar)} ayrı değer")
            for no, gosterim in list(kayitlar.values())[:5]:
                sonuc.append(f"   B{i} · satır {no} → {gosterim}")
            if len(kayitlar) > 5:
                sonuc.append("   İlk 5 değer gösterildi.")
        if len(ic) > SINIR:
            sonuc.append(f"İlk {SINIR} belge içi grup gösterildi.")
    if len(metinler) > 1:
        sonuc.append(f"\nKarşılaştırılan alan: {ortak} · Aday: {aday} · Çok değerli, atlanan: {belirsiz}")
        if not ortak:
            sonuc.append("Karşılaştırılabilir ortak alan bulunamadı.")
    elif not ic:
        sonuc.append("Belge içinde aynı alan için farklı değer bulunamadı.")
    sonuc.append("Eşleşmeyen anlatımlar kapsam dışı. Sonuçlar doğruluk veya tutarlılık kanıtı değildir.")
    return int(bool(aday or ic)), "\n".join(sonuc)


def secim(dosya: str, adlar: list[str], belge_ici: bool) -> list[str]:
    if (belge_ici and len(adlar) != 1) or (not belge_ici and not 2 <= len(adlar) <= 12):
        raise ValueError
    kok = belge.klasor_sec(dosya)
    metinler = []
    gorulen = set()
    toplam = 0
    for ad in adlar:
        _, metin = belge.oku(kok, ad)
        toplam += len(metin)
        if toplam > belge.SINIR or metin.strip() in gorulen:
            raise ValueError
        gorulen.add(metin.strip())
        metinler.append(metin)
    return metinler


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("dosya", nargs="?", help="10-dosyalar altındaki dosya klasörü")
    p.add_argument("belgeler", nargs="*", help="belgeler/maskeli içinden 2–12 dosya adı")
    p.add_argument("--ornek", action="store_true", help="yalnızca kurgusal örneği çalıştır")
    p.add_argument("--belge-ici", action="store_true", help="tek maskeli belgenin kendi içini karşılaştır")
    a = p.parse_args()
    if a.ornek:
        if a.dosya or a.belge_ici:
            p.error("Örnekle birlikte dosya seçilemez.")
        print("Kurgusal örnek · B1 dilekçe · B2 tanık beyanı · B3 makbuz")
        metinler = list(ORNEK)
    elif not a.dosya:
        p.error("Dosya ve maskeli belge seçin.")
    else:
        try:
            metinler = secim(a.dosya, a.belgeler, a.belge_ici)
        except (OSError, ValueError, LookupError, OverflowError, BadZipFile, ZlibError):
            adet = "Tek metin" if a.belge_ici else "2–12 farklı metin"
            print(f"{belge.UYARI} {adet} seçin. Toplam sınır 200.000 karakter.", file=sys.stderr)
            return 2
    kod, metin = rapor(metinler)
    if any(Path(ad).suffix.lower() == ".udf" for ad in a.belgeler):
        print("UDF satırları çıkarılan metne aittir. Asıl belgedeki konumu ayrıca doğrulayın.")
    print(metin)
    return kod


if __name__ == "__main__":
    raise SystemExit(main())

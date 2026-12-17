#!/usr/bin/env python3
"""Avukat İkinci Beyni denetim betiği.

Kullanım:
    python3 araclar/denetle.py            # depoyu denetle
    python3 araclar/denetle.py --bugun 2026-03-01   # süre kontrolünü verilen tarihe göre yap

Neye bakar:
  - Ön bilgi: zorunlu alanlar, geçerli değerler, yer tutucu bırakılmış alanlar.
  - Anonim bölümler (30-bilgi, 40-sablonlar, 60-buro, docs): T.C. kimlik no, cep
    telefonu, IBAN ve kasadaki müvekkil / karşı taraf adları HATA sayılır. Aynı
    tarama 50-takip için UYARI üretir (o klasör git'te izlenir). Ad ve adres gibi
    serbest metni yakalamaz; yalnızca bu desenleri arar.
  - Maskeleme anahtarı: anahtar benzeri dosya ve klasörler (büyük/küçük harf fark etmez).
  - Bağlantılar ve 30-bilgi/dizin.md.
  - 50-takip/sureler.md ve durusmalar.md: okunamayan satır, tanımsız durum, geçmiş
    süre. Doğrulanmış ve günü geçmiş açık süre HATA, doğrulanmamış aday UYARI olur.

Hata bulursa 1, yalnızca uyarı varsa 0 ile çıkar. Yalnızca okur; hiçbir dosyayı
değiştirmez, ağa çıkmaz. Harici bağımlılığı yoktur. Tablo ve tarih ayrıştırma
işlevlerini araclar/oturum_basi.py de buradan kullanır.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import stat
import sys
import unicodedata
from pathlib import Path
from typing import NamedTuple

KOK = Path(__file__).resolve().parent.parent

# Müvekkil verisi bulunmaması gereken, herkese açık paylaşılabilen bölümler
ANONIM_BOLUMLER = ("30-bilgi", "40-sablonlar", "60-buro", "docs")
# Müvekkil verisi yazılabilen ama git'te izlenen bölüm: kişisel veri deseni uyarı olur
IZLENEN_BOLUMLER = ("50-takip",)
# Ön bilgi denetimi yapılmayan yerler (şablonlar yer tutucu içerir)
ONBILGI_HARIC = ("40-sablonlar", ".claude", "docs", "araclar", ".git", ".github")
# Hiç taranmayan klasörler
ATLA = {".git", "node_modules", ".sablon-yedek", "__pycache__", ".obsidian", ".aws", ".codex", ".venv"}
# Not olmayan, betikle üretilen veri sayfaları (ön bilgi aranmaz)
VERI_SAYFALARI = ("30-bilgi/mevzuat/kanun-baglantilari.md",)
# Anonim bölümlerde .md dışında taranan metin dosyaları
METIN_UZANTILARI = (".txt", ".csv", ".tsv", ".json", ".yml", ".yaml")
# Bu klasörlerdeki notların türü sabittir; ön bilgisiz not hata sayılır
BILGI_TURLERI = {"30-bilgi/emsal": "emsal", "30-bilgi/mevzuat": "mevzuat", "30-bilgi/konular": "konu"}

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
    "kontrol-listesi": ["dosya_no", "tarih"],
}
GECERLI = {
    "durum": {"acik", "beklemede", "kapali"},
    "dogrulama": {"dogrulandi", "dogrulanmadi"},
    "gizlilik": {"standart", "hassas", "yerel"},
}
# Takip tablolarındaki durum değerleri (sade() ile sadeleştirilmiş hâlleri)
SURE_DURUMLARI = ("acik", "yapildi", "kacti", "dustu")
DURUSMA_DURUMLARI = ("planli", "yapildi", "ertelendi", "iptal")
SURE_SUTUNLARI = ("Dosya", "İşlem", "Son gün", "Dayanak", "Doğrulama", "Durum")
DURUSMA_SUTUNLARI = ("Tarih", "Dosya", "Durum")
# Kaynak adresleri taşıyan konu notlarının (kaynak_kontrolu alanı) yeniden kontrol aralığı
KAYNAK_KONTROL_GUN = 30
# Duruşma tablosundaki Mahkeme hücresi: yer adıyla başlar, kurum türüyle biter
# ("Bakırköy 8. Asliye Ceza Mahkemesi", "Silivri Asliye Ceza Mahkemesi", "İnegöl Sulh Ceza Hâkimliği")
_MAHKEME_SONU = ("mahkemesi", "hakimligi", "dairesi")

hatalar: list[str] = []
uyarilar: list[str] = []


# ---------------------------------------------------------------- yardımcılar

def goreli(p: Path) -> str:
    """Depo köküne göre yol; her işletim sisteminde '/' ayırıcısıyla."""
    return p.relative_to(KOK).as_posix()


def bolum(p: Path) -> str:
    return p.relative_to(KOK).parts[0]


def atlanan_ad(ad: str) -> bool:
    k = katla(ad)
    return k in ATLA or k == ".env" or k.startswith(".env.") or k == "settings.local.json"


def _bag_bilgisi(bilgi: os.stat_result) -> bool:
    return stat.S_ISLNK(bilgi.st_mode) or bool(
        getattr(bilgi, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def bag_mi(p: Path) -> bool:
    """Simgesel bağları ve Windows yeniden ayrıştırma noktalarını izlemeyi önler."""
    try:
        return _bag_bilgisi(p.lstat())
    except OSError:
        return True


def guvenli_yol(p: Path, *, klasor: bool = False) -> Path:
    """Kasa içindeki doğrudan bir dosya veya klasör yolunu doğrular."""
    try:
        parcalar = p.relative_to(KOK).parts
    except ValueError:
        raise PermissionError("kasa dışı yol") from None
    yol = KOK
    for i, parca in enumerate(parcalar):
        yol /= parca
        ara_klasor = i < len(parcalar) - 1 or klasor
        if parca == ".." or atlanan_ad(parca) or anahtar_adi_mi(parca, ara_klasor):
            raise PermissionError("korunan yol")
        bilgi = yol.lstat()
        beklenen_tur = stat.S_ISDIR if ara_klasor else stat.S_ISREG
        if _bag_bilgisi(bilgi) or not beklenen_tur(bilgi.st_mode):
            raise PermissionError("simgesel bağ veya beklenmeyen dosya türü")
    return p


def dosya_yollari(kok: Path) -> list[Path]:
    """Korunan klasörlere ve simgesel bağlara girmeden dosya yollarını toplar."""
    try:
        guvenli_yol(kok, klasor=True)
    except OSError:
        return []
    sonuc = []
    for dizin, klasorler, dosyalar in os.walk(kok, followlinks=False):
        d = Path(dizin)
        klasorler[:] = [
            a for a in klasorler if not atlanan_ad(a) and not anahtar_adi_mi(a, True) and not bag_mi(d / a)
        ]
        sonuc.extend(
            d / a for a in dosyalar
            if not atlanan_ad(a) and not anahtar_adi_mi(a, False) and not bag_mi(d / a)
        )
    return sorted(sonuc)


def md_dosyalari() -> list[Path]:
    return [p for p in dosya_yollari(KOK) if p.suffix.lower() == ".md"]


def oku(p: Path) -> str:
    """UTF-8 metni okur; BOM'u atar, satır sonlarını tekleştirir. UTF-8 değilse hata fırlatır."""
    metin = guvenli_yol(p).read_bytes().decode("utf-8")
    return metin.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")


_KATLA = str.maketrans({"ı": "i", "ç": "c", "ş": "s", "ğ": "g", "ö": "o", "ü": "u", "â": "a", "î": "i", "û": "u"})


def katla(s: str) -> str:
    """Türkçe harfe ve büyük/küçük harfe duyarsız karşılaştırma için; uzunluğu korur."""
    return s.replace("İ", "i").replace("I", "i").lower().translate(_KATLA)


def sade(s: str) -> str:
    """Tablo hücresini karşılaştırmaya hazırlar: boşluk ve ters tırnak atılır, harfler katlanır."""
    return katla((s or "").strip().strip("`").strip()).replace("̇", "")


def dogrulanmis(deger: str) -> bool:
    """'Doğrulama' hücresi 'dogrulandi' ile başlıyorsa doğrulanmış sayılır."""
    return sade(deger).startswith("dogrulandi")


def ornek_mi(satir: dict[str, str]) -> bool:
    """Şablonla gelen '(örnek)' işaretli tablo satırı gerçek kayıt sayılmaz."""
    return "(ornek)" in sade(satir.get("Dosya", ""))


def yer_tutucu(deger: str) -> bool:
    """'[hesaplanacak]', '[YYYY/NNN]' gibi doldurulmamış şablon değeri ('[[bağlantı]]' değil)."""
    d = (deger or "").strip().strip("`").strip()
    return d.startswith("[") and not d.startswith("[[")


def bos_deger(deger: str | None) -> bool:
    """Ön bilgi değeri boş, null ya da yer tutucu mu?"""
    d = (deger or "").strip()
    if d.lower() in ("", "null", "~", ">", "|", ">-", "|-", ">+", "|+", "-", "[]", "{}"):
        return True
    return bool(re.fullmatch(r"\[[^\[\]]*\]", d)) and not re.fullmatch(r"\[\s*\w+(\s*,\s*\w+)+\s*\]", d)


def kirp(s: str, n: int = 80) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


# ------------------------------------------------------------------- ön bilgi

def _deger_temizle(deger: str) -> str:
    d = deger.strip()
    if d[:1] in ('"', "'"):
        kapanis = d.find(d[0], 1)
        if kapanis != -1:
            return d[1:kapanis]
        return d.strip('"').strip("'")
    # Tırnaksız değerde ' #' sonrası YAML açıklamasıdır
    d = re.split(r"\s+#", d, maxsplit=1)[0] if not d.startswith("#") else ""
    return d.strip()


def onbilgi_oku(metin: str) -> dict[str, str] | None:
    """Basit YAML ön bilgisi okur: yalnızca tek satırlık anahtar: değer çiftleri."""
    metin = metin.lstrip("﻿").replace("\r\n", "\n")
    if not metin.startswith("---\n"):
        return None
    son = metin.find("\n---", 3)
    if son == -1:
        return None
    alanlar: dict[str, str] = {}
    for satir in metin[4:son].splitlines():
        if ":" not in satir or satir.startswith((" ", "\t", "#", "-")):
            continue
        anahtar, _, deger = satir.partition(":")
        alanlar[_deger_temizle(anahtar)] = _deger_temizle(deger)
    return alanlar


def onbilgi_metni(p: Path) -> str | None:
    """Dosyanın yalnızca tamamlanmış, sınırlı uzunluktaki ön bilgisini döndürür."""
    with guvenli_yol(p).open(encoding="utf-8-sig", errors="replace") as f:
        ilk = f.readline(8193)
        if ilk.rstrip("\n") != "---":
            return None
        satirlar = [ilk]
        for _ in range(200):
            satir = f.readline(8193)
            if not satir or len(satir) > 8192:
                return None
            satirlar.append(satir)
            if satir.rstrip("\n") == "---":
                return "".join(satirlar)
    return None


def onbilgi_dosyadan(p: Path) -> dict[str, str] | None:
    try:
        metin = onbilgi_metni(p)
    except OSError:
        return None
    return onbilgi_oku(metin) if metin is not None else None


_KUNYE_ALANI = re.compile(r"""([\w-]+|'[\w-]+'|"[\w-]+")\s*:\s*(.*)""")
_GIZLILIK_DEGERI = re.compile(r"""([\w]+|'[\w]+'|"[\w]+")(?:\s+#.*)?""")


def gizlilik_duzeyi(metin: str | None) -> str:
    """Dosya ön bilgisinde belirsiz veya desteklenmeyen gizlilik ifadelerini yerel sayar."""
    if metin is None:
        return "yerel"
    duzey = "standart"
    alanlar = set()
    for satir in metin.splitlines()[1:-1]:
        if not satir.strip() or satir.lstrip().startswith("#"):
            continue
        m = _KUNYE_ALANI.fullmatch(satir)
        if not m:
            return "yerel"
        alan = katla(m[1].strip("\"'"))
        if alan in alanlar:
            return "yerel"
        alanlar.add(alan)
        if alan == "gizlilik":
            deger = _GIZLILIK_DEGERI.fullmatch(m[2].strip())
            if deger is None:
                return "yerel"
            duzey = sade(deger[1].strip("\"'"))
    return duzey if duzey in GECERLI["gizlilik"] else "yerel"


def dosya_kunyesi(d: Path) -> Path | None:
    """Klasördeki tek, doğrudan dosya.md dosyasını bulur."""
    try:
        adaylar = [p for p in guvenli_yol(d, klasor=True).iterdir() if katla(p.name) == "dosya.md"]
        if len(adaylar) == 1:
            return guvenli_yol(adaylar[0])
    except OSError:
        pass
    return None


def tc_gecerli(s: str) -> bool:
    """T.C. kimlik numarası sağlama denetimi."""
    if len(s) != 11 or not s.isdigit() or s[0] == "0":
        return False
    r = [int(c) for c in s]
    if ((sum(r[0:9:2]) * 7) - sum(r[1:8:2])) % 10 != r[9]:
        return False
    return sum(r[:10]) % 10 == r[10]


def sablon_turleri() -> set[str]:
    """40-sablonlar altındaki şablonların 'tur' değerleri de geçerli tür sayılır."""
    turler = set(ZORUNLU) | {"sablon"}
    for p in dosya_yollari(KOK / "40-sablonlar"):
        if p.suffix.lower() != ".md":
            continue
        alanlar = onbilgi_dosyadan(p)
        if alanlar and alanlar.get("tur"):
            turler.add(alanlar["tur"])
    return turler


def onbilgi_denetle(p: Path, metin: str, turler: set[str] | None = None, bugun: dt.date | None = None) -> None:
    yol = goreli(p)
    parcalar = p.relative_to(KOK).parts
    if parcalar[0] in ONBILGI_HARIC or p.name in ("README.md", "AGENTS.md", "CLAUDE.md"):
        return
    if yol in VERI_SAYFALARI:
        return
    klasor = "/".join(parcalar[:2])
    beklenen_tur = BILGI_TURLERI.get(klasor)
    ornek = any(parca.startswith("_ornek-") for parca in parcalar)
    alanlar = onbilgi_oku(metin)
    if alanlar is None:
        if beklenen_tur:
            hatalar.append(f"{yol}: ön bilgi yok ya da okunamıyor (bu klasörde 'tur: {beklenen_tur}' zorunlu)")
        # Takip tabloları, dizin ve ana sayfa ön bilgisiz olabilir. Ham belgeler, maskeli
        # kopyalar (belgeler/maskeli/) ve taslaklar da not değildir; ön bilgi eklenmez.
        elif (
            parcalar[0] in ("10-dosyalar", "20-muvekkiller")
            and not ({"belgeler", "taslaklar"} & set(parcalar[:-1]))
            and p.name not in ("kronoloji.md", "yapilacaklar.md", "masraflar.md")
        ):
            uyarilar.append(f"{yol}: ön bilgi yok")
        return
    tur_ham = alanlar.get("tur", "")
    if bos_deger(tur_ham):
        if beklenen_tur:
            hatalar.append(f"{yol}: 'tur' alanı yok (bu klasörde 'tur: {beklenen_tur}' zorunlu)")
        else:
            uyarilar.append(f"{yol}: 'tur' alanı yok")
        return
    tur = sade(tur_ham)
    if tur != tur_ham:
        hatalar.append(f"{yol}: tur = '{tur_ham}' küçük harfle ve Türkçe harfsiz yazılmalı: {tur}")
    if beklenen_tur and tur != beklenen_tur:
        hatalar.append(f"{yol}: tur = '{tur_ham}' bu klasöre uymuyor; beklenen: {beklenen_tur}")
        tur = beklenen_tur
    elif tur not in (turler if turler is not None else sablon_turleri()):
        uyarilar.append(f"{yol}: bilinmeyen tur '{tur_ham}' (zorunlu alanlar denetlenemedi)")
    for alan in ZORUNLU.get(tur, []):
        deger = alanlar.get(alan)
        if not deger or bos_deger(deger):
            if deger and yer_tutucu(deger) and ornek:
                continue  # _ornek- notları biçim gösterir, yer tutucu taşıyabilir
            ek = f" (yer tutucu: {kirp(deger, 30)})" if deger and yer_tutucu(deger) else ""
            hatalar.append(f"{yol}: zorunlu alan boş veya eksik: {alan}{ek}")
    for alan, degerler in GECERLI.items():
        if alanlar.get(alan) and not bos_deger(alanlar[alan]) and alanlar[alan] not in degerler:
            hatalar.append(
                f"{yol}: {alan} = '{alanlar[alan]}' geçersiz; beklenen: {', '.join(sorted(degerler))}"
            )
    if tur == "emsal" and alanlar.get("dogrulama") == "dogrulandi" and bos_deger(
        alanlar.get("dogrulama_tarihi")
    ):
        hatalar.append(f"{yol}: 'dogrulandi' ama dogrulama_tarihi boş")
    if tur == "emsal" and alanlar.get("dogrulama") == "dogrulanmadi":
        uyarilar.append(f"{yol}: doğrulanmamış emsal")
    kontrol_ham = alanlar.get("kaynak_kontrolu")
    if tur == "konu" and kontrol_ham is not None and not bos_deger(kontrol_ham) and not ornek:
        kontrol = tarih_bul(kontrol_ham)
        bugun = bugun or dt.date.today()
        if kontrol is None:
            uyarilar.append(f"{yol}: kaynak_kontrolu okunamadı ('{kirp(kontrol_ham, 30)}'); YYYY-AA-GG yazın")
        elif (bugun - kontrol).days > KAYNAK_KONTROL_GUN:
            uyarilar.append(
                f"{yol}: kaynak adresleri {KAYNAK_KONTROL_GUN} günden uzun süredir kontrol edilmedi "
                f"(son: {kontrol:%d.%m.%Y}); /bakim ile yeniden kontrol edin"
            )


# ------------------------------------------------------------ kişisel veri

_AYRAC = r"[  .\-]"
_TC_ADAY = re.compile(rf"(?<![\d.,/\-])\d(?:{_AYRAC}?\d){{10}}(?!{_AYRAC}?\d)(?![,/]\d)")
_TC_BITISIK = re.compile(r"(?<!\d)\d{11}(?!\d)")
_TELEFON_ONEKLI = re.compile(
    rf"(?<![\d.,/\-+])(?:(?:\+|00) ?90{_AYRAC}?\(?0?|\(?0){_AYRAC}?\(?5\d{{2}}\)?"
    rf"{_AYRAC}?\d{{3}}{_AYRAC}?\d{{2}}{_AYRAC}?\d{{2}}(?!{_AYRAC}?\d)"
)
_TELEFON_YALIN = re.compile(
    rf"(?<![\d.,/\-+(])\(?5\d{{2}}(?:\){_AYRAC}?|{_AYRAC})\d{{3}}{_AYRAC}\d{{2}}{_AYRAC}?\d{{2}}(?!{_AYRAC}?\d)"
)
_IBAN = re.compile(r"(?<![A-Za-z0-9])TR ?\d{2}(?: ?\d{4}){5} ?\d{2}(?!\d)")
_TARIH_BICIMI = re.compile(r"\d{1,2}[./\-]\d{1,2}[./\-]\d{4}|\d{4}-\d{1,2}-\d{1,2}")
_BINLIK = re.compile(r"\d{1,3}(?:\.\d{3})+")


def kisisel_veri(metin: str) -> list[str]:
    """Metindeki kişisel veri desenlerinin adlarını döndürür (yaygın yazımlar dâhil)."""
    bulunan: list[str] = []
    adaylar = [m.group() for m in _TC_BITISIK.finditer(metin)]
    for m in _TC_ADAY.finditer(metin):
        ham = m.group()
        if not (_TARIH_BICIMI.search(ham) or _BINLIK.fullmatch(ham)):  # tarih ya da binlik ayraçlı tutar değilse
            adaylar.append(re.sub(r"\D", "", ham))
    if any(tc_gecerli(a) for a in adaylar):
        bulunan.append("geçerli bir T.C. kimlik numarası")
    if _TELEFON_ONEKLI.search(metin) or _TELEFON_YALIN.search(metin):
        bulunan.append("cep telefonu numarası")
    for m in _IBAN.finditer(metin):
        if set(re.sub(r"\D", "", m.group())) != {"0"}:
            bulunan.append("IBAN")
            break
    return bulunan


class Ad(NamedTuple):
    desen: "re.Pattern[str]"
    kaynak: str


def ad_listesi() -> list[Ad]:
    """Müvekkil ('ad') ve karşı taraf ('karsi_taraf') adlarını ön bilgiden toplar.

    Yalnızca ön bilgi okunur; 'yerel' dosyaların gövdesi açılmaz. Şablon yer tutucuları,
    etiketli '[ŞİRKET_1]' biçimi, '_ornek-' dosyaları ve 4 karakterden kısa adlar alınmaz.
    """
    kaynaklar: list[tuple[Path, str]] = []
    for p in sorted((KOK / "20-muvekkiller").glob("*.md")):
        kaynaklar.append((p, "ad"))
    for p in sorted((KOK / "10-dosyalar").glob("*/dosya.md")):
        kaynaklar.append((p, "karsi_taraf"))
    adlar: list[Ad] = []
    gorulen: set[str] = set()
    for p, alan in kaynaklar:
        if p.name == "README.md" or any(x.startswith("_ornek-") for x in p.relative_to(KOK).parts):
            continue
        alanlar = onbilgi_dosyadan(p) or {}
        kaynak = "müvekkil notunun ön bilgisi"
        if alan == "karsi_taraf":
            dosya_no = alanlar.get("dosya_no", "")
            kaynak = "dosyanın ön bilgisi"
            if re.fullmatch(r"[0-9]{4}-[0-9]{3}", dosya_no):
                kaynak = f"{dosya_no} numaralı dosyanın ön bilgisi"
        for ad in alanlar.get(alan, "").split(";"):
            ad = " ".join(ad.split())
            if len(ad) < 4 or ad.startswith("[") or "[" in ad and "]" in ad:
                continue
            anahtar = katla(ad)
            if anahtar in gorulen:
                continue
            gorulen.add(anahtar)
            govde = r"\s+".join(re.escape(x) for x in anahtar.split(" "))
            adlar.append(Ad(re.compile(rf"(?<!\w){govde}(?!\w)"), kaynak))
    return adlar


def gizlilik_denetle(p: Path, metin: str, adlar: list[Ad] | None = None) -> None:
    """Anonim bölümlerde kişisel veri HATA, git'te izlenen 50-takip altında UYARI üretir."""
    yol = goreli(p)
    b = bolum(p)
    if b in ANONIM_BOLUMLER:
        liste, yer = hatalar, "anonim bölüm"
    elif b in IZLENEN_BOLUMLER:
        liste, yer = uyarilar, "50-takip git'te izlenir; dosya numarası kullanın"
    else:
        return
    veri_sayfasi = yol in VERI_SAYFALARI
    for tur in kisisel_veri(metin + "\n" + p.name):
        if veri_sayfasi and tur != "geçerli bir T.C. kimlik numarası":
            continue
        liste.append(f"{yol}: {tur} içeriyor ({yer})")
    if veri_sayfasi:
        return
    katli = katla(metin)
    for ad in adlar or []:
        m = ad.desen.search(katli)
        if m:
            satir_no = katli.count("\n", 0, m.start()) + 1
            liste.append(
                f"{yol}: müvekkil veya karşı taraf adı (kaynak: {ad.kaynak}) satır {satir_no} içinde geçiyor ({yer})"
            )


def metin_dosyalari() -> list[Path]:
    """Anonim ve izlenen bölümlerdeki .md dışı metin dosyaları."""
    return sorted(
        p for b in ANONIM_BOLUMLER + IZLENEN_BOLUMLER for p in dosya_yollari(KOK / b)
        if p.suffix.lower() in METIN_UZANTILARI
    )


# --------------------------------------------------------- maskeleme anahtarı

_ANAHTAR_DOSYA = re.compile(r"(?:.*[_\-. ])?anahtar(?:[_\-. (].*)?\.json(?:\..*)?")
_ANAHTAR_KLASOR = re.compile(r"maskeli[_\-. ]?anahtar.*")


def anahtar_adi_mi(ad: str, klasor: bool) -> bool:
    """anahtar.json, tebligat_anahtar.json, anahtar (1).json.bak, Maskeli_Anahtar/ ... (harf duyarsız)."""
    a = katla(unicodedata.normalize("NFC", ad))
    return bool((_ANAHTAR_KLASOR if klasor else _ANAHTAR_DOSYA).fullmatch(a))


def anahtar_denetle() -> None:
    """Maskeleme anahtarı kasanın içinde durmamalı: ajan okuyabilir, yedekle dışarı çıkabilir."""
    for dizin, klasorler, dosyalar in os.walk(KOK, followlinks=False):
        d = Path(dizin)
        for ad in sorted(klasorler + dosyalar):
            p = d / ad
            klasor = ad in klasorler
            anahtar = anahtar_adi_mi(ad, klasor)
            if klasor and (anahtar or atlanan_ad(ad) or bag_mi(p)):
                klasorler.remove(ad)
            if anahtar:
                hatalar.append(
                    f"{goreli(p)}: maskeleme anahtarı kasanın içinde; kasanın ve bulut klasörlerinin dışına taşıyın (docs/maskeleme.md)"
                )


# ---------------------------------------------------------------- bağlantılar

_BAGLANTI = re.compile(r"(?<!!)\[\[([^\]|#\\\n]+)")


def kodsuz(metin: str) -> str:
    """Kod bloklarını ve satır içi kodu çıkarır (içlerindeki [[...]] bağlantı değildir)."""
    metin = re.sub(r"(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$", "", metin)
    return re.sub(r"`[^`\n]*`", "", metin)


def baglanti_denetle(dosyalar: list[Path], metinler: dict[Path, str]) -> None:
    disarida = ("40-sablonlar", ".claude", "docs")
    yollar = {goreli(p)[:-3] for p in dosyalar}
    # Yalın adla bağlanılabilen notlar: şablonlar ve belgeler hedef sayılmaz
    adlar = {p.stem for p in dosyalar if bolum(p) not in disarida}
    tum_dosyalar: set[str] | None = None
    for p in dosyalar:
        if p not in metinler:
            continue
        yol = goreli(p)
        if bolum(p) in disarida or p.name == "AGENTS.md":
            continue
        for m in _BAGLANTI.finditer(kodsuz(metinler[p])):
            ham = m.group(1).strip()
            hedef = ham.strip("/")
            if not hedef:
                continue
            if hedef.lower().endswith(".md"):
                hedef = hedef[:-3]
            elif re.search(r"\.[A-Za-z0-9]{1,5}$", hedef):
                # Belgeye (pdf, udf ...) bağlantı: dosya var mı?
                if tum_dosyalar is None:
                    tum_dosyalar = {goreli(x) for x in dosya_yollari(KOK)}
                if not any(x == hedef or x.endswith("/" + hedef) for x in tum_dosyalar):
                    uyarilar.append(f"{yol}: kopuk bağlantı [[{ham}]]")
                continue
            if "/" in hedef:
                # Klasörlü hedef ('klasor-adi/dosya') yolun sonuyla tam eşleşmeli
                if not any(x == hedef or x.endswith("/" + hedef) for x in yollar):
                    uyarilar.append(f"{yol}: kopuk bağlantı [[{ham}]]")
            elif hedef not in adlar:
                uyarilar.append(f"{yol}: kopuk bağlantı [[{ham}]]")


def dizin_denetle(dosyalar: list[Path], metinler: dict[Path, str]) -> None:
    dizin = KOK / "30-bilgi" / "dizin.md"
    if not dizin.exists():
        uyarilar.append("30-bilgi/dizin.md yok")
        return
    try:
        icerik = metinler[dizin] if dizin in metinler else oku(dizin)
    except (OSError, UnicodeDecodeError):
        return  # okunamadığı ana döngüde bildirildi
    for p in dosyalar:
        yol = goreli(p)
        if yol.startswith(("30-bilgi/emsal/", "30-bilgi/mevzuat/", "30-bilgi/konular/")):
            desen = rf"\[\[(?:[^\]|#\\\n]*/)?{re.escape(p.stem)}(?:\.md)?\s*(?:\]\]|\\?\||#)"
            if not re.search(desen, icerik):
                uyarilar.append(f"{yol}: 30-bilgi/dizin.md içinde yok")


# ------------------------------------------------------------ takip tabloları

class Tablo(NamedTuple):
    satirlar: list[dict[str, str]]  # her satırda ayrıca '_satir' (dosyadaki satır numarası)
    okunamayan: list[tuple[int, str]]  # hücre sayısı başlıkla tutmayan satırlar
    basliklar: list[str]


def _hucreler(satir: str) -> list[str]:
    """Tablo satırını hücrelere böler; '\\|' ve [[hedef|takma]] içindeki çizgi ayırıcı değildir."""
    s = satir.strip()
    s = re.sub(r"\[\[[^\]\n]*\]\]", lambda m: m.group().replace("|", "\x00"), s)
    s = s.replace("\\|", "\x01")
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [h.replace("\x00", "|").replace("\x01", "\\|").strip() for h in s.split("|")]


def _ayirici_mi(hucreler: list[str]) -> bool:
    return any(h for h in hucreler) and all(re.fullmatch(r":?-+:?", h) or not h for h in hucreler)


def tablo_oku(p: Path, *, tek_tablo: bool = False) -> Tablo:
    """Markdown tablosunu okur. Hücre sayısı tutmayan satır atılmaz, 'okunamayan' olarak döner.

    Dosya yoksa boş tablo döner; okunamıyorsa (UTF-8 değil vb.) hata fırlatır.
    """
    try:
        metin = oku(p)
    except FileNotFoundError:
        return Tablo([], [], [])
    return tablo_coz(metin, tek_tablo=tek_tablo)


def tablo_coz(metin: str, *, tek_tablo: bool = False) -> Tablo:
    """Yazılacak satırı da aynı metin üzerinden çözmek için dosya okumadan ayrıştırır."""
    ham = metin.splitlines()
    basliklar: list[str] = []
    ilk_basliklar: list[str] = []
    satirlar: list[dict[str, str]] = []
    okunamayan: list[tuple[int, str]] = []
    for i, satir in enumerate(ham):
        s = satir.strip()
        if not s:
            continue
        cizgili = s.startswith("|")
        if not cizgili:
            # Baştaki çizgisi unutulmuş satır: başlık kadar hücresi varsa yine tablo satırıdır
            if not basliklar or len(re.findall(r"(?<!\\)\|", s)) < len(basliklar) - 1:
                continue
        hucreler = _hucreler(s)
        if _ayirici_mi(hucreler):
            continue
        sonraki = ham[i + 1].strip() if i + 1 < len(ham) else ""
        if cizgili and any(hucreler) and sonraki.startswith("|") and _ayirici_mi(_hucreler(sonraki)):
            if tek_tablo and basliklar:
                raise ValueError("Birden fazla tablo başlığı bulundu.")
            basliklar = hucreler
            ilk_basliklar = ilk_basliklar or hucreler
            continue
        if not basliklar:
            continue
        if not any(hucreler):
            continue  # tümüyle boş satır
        if len(hucreler) != len(basliklar):
            okunamayan.append((i + 1, s))
            continue
        kayit = dict(zip(basliklar, hucreler))
        kayit["_satir"] = str(i + 1)
        satirlar.append(kayit)
    return Tablo(satirlar, okunamayan, ilk_basliklar)


def tablo_satirlari(p: Path) -> list[dict[str, str]]:
    """Geriye dönük kısa yol: yalnızca okunabilen satırlar."""
    return tablo_oku(p).satirlar


_TARIH = re.compile(
    r"(?<!\d)(?:(?P<y1>\d{4})-(?P<a1>\d{1,2})-(?P<g1>\d{1,2})|(?P<g2>\d{1,2})[./](?P<a2>\d{1,2})[./](?P<y2>\d{4}))(?!\d)"
)


def tarih_bul(s: str) -> dt.date | None:
    """Metindeki ilk tarihi bulur: GG.AA.YYYY, G.A.YYYY, GG/AA/YYYY, YYYY-AA-GG."""
    for m in _TARIH.finditer(s or ""):
        y, a, g = (m.group("y1"), m.group("a1"), m.group("g1")) if m.group("y1") else (
            m.group("y2"), m.group("a2"), m.group("g2"))
        try:
            return dt.date(int(y), int(a), int(g))
        except ValueError:
            continue
    return None


def tam_tarih(metin: str) -> dt.date | None:
    """Yalnızca tek tarih kabul et. Nokta ve eğik çizgi aynı tarihte karışmasın."""
    if not _TARIH.fullmatch(metin) or ("." in metin and "/" in metin):
        return None
    return tarih_bul(metin)


def hucre_bos(deger: str) -> bool:
    """Tablo hücresi boş ya da '[hesaplanacak]' gibi yer tutucu mu?"""
    d = (deger or "").strip().strip("`").strip()
    return d in ("", "-", "–", "—", "?") or yer_tutucu(d)


def durum_coz(deger: str, gecerli: tuple[str, ...]) -> tuple[str, bool]:
    """(sadeleştirilmiş durum, tanımlı mı) döndürür."""
    d = sade(deger)
    return d, d in gecerli


def mahkeme_bicimi(deger: str | None) -> str | None:
    """Mahkeme hücresi 'Yer [N.] Tür Mahkemesi' biçiminde değilse sorunu döndürür.

    Sütun hiç yoksa (eski tablo) denetlenmez. Biçim, izinli hakim listeleriyle
    eşleştirmede adliyeyi ve mahkemeyi tahminsiz bulmak içindir.
    """
    if deger is None:
        return None
    if hucre_bos(deger):
        return "mahkeme yazılmamış"
    d = sade(deger).rstrip(".")
    kelimeler = d.split()
    if len(kelimeler) < 3 or not kelimeler[0][0].isalpha() or not d.endswith(_MAHKEME_SONU):
        return (
            f"mahkeme adı '{kirp(deger, 40)}' tam yazılmamış; "
            "yer, numara ve türle yazın: 'Bakırköy 8. Asliye Ceza Mahkemesi'"
        )
    return None


def eksik_sutunlar(t: Tablo, beklenen: tuple[str, ...]) -> list[str]:
    if not t.basliklar:
        return []
    return [b for b in beklenen if b not in t.basliklar]


def _tablo_ac(ad: str) -> Tablo | None:
    yol = f"50-takip/{ad}"
    try:
        t = tablo_oku(KOK / "50-takip" / ad)
    except UnicodeDecodeError:
        ileti = f"{yol}: UTF-8 değil, denetlenemedi"
        if ileti not in hatalar:
            hatalar.append(ileti)
        return None
    except OSError as e:
        ileti = f"{yol}: okunamadı ({e.__class__.__name__})"
        if ileti not in hatalar:
            hatalar.append(ileti)
        return None
    for no, metin in t.okunamayan:
        hatalar.append(f"{yol}: okunamayan satır {no} (hücre sayısı başlıkla tutmuyor): {kirp(metin)}")
    return t


def sure_denetle(bugun: dt.date) -> None:
    t = _tablo_ac("sureler.md")
    if t is not None:
        eksik = eksik_sutunlar(t, SURE_SUTUNLARI)
        if eksik:
            hatalar.append(f"50-takip/sureler.md: beklenen sütun yok: {', '.join(eksik)}")
        ornekler = 0
        for satir in t.satirlar:
            if ornek_mi(satir):
                ornekler += 1
                continue
            ad = f"{satir.get('Dosya', '?')} / {satir.get('İşlem', '?')}"
            durum, tanimli = durum_coz(satir.get("Durum", ""), SURE_DURUMLARI)
            if not tanimli:
                hatalar.append(
                    f"süre: {ad}: tanımsız durum '{satir.get('Durum', '')}' (satır {satir['_satir']}); "
                    f"beklenen: {', '.join(SURE_DURUMLARI)}"
                )
            elif durum != "acik":
                continue
            # Tanımsız durumlu satır, süre gözden kaçmasın diye açık sayılır
            dayanak_yok = hucre_bos(satir.get("Dayanak", ""))
            if dayanak_yok:
                uyarilar.append(f"süre: {ad}: dayanak yazılmamış")
            onayli = dogrulanmis(satir.get("Doğrulama", ""))
            if not onayli:
                uyarilar.append(f"süre: {ad}: doğrulanmamış")
            son_ham = satir.get("Son gün", "")
            son = tarih_bul(son_ham)
            if son is None and hucre_bos(son_ham):
                ek = "; süre ve dayanağı avukat teyit edecek" if dayanak_yok else ""
                uyarilar.append(f"süre: {ad}: son gün hesaplanmamış{ek}")
            elif son is None:
                uyarilar.append(
                    f"süre: {ad}: son gün okunamadı ('{kirp(son_ham, 40)}'); GG.AA.YYYY biçiminde yazın"
                )
            elif son < bugun and onayli:
                hatalar.append(f"süre: {ad}: son gün {son:%d.%m.%Y} GEÇMİŞ ve durum hâlâ 'acik'")
            elif son < bugun:
                uyarilar.append(
                    f"süre: {ad}: doğrulanmamış aday son gün geçmiş ({son:%d.%m.%Y}); avukat teyit etmeli"
                )
            elif (son - bugun).days <= 3:
                uyarilar.append(f"süre: {ad}: son gün {son:%d.%m.%Y} ({(son - bugun).days} gün kaldı)")
        if ornekler:
            uyarilar.append(
                f"50-takip/sureler.md: şablonun '(örnek)' satırı duruyor ({ornekler}); gerçek kayıt sayılmadı, /kurulum ile kaldırılır"
            )
    t = _tablo_ac("durusmalar.md")
    if t is not None:
        eksik = eksik_sutunlar(t, DURUSMA_SUTUNLARI)
        if eksik:
            hatalar.append(f"50-takip/durusmalar.md: beklenen sütun yok: {', '.join(eksik)}")
        ornekler = 0
        for satir in t.satirlar:
            if ornek_mi(satir):
                ornekler += 1
                continue
            dosya = satir.get("Dosya", "?")
            durum, tanimli = durum_coz(satir.get("Durum", ""), DURUSMA_DURUMLARI)
            if not tanimli:
                hatalar.append(
                    f"duruşma: {dosya}: tanımsız durum '{satir.get('Durum', '')}' (satır {satir['_satir']}); "
                    f"beklenen: {', '.join(DURUSMA_DURUMLARI)}"
                )
            elif durum != "planli":
                continue
            mahkeme_sorunu = mahkeme_bicimi(satir.get("Mahkeme"))
            if mahkeme_sorunu:
                uyarilar.append(f"duruşma: {dosya}: {mahkeme_sorunu} (satır {satir['_satir']})")
            ham = satir.get("Tarih", "")
            gun = tarih_bul(ham)
            if gun is None:
                uyarilar.append(f"duruşma: {dosya}: tarih okunamadı ('{kirp(ham, 40)}'); GG.AA.YYYY biçiminde yazın")
            elif gun < bugun:
                uyarilar.append(f"duruşma: {dosya}: {gun:%d.%m.%Y} geçmiş ama durum 'planli'")
        if ornekler:
            uyarilar.append(
                f"50-takip/durusmalar.md: şablonun '(örnek)' satırı duruyor ({ornekler}); gerçek kayıt sayılmadı, /kurulum ile kaldırılır"
            )


# ------------------------------------------------------------------------ ana

def denetim_metni(p: Path, kunyeler: dict[Path, tuple[Path | None, str]]) -> str | None:
    """Notu gizlilik düzeyine göre okur; ham ve sınıflanmamış belgeleri açmaz."""
    parcalar = p.relative_to(KOK).parts
    bolum_adi = katla(parcalar[0])
    if bolum_adi == "00-gelen":
        return None
    if bolum_adi == "20-muvekkiller":
        return onbilgi_metni(p) or ""
    if bolum_adi != "10-dosyalar" or len(parcalar) == 2 and p.name == "README.md":
        return oku(p)
    if any(katla(a) in ("belgeler", "taslaklar") for a in parcalar[1:-1]):
        return None
    d = KOK / parcalar[0]
    dosya_bulundu = False
    for ad in parcalar[1:-1]:
        d /= ad
        if d not in kunyeler:
            kunye = dosya_kunyesi(d)
            metin = onbilgi_metni(kunye) if kunye is not None else None
            kunyeler[d] = kunye, gizlilik_duzeyi(metin)
        kunye, duzey = kunyeler[d]
        if kunye is None:
            continue
        dosya_bulundu = True
        if duzey == "yerel":
            return (onbilgi_metni(p) or "") if p == kunye else None
    return oku(p) if dosya_bulundu else None


def _tarih_arg(s: str) -> dt.date:
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"tarih YYYY-AA-GG biçiminde olmalı: {s}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Avukat İkinci Beyni denetimi")
    ap.add_argument("--bugun", type=_tarih_arg, help="Süre kontrolü için tarih (YYYY-AA-GG); varsayılan bugün")
    args = ap.parse_args()
    bugun = args.bugun or dt.date.today()
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(errors="replace")  # dar kodlamalı uçbirimde çökme
        except (AttributeError, ValueError):
            pass

    dosyalar = md_dosyalari()
    metinler: dict[Path, str] = {}
    kunyeler: dict[Path, tuple[Path | None, str]] = {}
    for p in dosyalar:
        try:
            metin = denetim_metni(p, kunyeler)
            if metin is not None:
                metinler[p] = metin
        except UnicodeDecodeError:
            hatalar.append(f"{goreli(p)}: UTF-8 değil, denetlenemedi")
        except OSError as e:
            hatalar.append(f"{goreli(p)}: okunamadı ({e.__class__.__name__})")
    try:
        adlar = ad_listesi()
    except OSError:
        adlar = []
    turler = sablon_turleri()
    for p in dosyalar:
        if p in metinler:
            onbilgi_denetle(p, metinler[p], turler, bugun)
            gizlilik_denetle(p, metinler[p], adlar)
    for p in metin_dosyalari():
        try:
            gizlilik_denetle(p, oku(p), adlar)
        except UnicodeDecodeError:
            hatalar.append(f"{goreli(p)}: UTF-8 değil, denetlenemedi")
        except OSError as e:
            hatalar.append(f"{goreli(p)}: okunamadı ({e.__class__.__name__})")
    anahtar_denetle()
    baglanti_denetle(dosyalar, metinler)
    dizin_denetle(dosyalar, metinler)
    sure_denetle(bugun)

    print(f"{len(metinler)} not denetlendi ({bugun:%d.%m.%Y}).")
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

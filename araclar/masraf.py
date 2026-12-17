#!/usr/bin/env python3
"""Dosyanın masraf defterini (masraflar.md) okuyup avans, harcama ve bakiyeyi hesapla.

    python3 araclar/masraf.py 10-dosyalar/<dosya>             # bakiye ve uyarılar
    python3 araclar/masraf.py 10-dosyalar/<dosya> --dokum     # müvekkil hesap dökümü taslağı
    python3 araclar/masraf.py --tum                           # defteri olan bütün dosyalar
    python3 araclar/masraf.py --tum --esik 500                # bakiyesi 500 TL'nin altına düşenler

Yalnızca dosya kartının ön bilgisini ve masraflar.md tablosunu okur; hiçbir dosyaya yazmaz,
ağa çıkmaz. Tutarlar kuruş olarak tamsayıyla toplanır. Avukatlık ücreti, vergi ve makbuz
hesabı yapılmaz. Yerel veya gizliliği belirsiz dosyalar açılmaz.
Çıkış kodları: 0 bulgu yok, 1 incelenecek kayıt var, 2 defter okunamadı veya başlatılamadı.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle as d

DEFTER = "masraflar.md"
SUTUNLAR = ("Tarih", "Tür", "Açıklama", "Tutar", "Belge")
TURLER = ("avans", "masraf", "iade")
ACIL, EKSIK, INCELE = range(3)
ETIKET = ("ÖNCELİKLİ", "EKSİK", "İNCELE")
# 1.250,50 · 1250,50 · 1250 · 1.250 (binlik nokta, kuruş virgül; en çok iki kuruş hanesi)
_TUTAR = re.compile(r"(?P<lira>\d{1,3}(?:\.\d{3})+|\d+)(?:,(?P<kurus>\d{1,2}))?")
_PARA_BIRIMI = re.compile(r"^(?:₺|TL|TRY)\s*|\s*(?:₺|TL|TRY)$", re.I)
UYARI = "Taslak hesaptır. Tutarları makbuz ve dekontlarla avukat karşılaştırmalıdır."


class Problem(Exception):
    """Defter veya dosya açılamadı (çıkış kodu 2)."""


def tutar_oku(deger: str) -> int | None:
    """'1.250,50' gibi TL tutarını kuruşa çevirir. Belirsiz veya eksi tutarda None döner."""
    s = (deger or "").strip().strip("`").strip()
    s = _PARA_BIRIMI.sub("", s).replace("\u00a0", " ").strip()
    m = _TUTAR.fullmatch(s)
    if not m:
        return None
    lira = int(m["lira"].replace(".", ""))
    kurus = int((m["kurus"] or "0").ljust(2, "0"))
    return lira * 100 + kurus


def tl(kurus: int) -> str:
    """Kuruşu Türkçe biçimde yazar: 125050 -> '1.250,50 TL'."""
    isaret = "-" if kurus < 0 else ""
    lira, kalan = divmod(abs(kurus), 100)
    return f"{isaret}{lira:,}".replace(",", ".") + f",{kalan:02d} TL"


class Defter:
    def __init__(self, klasor: Path, bugun: dt.date, esik: int | None = None):
        self.klasor = d.KOK / klasor
        try:
            parcalar = self.klasor.relative_to(d.KOK).parts
        except ValueError:
            raise Problem("Klasör kasanın içinde olmalı.") from None
        if len(parcalar) != 2 or parcalar[0] != "10-dosyalar" or parcalar[1] in (".", ".."):
            raise Problem("Klasör 10-dosyalar/<dosya> biçiminde olmalı.")
        if self.klasor.is_symlink() or not self.klasor.is_dir():
            raise Problem("Dosya klasörü bulunamadı veya simgesel bağ.")
        kart = d.dosya_kunyesi(self.klasor)
        if not kart:
            raise Problem("Dosya kartı (dosya.md) bulunamadı.")
        on = d.onbilgi_metni(kart)
        if not on or d.gizlilik_duzeyi(on) == "yerel":
            raise PermissionError("Yerel veya gizliliği belirsiz dosya açılmaz.")
        bilgi = d.onbilgi_oku(on)
        if not bilgi or bilgi.get("tur") != "dosya" or d.hucre_bos(bilgi.get("dosya_no", "")):
            raise Problem("Dosya kartında tur: dosya ve dosya_no olmalı.")
        self.numara = d.sade(bilgi["dosya_no"])
        self.durum = d.sade(bilgi.get("durum", ""))
        self.ornek = self.klasor.name.startswith("_ornek-")
        self.bugun = bugun
        self.esik = esik
        self.bulgular: list[tuple[int, int, str]] = []
        self.kayitlar: list[tuple[dt.date, str, str, int]] = []
        self.toplam = dict.fromkeys(TURLER, 0)
        yol = self.klasor / DEFTER
        try:
            metin = d.oku(yol)
        except FileNotFoundError:
            raise FileNotFoundError(f"{DEFTER} yok. 40-sablonlar/notlar/{DEFTER} şablonundan açın.") from None
        except (OSError, UnicodeDecodeError):
            raise Problem(f"{DEFTER} okunamadı (UTF-8 metin olmalı, simgesel bağ olmamalı).") from None
        try:
            t = d.tablo_coz(metin, tek_tablo=True)
        except ValueError:
            raise Problem(f"{DEFTER} içinde birden fazla tablo var.") from None
        if any(t.basliklar.count(s) != 1 for s in SUTUNLAR):
            raise Problem(f"{DEFTER} tablosunun başlıkları: " + " | ".join(SUTUNLAR))
        for no, _ in t.okunamayan:
            self.bildir(no, "Hücre sayısı başlıkla tutmuyor; satır hesaba katılmadı.", EKSIK)
        for satir in t.satirlar:
            self.satir(satir)

    @property
    def bakiye(self) -> int:
        return self.toplam["avans"] - self.toplam["masraf"] - self.toplam["iade"]

    @property
    def eksik(self) -> bool:
        return any(derece == EKSIK for derece, _, _ in self.bulgular)

    def bildir(self, no: int, mesaj: str, derece: int) -> None:
        self.bulgular.append((derece, no, mesaj))

    def satir(self, satir: dict[str, str]) -> None:
        no = int(satir["_satir"])
        hucreler = [satir[s] for s in SUTUNLAR]
        if all(d.hucre_bos(h) for h in hucreler):
            return  # şablondaki boş satır
        gun = d.tam_tarih(satir["Tarih"].strip().strip("`").strip())
        tur = d.sade(satir["Tür"].strip().strip("`"))
        tutar = tutar_oku(satir["Tutar"])
        hata = []
        if not gun:
            hata.append("tarih GG.AA.YYYY biçiminde değil")
        if tur not in TURLER:
            hata.append("tür avans, masraf veya iade değil")
        if tutar is None:
            hata.append("tutar 1.250,50 biçiminde değil")
        elif tutar == 0:
            hata.append("tutar sıfır")
        if d.hucre_bos(satir["Açıklama"]):
            hata.append("açıklama boş")
        if hata:
            self.bildir(no, "Satır hesaba katılmadı: " + ", ".join(hata) + ".", EKSIK)
            return
        if gun > self.bugun:
            self.bildir(no, "İleri tarihli kayıt. Tarihi kontrol edin.", INCELE)
        self.toplam[tur] += tutar
        self.kayitlar.append((gun, tur, satir["Açıklama"].strip(), tutar))

    def degerlendir(self) -> None:
        if not self.kayitlar and not self.bulgular:
            self.bildir(0, "Defterde kayıt yok.", INCELE)
            return
        if self.eksik:
            self.bildir(0, "Okunamayan satır var; bakiye eksik hesaplanmış olabilir.", ACIL)
        if self.bakiye < 0:
            self.bildir(0, f"Harcama ve iade alınan avansı {tl(-self.bakiye)} aşıyor. "
                           "Müvekkilden ek avans istenmesi gerekebilir.", ACIL)
        elif self.esik is not None and self.toplam["avans"] and self.bakiye < self.esik:
            self.bildir(0, f"Kalan avans {tl(self.esik)} eşiğinin altında.", INCELE)
        if self.durum == "kapali" and self.bakiye:
            self.bildir(0, "Kapalı dosyada bakiye sıfır değil. Hesabın kapatılmasını kontrol edin.", ACIL)

    def ozet(self) -> str:
        return (f"Alınan avans {tl(self.toplam['avans'])} · Harcanan {tl(self.toplam['masraf'])} · "
                f"İade {tl(self.toplam['iade'])} · Bakiye {tl(self.bakiye)}")

    def dokum(self) -> str:
        """Müvekkile gönderilebilecek döküm taslağı (Markdown). Belge yolları yazılmaz."""
        satirlar = [
            f"# Masraf hesap dökümü: {self.numara}",
            "",
            f"Döküm tarihi: {self.bugun:%d.%m.%Y}. **Taslaktır;** avukat kontrol etmeden gönderilmez.",
            "",
            "| Tarih | İşlem | Açıklama | Alınan | Harcanan veya iade |",
            "|---|---|---|---:|---:|",
        ]
        ad = {"avans": "Avans", "masraf": "Masraf", "iade": "İade"}
        for gun, tur, aciklama, tutar in sorted(self.kayitlar, key=lambda k: k[0]):
            alinan, cikan = (tl(tutar), "") if tur == "avans" else ("", tl(tutar))
            satirlar.append(f"| {gun:%d.%m.%Y} | {ad[tur]} | {aciklama} | {alinan} | {cikan} |")
        cikan = self.toplam["masraf"] + self.toplam["iade"]
        satirlar.append(f"| | | **Toplam** | **{tl(self.toplam['avans'])}** | **{tl(cikan)}** |")
        satirlar.append("")
        if self.bakiye > 0:
            durum = f"{tl(self.bakiye)} kullanılmamış avans müvekkil lehine kalmıştır."
        elif self.bakiye < 0:
            durum = f"Yapılan masraflar alınan avansı {tl(-self.bakiye)} aşmıştır."
        else:
            durum = "Alınan avans ile yapılan masraf ve iadeler eşittir."
        satirlar += [f"**Bakiye:** {durum}", ""]
        return "\n".join(satirlar)


def tum_defterler(bugun: dt.date, esik: int | None) -> tuple[list[Defter], dict[str, int]]:
    """10-dosyalar altındaki defterleri tarar; açılamayanları nedenine göre sayar."""
    sayac = {"yerel": 0, "okunamayan": 0}
    defterler = []
    kok = d.KOK / "10-dosyalar"
    try:
        klasorler = sorted(p for p in kok.iterdir() if p.is_dir() and not p.is_symlink())
    except OSError:
        raise Problem("10-dosyalar klasörü okunamadı.") from None
    for k in klasorler:
        if not (k / DEFTER).exists():
            continue
        try:
            defter = Defter(k.relative_to(d.KOK), bugun, esik)
        except PermissionError:
            sayac["yerel"] += 1
            continue
        except (Problem, OSError, ValueError):
            sayac["okunamayan"] += 1
            continue
        defter.degerlendir()
        defterler.append(defter)
    return defterler, sayac


def _esik(deger: str) -> int:
    tutar = tutar_oku(deger)
    if tutar is None:
        raise argparse.ArgumentTypeError("eşik 500 veya 1.250,50 biçiminde olmalı")
    return tutar


def main() -> int:
    ap = argparse.ArgumentParser(description="Dosya masraf defteri: avans, harcama, iade ve bakiye")
    ap.add_argument("klasor", nargs="?", type=Path, help="10-dosyalar/<dosya>")
    ap.add_argument("--tum", action="store_true", help="Defteri olan bütün dosyaları özetle")
    ap.add_argument("--dokum", action="store_true", help="Müvekkil hesap dökümü taslağını yaz (ekrana)")
    ap.add_argument("--esik", type=_esik, help="Kalan avans bu tutarın altındaysa uyar (TL)")
    ap.add_argument("--bugun", type=dt.date.fromisoformat, help="Kontrol tarihi (YYYY-AA-GG)")
    args = ap.parse_args()
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    bugun = args.bugun or dt.date.today()
    if args.tum == bool(args.klasor) or (args.tum and args.dokum):
        print("Bir dosya klasörü ya da --tum verin; --dokum yalnızca tek dosyayla çalışır.", file=sys.stderr)
        return 2
    if args.tum:
        try:
            defterler, sayac = tum_defterler(bugun, args.esik)
        except Problem as e:
            print(e, file=sys.stderr)
            return 2
        print(f"Masraf defterleri ({bugun:%d.%m.%Y})")
        bulgu = False
        for df in defterler:
            etiket = " (kurgusal örnek)" if df.ornek else ""
            print(f"{df.numara}{etiket} | {df.durum or 'durum yok'} | {df.ozet()}")
            for derece, no, mesaj in sorted(df.bulgular):
                konum = f" satır {no} |" if no else ""
                print(f"  {ETIKET[derece]} |{konum} {mesaj}")
                bulgu = True
        if not defterler:
            print("Masraf defteri olan dosya bulunamadı.")
        if sayac["yerel"]:
            print(f"Yerel veya gizliliği belirsiz {sayac['yerel']} dosya açılmadı.")
        if sayac["okunamayan"]:
            print(f"Defteri okunamayan {sayac['okunamayan']} dosya var; tek tek çalıştırıp nedenine bakın.")
            bulgu = True
        print(UYARI)
        return int(bulgu)
    try:
        defter = Defter(args.klasor, bugun, args.esik)
    except PermissionError as e:
        print(f"Açılmadı: {e}", file=sys.stderr)
        return 2
    except (Problem, OSError, ValueError) as e:
        print(f"Defter okunamadı: {e}", file=sys.stderr)
        return 2
    defter.degerlendir()
    if args.dokum:
        if defter.eksik or not defter.kayitlar:
            for derece, no, mesaj in sorted(defter.bulgular):
                konum = f" satır {no} |" if no else ""
                print(f"{ETIKET[derece]} |{konum} {mesaj}", file=sys.stderr)
            neden = "okunamayan satırları düzeltin" if defter.eksik else "deftere kayıt ekleyin"
            print(f"Döküm hazırlanmadı. Önce {neden}.", file=sys.stderr)
            return 1
        print(defter.dokum())
        print(f"> {UYARI}")
        return 0
    print(f"Masraf defteri: {defter.numara} ({bugun:%d.%m.%Y})")
    print(defter.ozet())
    for derece, no, mesaj in sorted(defter.bulgular):
        konum = f" satır {no} |" if no else ""
        print(f"{ETIKET[derece]} |{konum} {mesaj}")
    print(UYARI)
    return int(bool(defter.bulgular))


if __name__ == "__main__":
    raise SystemExit(main())

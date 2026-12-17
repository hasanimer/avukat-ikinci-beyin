#!/usr/bin/env python3
"""Yaklaşan duruşmaların hazırlık durumunu listele, tek duruşma için hazırlık özeti çıkar.

    python3 araclar/durusma_hazirlik.py --liste                      # 14 gün içindeki planlı duruşmalar
    python3 araclar/durusma_hazirlik.py --liste --gun 7
    python3 araclar/durusma_hazirlik.py --dosya 2026-014             # dosyanın sıradaki planlı duruşması
    python3 araclar/durusma_hazirlik.py --dosya 2026-014 --tarih 12.03.2026

50-takip/durusmalar.md ve sureler.md tablolarını, dosya kartının ön bilgisini, yapilacaklar.md,
kronoloji.md ve notlar/ altındaki duruşma notlarını okur. Hiçbir dosyaya yazmaz, ağa çıkmaz.
Yerel veya gizliliği belirsiz dosyalar açılmaz. Özet taslaktır; hukuki değerlendirme yapmaz.
Çıkış kodları: 0 bulgu yok, 1 incelenecek bulgu var, 2 başlatılamadı.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path, PurePosixPath
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle as d

ACIL, EKSIK, INCELE = range(3)
ETIKET = ("ÖNCELİKLİ", "EKSİK", "İNCELE")
UYARI = "Taslak özettir. Kayıtları UYAP ve dosyadaki belgelerle avukat karşılaştırmalıdır."
KRONOLOJI_SATIRI = 5
HAZIRLIK_SORULARI = ("Sunulacak beyan ve belgeler", "Karşı tarafın muhtemel talepleri ve cevabımız")
_NUMARA = re.compile(r"\d{4}-\d{3,}")
_SON_GUN = re.compile(r"son gün:\s*([^;)]+)", re.I)
_ETIKETLI = re.compile(r"^[-*]\s+([^:]{1,80}):\s*(.*)$")


class Problem(Exception):
    """Kayıt veya dosya açılamadı (çıkış kodu 2)."""


class Durusma(NamedTuple):
    satir: int
    gun: dt.date | None
    saat: str
    numara: str | None
    mahkeme: str
    islem: str
    hazirlik: str
    durum: str
    tanimli: bool
    ornek: bool

    @property
    def baslik(self) -> str:
        gun = f"{self.gun:%d.%m.%Y}" if self.gun else "tarih okunamadı"
        return f"{gun} {self.saat}".strip()


def numara(metin: str) -> str | None:
    m = _NUMARA.search(metin or "")
    return m.group() if m else None


def _govde(metin: str) -> str:
    if metin.startswith("---\n"):
        son = metin.find("\n---\n", 3)
        if son != -1:
            return metin[son + 5:]
    return metin


def bolumler(metin: str) -> dict[str, list[str]]:
    """'## ' başlıklarını sadeleştirilmiş adla satır listelerine böler."""
    sonuc: dict[str, list[str]] = {}
    ad = ""
    for satir in _govde(metin).splitlines():
        if satir.startswith("## "):
            ad = d.sade(satir[3:])
            sonuc.setdefault(ad, [])
        elif ad:
            sonuc[ad].append(satir)
    return sonuc


def bolum(metin: str, bas: str) -> list[str]:
    for ad, satirlar in bolumler(metin).items():
        if ad.startswith(d.sade(bas)):
            return satirlar
    return []


def dolu_mu(satir: str) -> bool:
    """Şablon etiketi, alıntı veya yer tutucu dışında bir şey yazılmış mı?"""
    s = satir.strip()
    if not s or s.startswith((">", "<!--", "|")):
        return False
    s = re.sub(r"^[-*]\s*(\[[ xX]\]\s*)?", "", s)
    m = re.fullmatch(r"([^:]{1,80}):\s*(.*)", s)
    deger = m.group(2) if m else s
    return not d.hucre_bos(deger)


def madde(satirlar: list[str], etiket: str) -> list[str]:
    """'- Etiket: değer' maddesinin değerini ve girintili alt maddelerini döndürür."""
    for i, satir in enumerate(satirlar):
        m = _ETIKETLI.match(satir)
        if not m or d.sade(m.group(1)) != d.sade(etiket):
            continue
        sonuc = [m.group(2).strip()]
        for alt in satirlar[i + 1:]:
            if not alt.strip():
                continue
            if alt[:1] not in (" ", "\t"):
                break
            sonuc.append(re.sub(r"^\s*[-*]\s*", "", alt).strip())
        return [s for s in sonuc if s and not d.hucre_bos(s)]
    return []


def durusmalar(bulgular: list) -> list[Durusma]:
    yol = d.KOK / "50-takip" / "durusmalar.md"
    try:
        t = d.tablo_oku(yol)
    except (OSError, UnicodeDecodeError):
        raise Problem("50-takip/durusmalar.md okunamadı (UTF-8 metin olmalı, simgesel bağ olmamalı).") from None
    eksik = d.eksik_sutunlar(t, d.DURUSMA_SUTUNLARI)
    if not t.basliklar or eksik:
        raise Problem("50-takip/durusmalar.md tablosunda Tarih, Dosya ve Durum sütunları olmalı.")
    for no, _ in t.okunamayan:
        bulgular.append((EKSIK, f"durusmalar.md satır {no}: hücre sayısı başlıkla tutmuyor; bu duruşma değerlendirilmedi."))
    sonuc = []
    for s in t.satirlar:
        durum, tanimli = d.durum_coz(s.get("Durum", ""), d.DURUSMA_DURUMLARI)
        sonuc.append(Durusma(
            int(s["_satir"]), d.tarih_bul(s.get("Tarih", "")), s.get("Saat", "").strip(),
            numara(s.get("Dosya", "")), s.get("Mahkeme", "").strip(), s.get("İşlem", "").strip(),
            s.get("Hazırlık notu", "").strip(), durum, tanimli, d.ornek_mi(s),
        ))
    return sonuc


def dosya_dizini() -> dict[str, list[Path]]:
    """Dosya numarasından klasörlere; kartı okunamayan klasör atlanır."""
    kok = d.KOK / "10-dosyalar"
    try:
        adaylar = sorted(p for p in kok.iterdir() if p.is_dir() and not p.is_symlink())
    except OSError:
        raise Problem("10-dosyalar klasörü okunamadı.") from None
    dizin: dict[str, list[Path]] = {}
    for k in adaylar:
        kart = d.dosya_kunyesi(k)
        bilgi = d.onbilgi_dosyadan(kart) if kart else None
        no = numara(bilgi.get("dosya_no", "")) if bilgi and bilgi.get("tur") == "dosya" else None
        if no:
            dizin.setdefault(no, []).append(k)
    return dizin


def klasor_bul(dizin: dict[str, list[Path]], dur: Durusma) -> Path:
    adaylar = [k for k in dizin.get(dur.numara or "", []) if k.name.startswith("_ornek-") == dur.ornek]
    if not adaylar:
        raise Problem(f"{dur.numara} numaralı dosya klasörü bulunamadı.")
    if len(adaylar) > 1:
        raise Problem(f"{dur.numara} numarası birden fazla dosya kartında yazılı.")
    return adaylar[0]


def gizlilik_kontrol(klasor: Path) -> None:
    kart = d.dosya_kunyesi(klasor)
    try:
        on = d.onbilgi_metni(kart) if kart else None
    except OSError:
        on = None
    if not on or d.gizlilik_duzeyi(on) == "yerel":
        raise PermissionError("Yerel veya gizliliği belirsiz dosya açılmaz.")


def not_yolu(dur: Durusma, klasor: Path) -> tuple[str, Path | None]:
    ham = dur.hazirlik.strip().strip("`").strip()
    if d.hucre_bos(ham):
        if not dur.gun:
            return "", None
        ham = f"notlar/{dur.gun:%Y-%m-%d}-durusma.md"
    p = PurePosixPath(ham)
    if p.is_absolute() or ".." in p.parts or p.suffix != ".md" or "\\" in ham:
        return ham, None
    return ham, klasor.joinpath(*p.parts)


def not_durumu(dur: Durusma, klasor: Path) -> tuple[str, str]:
    """(gösterilecek yol, durum): hazır, yok, boş, okunamadı, yol geçersiz."""
    ham, yol = not_yolu(dur, klasor)
    if yol is None:
        return ham, "yol geçersiz" if ham else "yok"
    try:
        metin = d.oku(yol)
    except FileNotFoundError:
        return ham, "yok"
    except (OSError, UnicodeDecodeError):
        return ham, "okunamadı"
    return ham, "hazır" if any(dolu_mu(s) for s in bolum(metin, "Hazırlık")) else "boş"


def liste(bugun: dt.date, gun: int) -> tuple[list[str], bool]:
    bulgular: list = []
    kayitlar = durusmalar(bulgular)
    dizin = dosya_dizini()
    son = bugun + dt.timedelta(days=gun)
    satirlar = [f"Planlı duruşmalar ({bugun:%d.%m.%Y} - {son:%d.%m.%Y})"]
    ornek = 0
    yerel = 0
    for dur in sorted(kayitlar, key=lambda k: (k.gun or dt.date.min, k.saat)):
        if dur.ornek:
            ornek += 1
            continue
        if dur.tanimli and dur.durum != "planli":
            continue
        konum = f"satır {dur.satir}"
        if not dur.tanimli:
            bulgular.append((INCELE, f"{konum}: tanımsız durum; duruşma planlı sayılıp listelendi."))
        if dur.gun is None:
            bulgular.append((EKSIK, f"{konum}: tarih okunamadı ({dur.numara or 'dosya numarası yok'})."))
            continue
        if dur.gun < bugun:
            bulgular.append((ACIL, f"{konum}: {dur.gun:%d.%m.%Y} tarihli duruşma hâlâ planlı görünüyor; durumunu güncelleyin."))
            continue
        if dur.gun > son:
            continue
        try:
            klasor = klasor_bul(dizin, dur)
            gizlilik_kontrol(klasor)
            yol, durum = not_durumu(dur, klasor)
        except PermissionError:
            yerel += 1
            satirlar.append(f"{dur.baslik} | {dur.numara} | {dur.islem} | yerel dosya; hazırlığı elle kontrol edin")
            continue
        except Problem as e:
            bulgular.append((EKSIK, f"{konum}: {e}"))
            satirlar.append(f"{dur.baslik} | {dur.numara or '?'} | {dur.islem} | dosya bulunamadı")
            continue
        aciklama = "hazırlık notu hazır" if durum == "hazır" else f"hazırlık notu {durum}"
        if yol and durum != "yol geçersiz":
            aciklama += f" (`{yol}`)"
        satirlar.append(f"{dur.baslik} | {dur.numara} | {dur.islem} | {aciklama}")
        if durum != "hazır":
            bulgular.append((EKSIK, f"{dur.gun:%d.%m.%Y} {dur.numara}: hazırlık notu {durum}."))
    if len(satirlar) == 1:
        satirlar.append("Bu aralıkta planlı duruşma yok.")
    for derece, mesaj in sorted(bulgular):
        satirlar.append(f"{ETIKET[derece]} | {mesaj}")
    if yerel:
        satirlar.append(f"Yerel veya gizliliği belirsiz {yerel} dosya açılmadı.")
    if ornek:
        satirlar.append(f"Şablonla gelen {ornek} örnek satır atlandı; /kurulum ile kaldırılır.")
    satirlar.append(UYARI)
    return satirlar, bool(bulgular)


class Ozet:
    def __init__(self, no: str, bugun: dt.date, tarih: dt.date | None = None):
        self.bugun = bugun
        self.bulgular: list = []
        kayitlar = [k for k in durusmalar(self.bulgular) if k.numara == no]
        gercek = [k for k in kayitlar if not k.ornek]
        kayitlar = gercek or kayitlar
        if tarih:
            secilen = [k for k in kayitlar if k.gun == tarih]
            if not secilen:
                raise Problem(f"{tarih:%d.%m.%Y} tarihinde {no} dosyasına ait duruşma kaydı yok.")
            if len(secilen) > 1:
                raise Problem("Aynı gün için birden fazla kayıt var; durusmalar.md tablosunu düzeltin.")
        else:
            secilen = sorted(
                (k for k in kayitlar if k.durum == "planli" and k.gun and k.gun >= bugun),
                key=lambda k: (k.gun, k.saat),
            )
            if not secilen:
                raise Problem(f"{no} dosyasının bugünden sonra planlı duruşması yok. Geçmiş duruşma için --tarih verin.")
        self.dur = secilen[0]
        self.klasor = klasor_bul(dosya_dizini(), self.dur)
        gizlilik_kontrol(self.klasor)
        self.no = no

    def bildir(self, derece: int, mesaj: str) -> None:
        self.bulgular.append((derece, mesaj))

    def onceki(self) -> list[str]:
        gun = self.dur.gun
        adaylar = []
        try:
            notlar = sorted((self.klasor / "notlar").glob("*.md"))
        except OSError:
            notlar = []
        for p in notlar:
            bilgi = d.onbilgi_dosyadan(p) if not d.bag_mi(p) else None
            tarih = d.tarih_bul(bilgi.get("tarih", "")) if bilgi and bilgi.get("tur") == "durusma" else None
            if tarih and gun and tarih < gun:
                adaylar.append((tarih, p))
        if not adaylar:
            return ["Önceki duruşma notu yok."]
        tarih, p = max(adaylar)
        try:
            metin = d.oku(p)
        except (OSError, UnicodeDecodeError):
            self.bildir(EKSIK, f"Önceki duruşma notu okunamadı: {d.goreli(p)}")
            return ["Önceki duruşma notu okunamadı."]
        sonuc = [f"Kaynak: `{p.relative_to(self.klasor).as_posix()}` ({tarih:%d.%m.%Y})", ""]
        olanlar = bolum(metin, "Duruşmada olanlar")
        for etiket, baslik in (("Ara kararlar", "Ara kararlar"), ("Yapılacaklar", "Bu duruşma için not edilenler")):
            kaynak = olanlar if etiket == "Ara kararlar" else bolum(metin, "Sonraki duruşma")
            degerler = madde(kaynak, etiket)
            sonuc.append(f"**{baslik}:**")
            sonuc += [f"- {v}" for v in degerler] or ["- (notta yazılmamış)"]
            if etiket == "Ara kararlar" and not degerler:
                self.bildir(INCELE, "Önceki duruşma notunda ara kararlar yazılmamış.")
        try:
            t = d.tablo_coz("\n".join(bolum(metin, "Verilen süreler")))
        except ValueError:
            t = d.Tablo([], [], [])
        verilen = [s for s in t.satirlar if not all(d.hucre_bos(v) for k, v in s.items() if k != "_satir")]
        if verilen:
            sonuc.append(f"**Verilen süreler:** notta {len(verilen)} satır; `50-takip/sureler.md` ile karşılaştırın.")
            if not self._sure_kayitlari():
                self.bildir(ACIL, "Önceki duruşmada verilen süreler 50-takip/sureler.md tablosunda bu dosya için hiç yok.")
        return sonuc

    def _sure_kayitlari(self) -> list[dict[str, str]]:
        try:
            t = d.tablo_oku(d.KOK / "50-takip" / "sureler.md")
        except (OSError, UnicodeDecodeError):
            self.bildir(EKSIK, "50-takip/sureler.md okunamadı; süreleri elle kontrol edin.")
            return []
        return [s for s in t.satirlar if numara(s.get("Dosya", "")) == self.no and d.ornek_mi(s) == self.dur.ornek]

    def sureler(self) -> list[str]:
        sonuc = []
        for s in self._sure_kayitlari():
            durum, tanimli = d.durum_coz(s.get("Durum", ""), d.SURE_DURUMLARI)
            islem = s.get("İşlem", "").strip() or "işlem yazılmamış"
            if tanimli and durum != "acik":
                continue
            son = d.tarih_bul(s.get("Son gün", ""))
            dogru = d.dogrulanmis(s.get("Doğrulama", ""))
            ek = []
            if not tanimli:
                self.bildir(INCELE, f"sureler.md satır {s['_satir']}: tanımsız durum.")
            if son is None:
                ek.append("son gün hesaplanmamış")
                self.bildir(INCELE, f"'{d.kirp(islem, 50)}' süresinin son günü yok.")
            elif son < self.bugun:
                ek.append("son günü geçmiş")
                self.bildir(ACIL, f"'{d.kirp(islem, 50)}' süresinin son günü geçmiş ({son:%d.%m.%Y}).")
            elif self.dur.gun and son <= self.dur.gun:
                ek.append("duruşmadan önce dolar")
                self.bildir(ACIL, f"'{d.kirp(islem, 50)}' süresi duruşmadan önce dolar ({son:%d.%m.%Y}).")
            if not dogru:
                ek.append("doğrulanmadı")
            gun = f"{son:%d.%m.%Y}" if son else "son gün yok"
            sonuc.append(f"- {gun} · {islem}" + (f" ({'; '.join(ek)})" if ek else ""))
        return sonuc or ["Bu dosya için açık süre kaydı yok."]

    def yapilacaklar(self) -> list[str]:
        try:
            metin = d.oku(self.klasor / "yapilacaklar.md")
        except FileNotFoundError:
            return ["yapilacaklar.md yok."]
        except (OSError, UnicodeDecodeError):
            self.bildir(EKSIK, "yapilacaklar.md okunamadı.")
            return ["yapilacaklar.md okunamadı."]
        sonuc = []
        for satir in metin.splitlines():
            m = re.match(r"^\s*[-*]\s+\[ \]\s+(.+)$", satir)
            if not m or d.hucre_bos(m.group(1)):
                continue
            is_ = m.group(1).strip()
            sg = _SON_GUN.search(is_)
            son = d.tarih_bul(sg.group(1)) if sg else None
            if son and son < self.bugun:
                is_ += " **(son günü geçmiş)**"
                self.bildir(ACIL, f"Yapılacak işin son günü geçmiş: {d.kirp(m.group(1), 60)}")
            elif son and self.dur.gun and son <= self.dur.gun:
                is_ += " **(duruşmadan önce)**"
            sonuc.append(f"- [ ] {is_}")
        return sonuc or ["Açık yapılacak iş yok."]

    def kronoloji(self) -> list[str]:
        try:
            t = d.tablo_oku(self.klasor / "kronoloji.md")
        except (OSError, UnicodeDecodeError):
            return ["kronoloji.md okunamadı."]
        olaylar = sorted(
            ((g, s) for s in t.satirlar if (g := d.tarih_bul(s.get("Tarih", "")))),
            key=lambda x: x[0],
        )[-KRONOLOJI_SATIRI:]
        return [f"- {g:%d.%m.%Y} · {s.get('Olay', '').strip()}" for g, s in olaylar] or ["Kronolojide tarihli olay yok."]

    def metin(self) -> str:
        dur = self.dur
        yol, durum = not_durumu(dur, self.klasor)
        if durum != "hazır":
            self.bildir(EKSIK, f"Hazırlık notu {durum}" + (f": {yol}" if yol else "") + ".")
        if dur.tanimli and dur.durum != "planli":
            self.bildir(INCELE, f"Bu duruşmanın durumu '{dur.durum}'.")
        if dur.gun and dur.gun < self.bugun and dur.durum == "planli":
            self.bildir(ACIL, "Duruşma tarihi geçmiş ama durumu planlı; tabloyu güncelleyin.")
        ornek = " (kurgusal örnek)" if dur.ornek else ""
        k = self.klasor.relative_to(d.KOK).as_posix()
        govde = [
            ("Önceki duruşma", self.onceki()),
            ("Açık süreler", self.sureler()),
            ("Açık yapılacaklar", self.yapilacaklar()),
            ("Son olaylar", self.kronoloji()),
        ]
        satirlar = [
            "> TASLAK. Duruşma hazırlık özeti; avukat kontrol etmeden kullanılamaz.",
            f"> Kaynaklar: `50-takip/durusmalar.md` (satır {dur.satir}), `50-takip/sureler.md`, `{k}/`",
            "",
            f"# Duruşma hazırlığı: {self.no}{ornek}, {dur.baslik}",
            "",
            f"- **Mahkeme:** {'(yazılmamış)' if d.hucre_bos(dur.mahkeme) else dur.mahkeme}",
            f"- **İşlem:** {'(yazılmamış)' if d.hucre_bos(dur.islem) else dur.islem}",
            f"- **Hazırlık notu:** " + (f"`{yol}` ({durum})" if yol else f"({durum})"),
        ]
        for baslik, icerik in govde:
            satirlar += ["", f"## {baslik}", ""] + icerik
        satirlar += ["", "## Hazırlık notuna aktarılacaklar", "",
                     f"- Bu celsede beklenen işlem: {dur.islem}"]
        satirlar += [f"- {s}:" for s in HAZIRLIK_SORULARI]
        return "\n".join(satirlar) + "\n"


def _tarih(deger: str) -> dt.date:
    gun = d.tam_tarih(deger.strip())
    if gun is None:
        try:
            return dt.date.fromisoformat(deger)
        except ValueError:
            raise argparse.ArgumentTypeError("tarih GG.AA.YYYY biçiminde olmalı") from None
    return gun


def _numara(deger: str) -> str:
    if not _NUMARA.fullmatch(deger.strip()):
        raise argparse.ArgumentTypeError("dosya numarası 2026-014 biçiminde olmalı")
    return deger.strip()


def _gun(deger: str) -> int:
    if not deger.isdigit() or not 0 <= int(deger) <= 366:
        raise argparse.ArgumentTypeError("gün sayısı 0 ile 366 arasında olmalı")
    return int(deger)


def main() -> int:
    ap = argparse.ArgumentParser(description="Duruşma hazırlık listesi ve hazırlık özeti")
    secim = ap.add_mutually_exclusive_group(required=True)
    secim.add_argument("--liste", action="store_true", help="Yaklaşan planlı duruşmaları ve hazırlık durumunu göster")
    secim.add_argument("--dosya", type=_numara, help="Bu dosya numarasının duruşması için hazırlık özeti")
    ap.add_argument("--gun", type=_gun, default=14, help="--liste için kaç gün ileri bakılacak (varsayılan 14)")
    ap.add_argument("--tarih", type=_tarih, help="--dosya ile belirli bir duruşma tarihi (GG.AA.YYYY)")
    ap.add_argument("--bugun", type=dt.date.fromisoformat, help="Kontrol tarihi (YYYY-AA-GG)")
    args = ap.parse_args()
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    bugun = args.bugun or dt.date.today()
    if args.liste and args.tarih:
        print("--tarih yalnızca --dosya ile kullanılır.", file=sys.stderr)
        return 2
    try:
        if args.liste:
            satirlar, bulgu = liste(bugun, args.gun)
            print("\n".join(satirlar))
            return int(bulgu)
        ozet = Ozet(args.dosya, bugun, args.tarih)
        metin = ozet.metin()
    except PermissionError as e:
        print(f"Açılmadı: {e}", file=sys.stderr)
        return 2
    except (Problem, OSError, ValueError) as e:
        print(f"Başlatılamadı: {e}", file=sys.stderr)
        return 2
    sys.stdout.write(metin)
    for derece, mesaj in sorted(ozet.bulgular):
        print(f"{ETIKET[derece]} | {mesaj}", file=sys.stderr)
    print(f"Bulgu {len(ozet.bulgular)}. {UYARI}", file=sys.stderr)
    return int(bool(ozet.bulgular))


if __name__ == "__main__":
    raise SystemExit(main())

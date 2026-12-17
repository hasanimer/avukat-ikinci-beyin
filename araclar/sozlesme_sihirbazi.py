#!/usr/bin/env python3
"""Sözleşme sihirbazı: şablondan soru formu üretir, doldurulan formdan sözleşme taslağı çıkarır.

    python3 araclar/sozlesme_sihirbazi.py --liste                      # kullanılabilir şablonlar
    python3 araclar/sozlesme_sihirbazi.py --form kira-sozlesmesi       # boş soru formu (ekrana)
    python3 araclar/sozlesme_sihirbazi.py --taslak 10-dosyalar/<dosya>/taslaklar/<ad>-cevaplar.md

Sorular 40-sablonlar/sozlesmeler/ altındaki şablonun başlıklarından ve yer tutucularından çıkar;
büronun eklediği şablonlar da kendiliğinden listelenir. Bilinen şablonlarda tarih ve tutar gibi
temel bilgiler ayrıca biçim yönünden denetlenir. Betik hüküm metni yazmaz, mevzuat sınırı
hesaplamaz, ağa çıkmaz ve hiçbir dosyaya yazmaz; taslak ekrana basılır. Cevap formu yalnızca
10-dosyalar/<dosya>/taslaklar/ altında okunur; yerel veya gizliliği belirsiz dosyalar açılmaz.
Çıkış kodları: 0 taslak eksiksiz, 1 açık soru veya uyarı var, 2 başlatılamadı.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import denetle as d

KLASOR = "40-sablonlar/sozlesmeler"
FORM_BASLIGI = "Sözleşme sihirbazı:"
TEMEL_BOLUM = "Temel bilgiler"
TEMEL_SUTUNLAR = ("Alan", "Cevap")
UYARI = "Taslaktır. Hükümleri ve kimlik bilgilerini avukat kontrol etmeden imzaya sunmayın."

# Şablonun kapanışındaki yer tutucu ve ona karşılık gelen soru
KAPANIS = (("[Yer]", "Yer", "metin"), ("[gg.aa.yyyy]", "İmza tarihi", "tarih"),
           ("[Taraf 1]", "Taraf 1", "metin"), ("[Taraf 2]", "Taraf 2", "metin"))
# Bilinen şablonlarda biçimi denetlenen bilgiler: (alan, biçim, ait olduğu bölüm numarası)
ANAHTAR = {
    "kira-sozlesmesi": (("Başlangıç tarihi", "tarih", "4"), ("Bitiş tarihi", "tarih", "4"),
                        ("Aylık kira bedeli", "tutar", "5"), ("Güvence bedeli", "tutar", "7")),
    "hizmet-sozlesmesi": (("Başlangıç tarihi", "tarih", "3"), ("Bitiş tarihi", "tarih", "3"),
                          ("Hizmet bedeli", "tutar", "4")),
    "gizlilik-sozlesmesi": (("Yürürlük tarihi", "tarih", "6"),),
    "sulh-protokolu": (("Toplam ödeme", "tutar", "3"), ("Son ödeme tarihi", "tarih", "4")),
    "avukatlik-ucret-sozlesmesi": (("Ücret", "tutar", "3"),),
}
BICIM = {"metin": "metin", "tarih": "GG.AA.YYYY", "tutar": "1.250,50"}

_YER_TUTUCU = re.compile(r"(?<!\[)\[(?!\[)[^\[\]\n]*\](?!\(|\])")
_BOLUM = re.compile(r"^##\s+(.+?)\s*$")
_NUMARA = re.compile(r"^(\d+)\.\s")
_AD = re.compile(r"[a-z0-9][a-z0-9-]*")
_TUTAR = re.compile(r"(?P<lira>\d{1,3}(?:\.\d{3})+|\d+)(?:,(?P<kurus>\d{1,2}))?")
_PARA_BIRIMI = re.compile(r"^(?:₺|TL|TRY)\s*|\s*(?:₺|TL|TRY)$", re.I)


class Problem(Exception):
    pass


class Bolum(NamedTuple):
    baslik: str
    govde: list[str]

    @property
    def soru_mu(self) -> bool:
        return any(_YER_TUTUCU.search(s) for s in self.govde)

    @property
    def numara(self) -> str:
        m = _NUMARA.match(self.baslik)
        return m.group(1) if m else ""


class Sablon(NamedTuple):
    ad: str
    yol: str
    baslik: str
    not_: str
    giris: list[str]
    bolumler: list[Bolum]
    kapanis: list[str]

    def alanlar(self) -> list[tuple[str, str, str]]:
        """Temel bilgiler tablosunun alanları: (alan, biçim, bölüm numarası)."""
        metin = "\n".join(self.kapanis)
        temel = [(alan, bicim, "") for belirtec, alan, bicim in KAPANIS if belirtec in metin]
        return temel + list(ANAHTAR.get(self.ad, ()))


def tutar_oku(deger: str) -> int | None:
    """'1.250,50' gibi TL tutarını kuruşa çevirir. Belirsiz veya eksi tutarda None döner."""
    s = _PARA_BIRIMI.sub("", (deger or "").strip().strip("`").strip()).strip()
    m = _TUTAR.fullmatch(s)
    if not m:
        return None
    return int(m["lira"].replace(".", "")) * 100 + int((m["kurus"] or "0").ljust(2, "0"))


def tl(kurus: int) -> str:
    lira, kalan = divmod(kurus, 100)
    return f"{lira:,}".replace(",", ".") + f",{kalan:02d} TL"


def _govde(metin: str) -> str:
    if metin.startswith("---\n"):
        son = metin.find("\n---\n", 3)
        if son < 0:
            raise Problem("Şablonun ön bilgisi kapanmamış.")
        return metin[son + 5:]
    return metin


def _kirp_bos(satirlar: list[str]) -> list[str]:
    while satirlar and not satirlar[0].strip():
        satirlar = satirlar[1:]
    while satirlar and not satirlar[-1].strip():
        satirlar = satirlar[:-1]
    return satirlar


def sablonlar() -> dict[str, Path]:
    kok = d.KOK / KLASOR
    try:
        adaylar = sorted(kok.iterdir())
    except OSError:
        raise Problem(f"{KLASOR} klasörü okunamadı.") from None
    return {p.stem: p for p in adaylar
            if p.suffix == ".md" and p.name != "README.md" and _AD.fullmatch(p.stem) and not d.bag_mi(p)}


def sablon_oku(ad: str) -> Sablon:
    yollar = sablonlar()
    if not _AD.fullmatch(ad or "") or ad not in yollar:
        raise Problem(f"'{ad}' adlı sözleşme şablonu yok. Seçenekler: " + ", ".join(yollar))
    p = yollar[ad]
    try:
        metin = d.oku(p)
    except (OSError, UnicodeDecodeError):
        raise Problem(f"{d.goreli(p)} okunamadı.") from None
    on = d.onbilgi_oku(d.onbilgi_metni(p) or "") or {}
    if on.get("tur") != "sablon":
        raise Problem(f"{d.goreli(p)} bir şablon değil (tur: sablon yok).")
    baslik, giris, bolumler = "", [], []
    for satir in _govde(metin).splitlines():
        m = _BOLUM.match(satir)
        if m:
            bolumler.append(Bolum(m.group(1), []))
        elif bolumler:
            bolumler[-1].govde.append(satir)
        elif not baslik and satir.startswith("# "):
            baslik = satir[2:].strip()
        else:
            giris.append(satir)
    if not baslik or not bolumler:
        raise Problem(f"{d.goreli(p)} içinde '# Başlık' ve '## Bölüm' satırları olmalı.")
    # Son bölümün ilk paragrafından sonrası imza ve tarih kısmıdır.
    son = _kirp_bos(bolumler[-1].govde)
    bos = next((i for i, s in enumerate(son) if not s.strip()), len(son))
    bolumler[-1] = Bolum(bolumler[-1].baslik, son[:bos])
    bolumler = [Bolum(b.baslik, _kirp_bos(b.govde)) for b in bolumler]
    basliklar = [b.baslik for b in bolumler]
    if len(set(basliklar)) != len(basliklar) or TEMEL_BOLUM in basliklar:
        raise Problem(f"{d.goreli(p)} içinde aynı adlı veya '{TEMEL_BOLUM}' adlı bölüm var.")
    return Sablon(ad, d.goreli(p), baslik, on.get("not", ""),
                  _kirp_bos(giris), bolumler, _kirp_bos(son[bos:]))


def form(s: Sablon) -> str:
    satirlar = [
        f"# {FORM_BASLIGI} {s.ad}", "",
        "Her başlığın altına cevabı yazın. `>` ile başlayan satırlar sorudur ve taslağa geçmez. "
        "Bilmediğiniz yeri boş bırakın; taslakta açık soru olarak kalır.", "",
        f"## {TEMEL_BOLUM}", "", "| Alan | Cevap | Biçim |", "|---|---|---|",
    ]
    satirlar += [f"| {alan} | | {BICIM[bicim]} |" for alan, bicim, _ in s.alanlar()]
    for b in s.bolumler:
        if not b.soru_mu:
            continue
        ipucu = [_YER_TUTUCU.sub(lambda m: m.group()[1:-1].strip(), x).strip() for x in b.govde]
        ipucu = [x for x in ipucu if x] or ["Bu bölüm için kararlaştırılanları yazın."]
        satirlar += ["", f"## {b.baslik}"] + [f"> {x}" for x in ipucu]
    return "\n".join(satirlar).rstrip() + "\n"


class Taslak:
    def __init__(self, yol: Path):
        p = d.KOK / yol
        try:
            parca = p.relative_to(d.KOK).parts
        except ValueError:
            raise Problem("Cevap formu kasanın içinde olmalı.") from None
        if (len(parca) != 4 or parca[0] != "10-dosyalar" or parca[2] != "taslaklar"
                or p.suffix.lower() != ".md" or ".." in parca):
            raise Problem("Cevap formu 10-dosyalar/<dosya>/taslaklar/<ad>.md biçiminde olmalı.")
        kart = d.dosya_kunyesi(p.parent.parent)
        on = d.onbilgi_metni(kart) if kart else None
        if not on or d.gizlilik_duzeyi(on) == "yerel":
            raise PermissionError("Yerel veya gizliliği belirsiz dosya açılmaz.")
        try:
            metin = d.oku(p)
        except FileNotFoundError:
            raise Problem("Cevap formu bulunamadı. Önce --form çıktısını kaydedin.") from None
        except (OSError, UnicodeDecodeError):
            raise Problem("Cevap formu okunamadı (UTF-8 metin olmalı, simgesel bağ olmamalı).") from None
        ilk = next((s for s in metin.splitlines() if s.strip()), "")
        if not ilk.startswith(f"# {FORM_BASLIGI}"):
            raise Problem(f"Formun ilk satırı '# {FORM_BASLIGI} <şablon>' olmalı.")
        self.sablon = sablon_oku(ilk[len(FORM_BASLIGI) + 2:].strip())
        self.acik: list[str] = []
        self.bulgular: list[tuple[str, str]] = []
        self.cevaplar: dict[str, list[str]] = {}
        for satir in metin.splitlines()[1:]:
            m = _BOLUM.match(satir)
            if m:
                ad = m.group(1)
                if ad in self.cevaplar:
                    self.bulgular.append(("İNCELE", f"'{ad}' başlığı iki kez yazılmış; yalnızca ilki alındı."))
                    ad = "\x00"
                self.cevaplar[ad] = []
                guncel = ad
            elif self.cevaplar and not satir.lstrip().startswith(">"):
                self.cevaplar[guncel].append(satir)
        self.cevaplar.pop("\x00", None)
        bilinen = {b.baslik for b in self.sablon.bolumler if b.soru_mu} | {TEMEL_BOLUM}
        for ad in self.cevaplar:
            if ad not in bilinen:
                self.bulgular.append(("İNCELE", f"Şablonda olmayan '{ad}' başlığı taslağa alınmadı."))
        self.degerler = self._temel()

    def _temel(self) -> dict[str, str]:
        metin = "\n".join(self.cevaplar.get(TEMEL_BOLUM, []))
        try:
            t = d.tablo_coz(metin, tek_tablo=True)
        except ValueError:
            raise Problem(f"'{TEMEL_BOLUM}' bölümünde tek tablo olmalı.") from None
        if metin.strip() and any(t.basliklar.count(s) != 1 for s in TEMEL_SUTUNLAR):
            raise Problem(f"'{TEMEL_BOLUM}' tablosunda Alan ve Cevap sütunları olmalı.")
        for no, _ in t.okunamayan:
            self.bulgular.append(("EKSİK", f"{TEMEL_BOLUM} tablosunda hücre sayısı tutmayan satır var (satır {no})."))
        ham = {}
        for satir in t.satirlar:
            ham.setdefault(satir["Alan"].strip(), satir["Cevap"].strip())
        degerler: dict[str, str] = {}
        tarihler = {}
        for alan, bicim, _ in self.sablon.alanlar():
            deger = ham.pop(alan, "")
            if d.hucre_bos(deger):
                self.acik.append(alan)
                continue
            if bicim == "tarih":
                gun = d.tam_tarih(deger.strip("`").strip())
                if not gun:
                    self.bulgular.append(("EKSİK", f"{alan}: tarih GG.AA.YYYY biçiminde değil."))
                    self.acik.append(alan)
                    continue
                tarihler[alan] = gun
                deger = f"{gun:%d.%m.%Y}"
            elif bicim == "tutar":
                kurus = tutar_oku(deger)
                if not kurus:
                    self.bulgular.append(("EKSİK", f"{alan}: tutar 1.250,50 biçiminde ve sıfırdan büyük olmalı."))
                    self.acik.append(alan)
                    continue
                deger = tl(kurus)
            degerler[alan] = deger
        for alan in ham:
            self.bulgular.append(("İNCELE", f"Formda tanınmayan '{alan}' alanı kullanılmadı."))
        bas, bit = tarihler.get("Başlangıç tarihi"), tarihler.get("Bitiş tarihi")
        if bas and bit and bit <= bas:
            self.bulgular.append(("İNCELE", "Bitiş tarihi başlangıç tarihinden sonra değil."))
        return degerler

    def metin(self) -> str:
        s = self.sablon
        govde = [f"# {s.baslik}"] + ([""] + s.giris if s.giris else [])
        for b in s.bolumler:
            alanlar = [f"- **{a}:** {self.degerler[a]}" for a, _, no in s.alanlar()
                       if no and no == b.numara and a in self.degerler]
            cevap = _kirp_bos(self.cevaplar.get(b.baslik, [])) if b.soru_mu else []
            if b.soru_mu and all(d.hucre_bos(x) for x in cevap if x.strip()):
                cevap = []
                self.acik.append(b.baslik)
            elif any(_YER_TUTUCU.search(x) for x in cevap):
                self.acik.append(f"{b.baslik} (cevapta yer tutucu kaldı)")
            icerik = (alanlar + [""] if alanlar and (cevap or b.govde) else alanlar) + (cevap or b.govde)
            govde += ["", f"## {b.baslik}"] + icerik
        kapanis = "\n".join(s.kapanis)
        for belirtec, alan, _ in KAPANIS:
            if alan in self.degerler:
                kapanis = kapanis.replace(belirtec, self.degerler[alan])
        if kapanis:
            govde += ["", kapanis]
        ust = [
            "> TASLAK. Avukat onayı olmadan kullanılamaz.",
            f"> Şablon: `{s.yol}`",
            f"> Doğrulanacaklar: {s.not_ or 'yok'}",
            f"> Açık sorular: {'; '.join(self.acik) or 'yok'}",
            f"> Kontrol: {'; '.join(m.rstrip('.') for _, m in self.bulgular) or 'yok'}",
        ]
        return "\n".join(ust + [""] + govde).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Şablondan soru formu ve sözleşme taslağı üretir.")
    secim = ap.add_mutually_exclusive_group(required=True)
    secim.add_argument("--liste", action="store_true", help="Kullanılabilir sözleşme şablonlarını listele")
    secim.add_argument("--form", metavar="SABLON", help="Şablonun boş soru formunu ekrana yaz")
    secim.add_argument("--taslak", metavar="YOL", type=Path,
                       help="10-dosyalar/<dosya>/taslaklar/<ad>.md cevap formundan taslak üret")
    args = ap.parse_args()
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    try:
        if args.liste:
            print(f"Sözleşme şablonları ({KLASOR})")
            for ad in sablonlar():
                try:
                    s = sablon_oku(ad)
                except Problem as e:
                    print(f"{ad} | okunamadı: {e}")
                    continue
                soru = sum(b.soru_mu for b in s.bolumler) + len(s.alanlar())
                print(f"{ad} | {s.baslik} | {soru} soru")
            return 0
        if args.form:
            print(form(sablon_oku(args.form)), end="")
            return 0
        taslak = Taslak(args.taslak)
    except PermissionError as e:
        print(f"Açılmadı: {e}", file=sys.stderr)
        return 2
    except (Problem, OSError, ValueError) as e:
        print(f"Başlatılamadı: {e}", file=sys.stderr)
        return 2
    print(taslak.metin(), end="")
    for etiket, mesaj in taslak.bulgular:
        print(f"{etiket} | {mesaj}", file=sys.stderr)
    print(f"Açık soru {len(taslak.acik)} · uyarı {len(taslak.bulgular)}. {UYARI}", file=sys.stderr)
    return int(bool(taslak.acik or taslak.bulgular))


if __name__ == "__main__":
    raise SystemExit(main())

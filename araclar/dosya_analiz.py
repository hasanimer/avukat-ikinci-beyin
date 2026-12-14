#!/usr/bin/env python3
"""Dosya analizi için kronoloji, delil yolları, takip ve görevleri yerelde tara.

Yalnızca dosya kartını, kronolojiyi, görev listesini ve takip tablolarını okur.
Kaynak olarak gösterilen dosyaları açmaz. Çıktı metin, kişi ve yol içermez.
Çıkış kodları: 0 bulgu yok, 1 incelenecek kayıt var, 2 tarama başlatılamadı.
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
from takvim import tarih_oku

ACIL, EKSIK, INCELE = range(3)
ETIKET = ("ÖNCELİKLİ", "EKSİK", "İNCELE")
TAKIP = {
    "sureler.md": (d.SURE_DURUMLARI, "acik", "Son gün", (*d.SURE_SUTUNLARI, "Başlangıç", "Süre")),
    "durusmalar.md": (d.DURUSMA_DURUMLARI, "planli", "Tarih", d.DURUSMA_SUTUNLARI),
}


class Analiz:
    def __init__(self, klasor: Path, bugun: dt.date):
        self.klasor = d.KOK / klasor
        parcalar = self.klasor.relative_to(d.KOK).parts
        if len(parcalar) != 2 or parcalar[0] != "10-dosyalar":
            raise ValueError
        self.kart = d.dosya_kunyesi(self.klasor)
        if not self.kart:
            raise ValueError
        on = d.onbilgi_metni(self.kart)
        if not on or d.gizlilik_duzeyi(on) == "yerel":
            raise PermissionError
        bilgi = d.onbilgi_oku(on)
        if not bilgi or bilgi.get("tur") != "dosya" or d.hucre_bos(bilgi.get("dosya_no", "")):
            raise ValueError
        self.numara = d.sade(bilgi["dosya_no"])
        kimlik = re.match(r"^(?:_ornek-)?(\d{4}-\d+)(?:-|$)", self.klasor.name)
        if kimlik and kimlik[1] != self.numara:
            raise ValueError
        self.ornek = self.klasor.name.startswith("_ornek-")
        self.planli_gunler = set()
        self.yollar = {"dosya.md": {}, "kronoloji.md": {}}
        self.bugun = bugun
        self.bulgular = []
        self.baglar = []
        self.sayilar = {}
        sonraki = bilgi.get("sonraki_islem_tarihi", "")
        if sonraki and d.sade(bilgi.get("durum", "")) != "kapali":
            gun = d.tam_tarih(sonraki)
            if not gun:
                self.bildir("dosya.md", 0, "Sonraki işlem tarihi okunamadı.")
            elif gun <= bugun:
                self.bildir("dosya.md", 0, "Sonraki işlem tarihi bugün veya geçmiş. Güncel kaydı araştırın.", INCELE)

    def bildir(self, kaynak, no, mesaj, derece=EKSIK):
        self.bulgular.append((derece, kaynak, no, mesaj))

    def tablo(self, ad, metin, sutunlar):
        try:
            t = d.tablo_coz(metin, tek_tablo=True)
            if any(t.basliklar.count(s) != 1 for s in sutunlar):
                raise ValueError
        except ValueError:
            self.bildir(ad, 0, "Tablo bulunamadı veya başlıklar belirsiz.", ACIL if ad in TAKIP else EKSIK)
            return None
        for no, _ in t.okunamayan:
            self.bildir(ad, no, "Satır okunamadı. İçeriğini ve hangi dosyaya ait olduğunu kontrol edin.",
                        ACIL if ad in TAKIP else EKSIK)
        return t.satirlar

    def takip(self, ad):
        if self.ornek:
            return  # Örnek numarası gerçek bir dosyayla çakışabilir.
        durumlar, aktif, tarih, sutunlar = TAKIP[ad]
        satirlar = self.tablo(ad, d.oku(d.KOK / "50-takip" / ad), sutunlar)
        if satirlar is None:
            return
        sure = ad == "sureler.md"
        sayi = 0
        for satir in satirlar:
            if d.ornek_mi(satir) or d.sade(satir["Dosya"]) != self.numara:
                continue
            no = int(satir["_satir"])
            durum, tanimli = d.durum_coz(satir["Durum"], durumlar)
            if not tanimli:
                self.bildir(ad, no, "Durum tanımsız. İşlemin güncel durumunu doğrulayın.", ACIL)
            elif durum != aktif:
                continue
            sayi += 1
            gun = tarih_oku(satir[tarih], sure)
            if sure and any(d.hucre_bos(satir[k]) for k in ("Başlangıç", "Süre", "Dayanak", "İşlem")):
                self.bildir(ad, no, "İşlem, başlangıç, süre veya dayanak eksik.", ACIL)
            if not gun:
                self.bildir(ad, no, "Tarih eksik veya okunamıyor. Asıl kaydı karşılaştırın.", ACIL)
                continue
            if not sure and tanimli:
                self.planli_gunler.add(gun)
            aday = sure and not d.dogrulanmis(satir["Doğrulama"])
            konu = "Duruşma tarihi"
            if sure:
                konu = "Aday son gün" if aday else "Kayıtlı son gün"
            fark = (gun - self.bugun).days
            if fark <= 3:
                zaman = "geçmiş" if fark < 0 else "bugün" if fark == 0 else "yakın"
                self.bildir(ad, no, f"{konu} {zaman}. İşlemi teyit edin.", ACIL)
            elif aday:
                self.bildir(ad, no, "Aday son gün için avukat teyidi gerekiyor.", INCELE)
        self.sayilar["İncelenen süre" if sure else "İncelenen duruşma"] = sayi

    def kaynak(self, ad, no, hucre):
        """Yalın yerel başvurularda yalnızca dosyanın varlığını denetle."""
        s = hucre.strip().strip("`").strip()
        if s.startswith("[[") and s.endswith("]]"):
            s = s[2:-2].partition("|")[0].strip()
        if d.hucre_bos(s):
            self.bildir(ad, no, "Kaynak veya delil konumu eksik.")
            return
        if s in ("50-takip/sureler.md", "50-takip/durusmalar.md"):
            self.bildir(ad, no, "Takip atfını ilgili işlem ve asıl belgeyle eşleştirin.", INCELE)
            return
        if not s.startswith(("belgeler/", "notlar/")):
            if "beyan" in d.katla(s):
                self.bildir(ad, no, "Beyan kaydı. Bağımsız dayanak olup olmadığını araştırın.", INCELE)
            else:
                self.bildir(ad, no, "Kaynak otomatik eşleştirilemedi. Atfı inceleyin.", INCELE)
            return
        parcalar = s.rstrip("/").split("/")
        if any(d.atlanan_ad(a) or d.anahtar_adi_mi(a, i < len(parcalar) - 1)
               for i, a in enumerate(parcalar)):
            self.bildir(ad, no, "Korunan yol. Kaynak denetlenmedi.", INCELE)
            return
        if s.endswith("/"):
            self.bildir(ad, no, "Yalnız klasör belirtilmiş. Belgeyi açıkça eşleştirin.")
            return
        if any(a in ("", ".", "..") for a in s.split("/")) or any(c in s for c in ("\\", ":", "`", "\0")):
            self.bildir(ad, no, "Karma veya izin verilmeyen yol. Kaynak denetlenmedi.", INCELE)
            return
        try:
            yol = d.guvenli_yol(self.klasor / s)
            self.yollar[ad].setdefault(yol, []).append(no)
        except FileNotFoundError:
            self.bildir(ad, no, "Belirtilen konumda dosya bulunamadı. Adı ve konumu teyit edin.")
        except (OSError, ValueError):
            self.bildir(ad, no, "Kaynak yolu güvenle denetlenemedi.", INCELE)

    def deliller(self):
        ad = "dosya.md"
        satirlar = d.oku(self.kart).splitlines()
        basliklar = [i for i, s in enumerate(satirlar) if d.sade(s) == "## deliller"]
        if len(basliklar) != 1:
            self.bildir(ad, 0, "Deliller bölümü bulunamadı veya birden fazla.")
            return
        bas = basliklar[0] + 1
        son = next((i for i in range(bas, len(satirlar)) if re.match(r"^#{1,2}\s", satirlar[i])), len(satirlar))
        # Asıl satır numaralarını koru, Taraflar tablosunu delil olarak okuma.
        kayitlar = self.tablo(ad, "\n" * bas + "\n".join(satirlar[bas:son]), ("Delil", "Nerede", "Durum"))
        if kayitlar is None:
            return
        self.sayilar["Delil kaydı"] = len(kayitlar)
        if not kayitlar:
            self.bildir(ad, bas, "Delil tablosunda okunabilen kayıt yok.")
        for k in kayitlar:
            no = int(k["_satir"])
            if d.hucre_bos(k["Delil"]):
                self.bildir(ad, no, "Delil adı eksik.")
            durum = d.sade(k["Durum"])
            if d.hucre_bos(durum):
                self.bildir(ad, no, "Delilin durumu eksik.")
            elif durum not in ("alindi", "mevcut", "sunuldu", "dosyada", "temin edildi"):
                self.bildir(ad, no, "Delilin temin veya sunum durumunu kontrol edin.", INCELE)
            self.kaynak(ad, no, k["Nerede"])

    def kronoloji(self):
        ad = "kronoloji.md"
        kayitlar = self.tablo(ad, d.oku(self.klasor / ad), ("Tarih", "Olay", "Kaynak"))
        if kayitlar is None:
            return
        self.sayilar["Olay"] = len(kayitlar)
        if not kayitlar:
            self.bildir(ad, 0, "Okunabilen olay kaydı yok.")
        onceki = None
        for k in kayitlar:
            no = int(k["_satir"])
            gun = d.tam_tarih(d.sade(k["Tarih"]))
            if not gun:
                self.bildir(ad, no, "Olay tarihi eksik veya okunamıyor.")
            else:
                if onceki and gun < onceki:
                    self.bildir(ad, no, "Tarih sırası bozuk. Olay tarihlerini doğrulayın.", INCELE)
                onceki = gun
                olay = d.sade(k["Olay"])
                if "durusma" in olay and "planli" in olay:
                    if gun < self.bugun:
                        self.bildir(ad, no, "Geçmiş duruşma planı. Sonucu tutanaktan kontrol edin.", INCELE)
                    elif not self.ornek and gun not in self.planli_gunler:
                        self.bildir(ad, no, "Planlı duruşma tarihi takipte doğrulanamadı.", ACIL)
            if d.hucre_bos(k["Olay"]):
                self.bildir(ad, no, "Olay açıklaması eksik.")
            self.kaynak(ad, no, k["Kaynak"])

    def gorevler(self):
        ad = "yapilacaklar.md"
        sayi = 0
        for no, s in enumerate(d.oku(self.klasor / ad).splitlines(), 1):
            if not re.match(r"^\s*[-*+]\s+\[ \](?:\s|$)", s):
                continue
            sayi += 1
            tarih = re.search(r"\bson gun\s*:\s*([^\s,;)]+)?", d.katla(s))
            if tarih:
                gun = d.tam_tarih(tarih[1] or "")
                if not gun:
                    self.bildir(ad, no, "Görev tarihi okunamadı.")
                elif gun <= self.bugun:
                    self.bildir(ad, no, "Açık görevin tarihi bugün veya geçmiş. İşin durumunu teyit edin.", INCELE)
        self.sayilar["Açık görev"] = sayi

    def eslestir(self):
        """Birden çok olayın aynı belgeye dayanması yeni bir bağımsız kaynak sayılmaz."""
        deliller = self.yollar["dosya.md"]
        olaylar = self.yollar["kronoloji.md"]
        ortak = deliller.keys() & olaylar.keys()
        self.sayilar["Ortak kaynak yolu"] = len(ortak)
        for yol in sorted(ortak):
            sol = ", ".join(map(str, deliller[yol]))
            sag = ", ".join(map(str, olaylar[yol]))
            self.baglar.append(f"BAĞ | dosya.md satır {sol} ↔ kronoloji.md satır {sag}")

    def tara(self):
        if self.ornek:
            self.bildir("dosya.md", 0, "Kurgusal örnek. Gerçek takip tabloları taranmadı.", INCELE)
        yerel = {"dosya.md": self.deliller, "kronoloji.md": self.kronoloji, "yapilacaklar.md": self.gorevler}
        for ad in (*TAKIP, *yerel):
            try:
                if ad in TAKIP:
                    self.takip(ad)
                else:
                    yerel[ad]()
            except (OSError, ValueError):
                self.bildir(ad, 0, "Kayıt okunamadı. İnceleme eksik.", ACIL if ad in TAKIP else EKSIK)
        self.eslestir()


def main() -> int:
    ap = argparse.ArgumentParser(description="Tek dosya için yerel kayıt taraması")
    ap.add_argument("klasor", type=Path, help="10-dosyalar/<dosya>")
    ap.add_argument("--bugun", type=dt.date.fromisoformat, help="Kontrol tarihi (YYYY-AA-GG)")
    args = ap.parse_args()
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(errors="replace")
    try:
        a = Analiz(args.klasor, args.bugun or dt.date.today())
    except (OSError, ValueError):
        print("Tarama başlatılamadı. Klasörü, numarayı ve dosya künyesini kontrol edin. "
              "Yerel veya gizliliği belirsiz dosyalar açılmaz.", file=sys.stderr)
        return 2
    a.tara()
    print(f"Dosya ön taraması ({a.bugun:%d.%m.%Y})")
    for derece, ad, no, mesaj in sorted(a.bulgular):
        konum = f" satır {no}" if no else ""
        print(f"{ETIKET[derece]} | {ad}{konum} | {mesaj}")
    for bag in a.baglar:
        print(bag)
    print(" · ".join(f"{k} {v}" for k, v in a.sayilar.items()))
    print("Yalnız kayıtlar ve yollar tarandı. Belge içerikleri ve hukuki sonuç ayrıca incelenmelidir.")
    return int(bool(a.bulgular))


if __name__ == "__main__":
    raise SystemExit(main())

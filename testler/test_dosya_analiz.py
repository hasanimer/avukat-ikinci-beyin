"""Dosya analizi ön taraması için yalnızca geçici kasada çalışan kurgusal örnekler."""
from __future__ import annotations

from yardimci import GeciciKasa, ORNEK_DOSYA, calistir

KLASOR = "10-dosyalar/2026-000-kurgusal"
KART = KLASOR + "/dosya.md"
OLAY = KLASOR + "/kronoloji.md"
IS = KLASOR + "/yapilacaklar.md"
BELGE = "belgeler/özel kayıt.pdf"
SURE = "50-takip/sureler.md"
DURUSMA = "50-takip/durusmalar.md"
BILGI = f"""---
tur: dosya
dosya_no: 2026-000
durum: acik
gizlilik: standart
---
## Taraflar
| Ad | Sıfat |
|---|---|
| Test | Temsilci |

## Deliller
| Delil | Nerede | Durum |
|---|---|---|
| Özel delil | `{BELGE}` | Alındı |

## Diğer
| Konu | Tarih |
|---|---|
| Başka | Tarihsiz |
"""
KRONO = f"""# Kronoloji
| Tarih | Olay | Kaynak |
|---|---|---|
| 01.01.2026 | Özel olay | `{BELGE}` |
"""
SURE_KAYDI = "| 2026-000 | Kurgusal iş | Test | Test | 14.12.2026 | Belge | dogrulanmadi | acik |\n"
DURUSMA_KAYDI = "| 15.12.2026 | 10.00 | 2026-000 | Test | Özel işlem | | planli |\n"


class DosyaAnaliz(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, BILGI)
        self.yaz(OLAY, KRONO)
        self.yaz(IS, "- [ ] Özel görev\n- [x] Biten iş (son gün: 01.01.2026)\n")
        self.belge = self.yaz(KLASOR + "/" + BELGE, "Özel belge metni")
        self.belge.write_bytes(b"\xff\xfe\x00")

    def tara(self, kod=1, klasor=KLASOR):
        c = calistir(self.kasa, "araclar/dosya_analiz.py", klasor, "--bugun", "2026-12-15")
        s = c.stdout + c.stderr
        self.assertEqual(c.returncode, kod, s)
        for gizli in ("Traceback", "Özel", "özel kayıt", "2026-000", "Kurgusal iş"):
            self.assertNotIn(gizli, s)
        return s

    def test_ortak_kaynak_ve_salt_okuma(self):
        yollar = [self.kasa / y for y in (KART, OLAY, IS, SURE, DURUSMA)] + [self.belge]
        once = [(p.read_bytes(), p.stat().st_mtime_ns) for p in yollar]
        s = self.tara(0)
        self.assertIn("dosya.md satır 15 ↔ kronoloji.md satır 4", s)
        self.assertIn("Açık görev 1", s)
        self.assertEqual(once, [(p.read_bytes(), p.stat().st_mtime_ns) for p in yollar])

    def test_tekrarlanan_kaynak_tek_bag(self):
        self.ekle(OLAY, f"| 02.01.2026 | Ek olay | [[{BELGE}|ek]] |\n")
        s = self.tara(0)
        self.assertIn("Ortak kaynak yolu 1", s)
        self.assertIn("kronoloji.md satır 4, 5", s)

    def test_delil_yolu_eksik_ve_klasor(self):
        self.yaz(KART, BILGI.replace(BELGE, "belgeler/").replace("Alındı", "İstenecek"))
        self.yaz(OLAY, KRONO.replace(BELGE, "belgeler/eksik.pdf"))
        s = self.tara()
        for beklenen in ("Yalnız klasör", "temin veya sunum", "dosya bulunamadı", "Ortak kaynak yolu 0"):
            self.assertIn(beklenen, s)

    def test_kronoloji_tarih_ve_beyan(self):
        self.ekle(OLAY, "| 12.12.2025 | Test | Müvekkil beyanı |\n| 31.02.2026 | | [kaynak] |\n")
        s = self.tara()
        for beklenen in ("Tarih sırası", "Beyan kaydı", "Olay tarihi", "Olay açıklaması", "konumu eksik"):
            self.assertIn(beklenen, s)

    def test_sure_ile_gorev_ayri(self):
        self.ekle(SURE, SURE_KAYDI)
        self.ekle(DURUSMA, DURUSMA_KAYDI)
        self.ekle(IS, "- [ ] Özel görev (son gün: 15.12.2026; sorumlu: Test)\n")
        s = self.tara()
        self.assertIn("Aday son gün geçmiş", s)
        self.assertIn("Duruşma tarihi bugün", s)
        self.assertIn("İNCELE | yapilacaklar.md satır 3", s)
        self.assertLess(s.index("Aday son gün"), s.index("Açık görevin"))

    def test_ayni_on_ek_kapali_ve_ornek_satirlar_elenir(self):
        self.ekle(SURE, SURE_KAYDI.replace("2026-000", "2026-0001")
                  + SURE_KAYDI.replace("acik", "yapildi")
                  + SURE_KAYDI.replace("2026-000", "2026-000 (örnek)"))
        self.ekle(DURUSMA, DURUSMA_KAYDI.replace("planli", "ertelendi"))
        s = self.tara(0)
        self.assertIn("İncelenen süre 0", s)
        self.assertIn("İncelenen duruşma 0", s)

    def test_ornek_gercek_takiple_karismaz(self):
        self.ekle(SURE, SURE_KAYDI.replace("2026-000", "2026-001"))
        self.assertNotIn("Aday son gün", self.tara(1, ORNEK_DOSYA))

    def test_planli_durusma_takip_eslesmesi(self):
        self.ekle(OLAY, f"| 15.12.2026 | Duruşma (planlı) | {BELGE} |\n")
        self.assertIn("takipte doğrulanamadı", self.tara())
        self.ekle(DURUSMA, DURUSMA_KAYDI)
        self.assertNotIn("takipte doğrulanamadı", self.tara())
        self.ekle(OLAY, f"| 14.12.2026 | Duruşma (planlı) | {BELGE} |\n")
        self.assertIn("Geçmiş duruşma planı", self.tara())

    def test_takip_sorunu_gizlenmez(self):
        self.ekle(SURE, SURE_KAYDI.replace("acik", "??").replace("14.12.2026", "geçersiz (12.12.2026)"))
        self.ekle(DURUSMA, "| iki | hücre |\n")
        s = self.tara()
        for beklenen in ("Durum tanımsız", "Tarih eksik", "Satır okunamadı"):
            self.assertIn(beklenen, s)

    def test_eksik_tablo_diger_kontrolleri_engellemez(self):
        self.yaz(SURE, "# Başlık\n")
        self.yaz(OLAY, "Başlık yok")
        self.yaz(KART, BILGI.replace("## Deliller", "## Farklı"))
        self.ekle(DURUSMA, DURUSMA_KAYDI)
        s = self.tara()
        self.assertIn("ÖNCELİKLİ | sureler.md", s)
        self.assertIn("Duruşma tarihi bugün", s)
        self.assertIn("Deliller bölümü", s)
        self.assertIn("kronoloji.md | Tablo", s)

    def test_kart_ve_gorev_tarihi(self):
        self.yaz(KART, BILGI.replace("durum: acik", "durum: acik\nsonraki_islem_tarihi: 2026-01-01"))
        self.ekle(IS, "- [ ] Test (son gün: bilinmiyor)\n")
        s = self.tara()
        self.assertIn("Sonraki işlem tarihi", s)
        self.assertIn("Görev tarihi okunamadı", s)

    def test_yerel_belirsiz_ve_uyusmayan_kart(self):
        for gizlilik in ("yerel", "bilinmiyor", "yerel\ngizlilik: standart"):
            self.yaz(KART, BILGI.replace("standart", gizlilik))
            self.tara(2)
        self.yaz(KART, BILGI.replace("2026-000", "2026-001"))
        self.tara(2)
        self.yaz(KART, "Ön bilgi yok")
        self.tara(2)

    def test_hassas_icerik_ciktiya_tasinmaz(self):
        self.yaz(KART, BILGI.replace("standart", "hassas"))
        self.ekle(DURUSMA, DURUSMA_KAYDI)
        self.assertIn("Duruşma tarihi", self.tara())

    def test_kasa_disina_uzanan_ve_korunan_yollar(self):
        self.tara(2, str(self.tmp))
        self.tara(2, "10-dosyalar/..")
        self.tara(2, KLASOR + "/belgeler")
        for yol in ("belgeler/../../ozel", "belgeler/anahtar.json", "notlar/.env"):
            self.yaz(OLAY, KRONO.replace(BELGE, yol))
            self.assertIn("denetlen", self.tara())

    def test_bagli_belge_ve_kart_reddi(self):
        bag = self.kasa / KLASOR / "belgeler/bag"
        try:
            bag.symlink_to(self.belge)
        except OSError:
            self.skipTest("Simgesel bağ kurulamıyor")
        self.yaz(OLAY, KRONO.replace(BELGE, "belgeler/bag"))
        self.assertIn("güvenle denetlenemedi", self.tara())
        kart = self.kasa / KART
        kart.rename(self.tmp / "kart")
        kart.symlink_to(self.tmp / "kart")
        self.tara(2)

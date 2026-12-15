"""Yalnızca geçici kasadaki kurgusal belgelerle bağımsız okuma testleri."""
from __future__ import annotations

import json
import re

from yardimci import GeciciKasa, calistir

BETIK = "araclar/bagimsiz_inceleme.py"
DOSYA = "10-dosyalar/2026-000-kurgusal"
KART = DOSYA + "/dosya.md"
MASKELI = DOSYA + "/belgeler/maskeli/"
BILGI = "---\ntur: dosya\ndosya_no: 2026-000\ngizlilik: standart\n---\nKesinlikle haklıyız."
RAPOR = "Kurgusal rapor\nToplam 120 birim."
EK = "Kurgusal ek\n60 ve 40 birim."
ITIRAZ = "Kurgusal eski itirazda toplamın 80 olduğu ileri sürülüyor."


class BagimsizInceleme(GeciciKasa):
    def setUp(self):
        super().setUp()
        self.yaz(KART, BILGI)
        self.yaz(MASKELI + "rapor.txt", RAPOR)
        self.yaz(MASKELI + "ek.md", EK)
        self.yaz(MASKELI + "itiraz.txt", ITIRAZ)
        self.yaz(DOSYA + "/belgeler/rapor.txt", "Asıl kimlik")
        self.yaz(DOSYA + "/notlar/yanlis.md", "Yanlış bilgi")
        self.yaz(DOSYA + "/kronoloji.md", "Eski varsayım")
        self.yaz("50-takip/son-oturum.md", "Yanıltıcı yorum")

    def calis(self, *args, hata=False, dosya=DOSYA):
        c = calistir(self.kasa, BETIK, dosya, *args)
        self.assertEqual(c.returncode, 2 if hata else 0, c.stderr)
        if hata:
            self.assertEqual(c.stdout, "")
            self.assertNotIn("Traceback", c.stderr)
            self.assertNotIn("kurgusal", c.stderr)
        return c.stdout

    def ilk(self):
        yanit = self.calis("rapor.txt", "ek.md")
        return re.search(r"Paket kodu ([a-f0-9]{24})", yanit)[1]

    def test_ilk_paket_yalnizca_secilen_metinler(self):
        yanit = self.calis("rapor.txt", "ek.md")
        kaynaklar = [json.loads(s) for s in yanit.splitlines() if s.startswith("[")]
        self.assertEqual(kaynaklar, [["B1", ".txt", RAPOR.splitlines()], ["B2", ".md", EK.splitlines()]])
        for gizli in ("Kesinlikle", "Yanlış bilgi", "Eski varsayım", "Yanıltıcı", "Asıl kimlik",
                      "2026-000", "rapor.txt", ITIRAZ):
            self.assertNotIn(gizli, yanit)
        self.yaz(DOSYA + "/notlar/yanlis.md", "Farklı görüş")
        self.yaz("50-takip/son-oturum.md", "Yeni varsayım")
        self.assertEqual(yanit, self.calis("rapor.txt", "ek.md"))

    def test_itiraz_yalniz_ikinci_asamada(self):
        kod = self.ilk()
        sonuc = self.calis("rapor.txt", "ek.md", "--karsilastir", kod, "--itiraz", "itiraz.txt")
        self.assertIn(ITIRAZ, sonuc)
        self.assertIn(kod, sonuc)
        self.assertIn("İ1", sonuc)
        self.assertIn("B2", sonuc)
        self.assertNotIn("Yanlış bilgi", sonuc)
        self.assertEqual(self.oku(MASKELI + "rapor.txt"), RAPOR)
        self.calis("rapor.txt", "--itiraz", "itiraz.txt", hata=True)
        self.calis("rapor.txt", "--karsilastir", kod, hata=True)

    def test_sira_eksik_ek_ve_degisen_icerik(self):
        son = ["--karsilastir", self.ilk(), "--itiraz", "itiraz.txt"]
        self.calis("ek.md", "rapor.txt", *son, hata=True)
        self.calis("rapor.txt", *son, hata=True)
        self.yaz(MASKELI + "rapor.txt", RAPOR.replace("120", "100"))
        self.calis("rapor.txt", "ek.md", *son, hata=True)

    def test_ayni_metin_baska_dosyaya_tasinamaz(self):
        son = ["--karsilastir", self.ilk(), "--itiraz", "itiraz.txt"]
        diger = DOSYA + "-diger"
        self.yaz(diger + "/dosya.md", BILGI)
        for ad in ("rapor.txt", "ek.md", "itiraz.txt"):
            self.yaz(diger + "/belgeler/maskeli/" + ad, self.oku(MASKELI + ad))
        self.calis("rapor.txt", "ek.md", *son, dosya=diger, hata=True)

    def test_yerel_belirsiz_ve_yanlis_kunye(self):
        for s in ("yerel", "belirsiz", "standart\ngizlilik: yerel"):
            self.yaz(KART, BILGI.replace("standart", s))
            self.calis("rapor.txt", hata=True)
        self.yaz(KART, BILGI.replace("2026-000", "2026-111"))
        self.calis("rapor.txt", hata=True)

    def test_hassas_dosyada_maskesiz_kopyaya_donmez(self):
        self.yaz(KART, BILGI.replace("standart", "hassas"))
        self.assertNotIn("Asıl kimlik", self.calis("rapor.txt"))
        self.yaz(DOSYA + "/belgeler/sadece-asil.txt", "Asıl")
        self.calis("sadece-asil.txt", hata=True)

    def test_yol_ve_korunan_adlar(self):
        self.yaz(MASKELI + "anahtar.json.txt", "Gizli")
        for ad in ("../rapor.txt", "../../notlar/yanlis.md", "..\\rapor.txt",
                   "anahtar.json.txt", str(self.kasa / MASKELI / "rapor.txt")):
            self.calis(ad, hata=True)

    def test_baglar(self):
        hedef = self.kasa / DOSYA / "notlar/yanlis.md"
        (self.kasa / MASKELI / "bag.md").symlink_to(hedef)
        self.calis("bag.md", hata=True)

    def test_gecersiz_belgelerde_kismi_cikti_yok(self):
        for ad, icerik in (("bos.md", " "), ("ek.pdf", "PDF"), ("ham.txt", "\x1b"),
                           ("buyuk.txt", "A" * 200000), ("ayni.txt", RAPOR), ("hatali.udf", "Bozuk")):
            self.yaz(MASKELI + ad, icerik)
            self.calis("rapor.txt", ad, hata=True)

    def test_udf_satirlari(self):
        self.yaz(MASKELI + "belge.udf", "<template><content>İlk satır\nİkinci satır</content></template>")
        self.assertIn('["B1", ".udf", ["İlk satır", "İkinci satır"]]', self.calis("belge.udf"))

# Sürüm notları

Her sürüm bir başlıktır; en yeni en üstte. `araclar/guncelle.py kontrol` kurulu sürümden yeni olan başlıkları gösterir.

## 0.8.0
- İsteğe bağlı eklentiler: karar derlemeleri, avukat vergi skill'i ve kira hukuku alan paketi tanınır (`docs/ek-kaynaklar.md`); içerikleri depoya kopyalanmaz.
- Emsal notuna `derleme` alanı ve "Eksikler" bölümü; derlemeden gelen karar resmî kaynaktan doğrulanana kadar `dogrulanmadi` kalır.
- `/konu-arastir`, `/emsal-kaydet` ve `/kurulum` bu kaynakları tanır.

## 0.7.0
- UDF: `docs/udf.md` (UYAP Doküman Editörü web sürümü, udf.adalet.gov.tr) ve `araclar/udf_metin.py` (UDF dosyasının düz metnini çıkarır).
- Gelen belge ve taslak akışları UDF'yi tanır.

## 0.6.0
- `yazim-kilavuzu` skill'i eklendi (kaynak: hasanimer/yazim-kilavuzu-skill, e8ad8d9). TDK metinleri depoda yok; `scripts/kur.py` ile indirilir.
- Taslaklar teslimden önce yazım denetiminden geçer; `/kurulum` TDK içeriğinin indirilmesini sorar.
- Güncelleme manifesti artık yalnızca git'in izlediği dosyaları içerir.

## 0.5.0
- Kanun bağlantıları: UYAP Mevzuat sitesindeki 917 kanun kaydının bağlantıları (`30-bilgi/mevzuat/kanun-baglantilari.md`).
- `araclar/kanun_dizini.py`: sayfayı bir dökümden yeniden üretir.

## 0.4.0
- Onaylı şablon güncellemesi: `araclar/guncelle.py` ve `/guncelle` komutu.
- Sürüm dosyası (`VERSION`), sürüm notları ve güncelleme manifesti.
- Oturum başı özeti, daha önce yapılmış bir kontrolde yeni sürüm bulunduysa bunu haber verir.

## 0.3.0
- Oturum başı kancası, son oturum ve açık konular notları.
- Dış içerik güvenliği ilkesi ve belgesi.
- Büro profili, tercihler dosyası ve `/kurulum` komutu.
- Yedekleme rehberi.

## 0.2.0
- Onay kapısı, bağlam bütçesi ve gizlilik düzeyleri.
- Yedi yeni komut; on dilekçe, dört sözleşme ve beş not şablonu.
- Büro bölümü, bilgi dizini, denetim betiği ve CI akışı.

## 0.1.0
- İlk sürüm: klasör yapısı, kurallar, temel şablonlar ve dört komut.

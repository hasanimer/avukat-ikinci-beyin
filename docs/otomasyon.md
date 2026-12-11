# Otomasyon fikirleri

Hiçbiri zorunlu değildir; depo bunlar olmadan da çalışır.

## Sabah süre kontrolü
Ajanınızın zamanlanmış görev özelliği varsa her iş günü sabahı `/sure-kontrol` çalıştırıp sonucu size bildirmesini sağlayın. Zamanlanmış görev yalnızca rapor üretsin; kayıt değiştirmesin.

## Pazartesi özeti
Haftada bir `/haftalik-ozet`.

## Telefondan yakalama
Duruşma çıkışı aklınıza gelen not veya çektiğiniz belge fotoğrafı doğrudan `00-gelen/` klasörüne düşsün: eşitlenen bir klasör, kendinize e-posta veya ajanınızın mesajlaşma kanalı. Sonra `/gelen-isle`.

## Depo büyüdüğünde arama
Birkaç yüz nota kadar `30-bilgi/dizin.md` yeterlidir. Kasanın tamamında ad veya ifade aramak için `araclar/ara.py` vardır; gizlilik düzeylerine göre dışlanan yolları açmaz (`docs/gizlilik-duzeyleri.md`). Daha büyük depolarda yerel bir arama aracı (örneğin Markdown için tam metin ve anlam araması yapan bir araç) ekleyebilirsiniz; notlar düz dosya olduğu için hiçbir şeyi taşımanız gerekmez.

## Otomatik denetim
`araclar/denetle.py` her değişiklikten önce çalıştırılabilir; GitHub'da `.github/workflows/denetim.yml` bunu her gönderimde yapar. Zamanlanmış görevde çalışan ajan soru soramaz: onay gerektiren hiçbir işi yapmaz, raporuna yazar.

## Esin kaynakları
- Ham kaynak, ajanın bakımını yaptığı notlar ve şema dosyası ayrımı: Andrej Karpathy'nin "LLM Wiki" notu.
- Oturum başı kancası, son oturum ve açık konular notları, düzeltmelerden büyüyen tercihler dosyası, tanışma kurulumu, dış içerik güvenliği ve yedekleme rehberi: AvenoxBeyin.
- Bütçeli ve kaynak gösteren hafıza, uzun belge için özet kartı, geri alınamaz işlerden önce onay ve yalnızca yerel çalışma düzeyi: OpenHuman.

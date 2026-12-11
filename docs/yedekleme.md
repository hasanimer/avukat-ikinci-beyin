# Yedekleme

## Önce şunu bilin

Varsayılan `.gitignore`, müvekkil verisinin bulunduğu klasörleri (`00-gelen/`, `10-dosyalar/`, `20-muvekkiller/`) ve haftalık ile bakım raporlarını (`50-takip/haftalik/`) depo dışında tutar. Yani **git bu klasörleri yedeklemez**. Depoyu GitHub'a göndermiş olmanız dosyalarınızın yedeklendiği anlamına gelmez.

Aynı diskteki ikinci bir klasör de disk arızasına karşı yedek değildir.

## Yollar

### 1. Tarihli kopya veya şifreli arşiv
Klasörün tamamını düzenli aralıkla ayrı bir diske kopyalayın veya parola korumalı tarihli bir arşiv oluşturun. Gizli dosyaların (`.claude/`, `.gitignore`) da kopyalandığını kontrol edin. Önceki sağlam kopyanın üstüne yazmayın; birkaç eski sürümü saklayın.

### 2. Özel git deposu
Dosyalarınızı da sürümlemek isterseniz **özel (private)** bir depo kullanın ve `.gitignore` içindeki müvekkil bölümünü kaldırın. Böylece her değişikliğin geçmişi de tutulur. Deponun gerçekten özel olduğunu ve kimlerin erişebildiğini kontrol edin; müvekkil verisini herkese açık bir depoya asla göndermeyin.

### 3. Eşitlenen bulut klasörü
Kolaydır ama yanlışlıkla silmeyi de eşitler; sağlayıcının sürüm geçmişi ayarını açın. Verinin nerede saklandığı sır saklama yükümlülüğünüz ve KVKK bakımından sizin kararınızdır.

## Hangisini seçerseniz seçin

- Yedeği **geri yükleyerek** sınayın: kopyayı ayrı bir klasöre açıp birkaç dosyayı okuyun. Oluşturulmuş ama hiç açılmamış bir yedek kanıtlanmış yedek değildir.
- Yedek de aynı gizli bilgileri içerir; aslı kadar korunmalıdır.
- Seçtiğiniz düzeni `60-buro/buro-profili.md` dosyasına yazın.
- Ajan yedekleme yapmaz ve yedek silmez; bu iş avukatındır.

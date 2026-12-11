# Katkı rehberi

Bu depo Türk avukatların ortak kullanabileceği bir çalışma düzenidir. Katkılar memnuniyetle karşılanır.

## Neler eklenebilir

- Yeni dilekçe ve sözleşme iskeletleri
- Hukuk alanına özgü kontrol listeleri ve not şablonları
- Yeni iş akışları (`.claude/skills/`)
- Denetim betiğine yeni kontroller
- Belgelerde düzeltme ve açıklama

## Kurallar

1. **Gerçek veri yok.** Hiçbir katkıda gerçek kişi adı, kimlik numarası, dosya numarası veya tanınabilir olay bulunmaz. Örnekler açıkça kurgusal olmalı ve `_ornek-` ile başlamalıdır.
2. **Uydurma atıf yok.** Şablonlara gerçek gibi görünen karar künyesi yazmayın. Madde atfı ekliyorsanız resmî kaynaktan doğrulayın ve şablonun `not` alanında kullanıcıya doğrulama uyarısı bırakın.
3. **İskelet, içerik değil.** Şablonlar bölüm başlıkları ve doldurulacak alanlar içerir; hukuki görüş veya hazır gerekçe içermez. Hukuk değişir, iskelet kalır.
4. **Süre yazmayın.** Şablon ve belgelere ezberden süre (gün, hafta), sürenin adı veya başlangıç olayı yazmayın; kullanıcıyı güncel mevzuata yönlendirin.
5. **Belgeler ve betikler aynı şeyi söyler.** Takip tablolarının biçimi `50-takip/` dosyalarının başında, `AGENTS.md` içinde ve `araclar/denetle.py` içinde aynı olmalıdır; birini değiştiren diğerlerini de değiştirir. `AGENTS.md` iş akışı tablosu, README komut tablosu ve `.claude/skills/` klasörleri birebir örtüşür; belgelerde anılan her yol var olmalıdır (testler bunları denetler).
6. **Yazım.** Türkçe metinlerde TDK yazım kurallarına uyun. Dosya adlarında küçük harf, tire ve Türkçe karakter içermeyen yazım kullanın.

## Göndermeden önce

```bash
python3 araclar/denetle.py
```

```bash
python3 -m unittest discover -s testler
```

Betik hata vermemeli, testlerin hepsi geçmelidir. Uyarılar (örneğin örnek notların doğrulanmamış olması) beklenen bir durumdur.

Şablonun kaynak deposunda yönetilen bir dosyayı değiştirdiyseniz manifesti de yenileyin ve manifest testini açarak çalıştırın:

```bash
python3 araclar/guncelle.py manifest --bakimci
SABLON_BAKIM=1 python3 -m unittest discover -s testler
```

Bu iki komut yalnızca şablon bakımcıları içindir. Şablonu kendi bürosu için kullanan biri `manifest` komutunu çalıştırmaz: komut güncelleme tabanını ezer ve sonraki güncelleme sizin değişikliklerinizi çatışma saymadan yazar. Bu yüzden `.sablon.json` içinde kaynak adresi doluyken `--bakimci` olmadan çalışmaz, manifest testi de `SABLON_BAKIM=1` olmadan atlanır.

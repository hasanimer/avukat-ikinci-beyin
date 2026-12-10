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
4. **Süre yazmayın.** Şablon ve belgelere ezberden süre (gün, hafta) yazmayın; kullanıcıyı güncel mevzuata yönlendirin.
5. **Yazım.** Türkçe metinlerde TDK yazım kurallarına uyun. Dosya adlarında küçük harf, tire ve Türkçe karakter içermeyen yazım kullanın.

## Göndermeden önce

```bash
python3 araclar/denetle.py
```

Yönetilen bir dosyayı değiştirdiyseniz manifesti de yenileyin:

```bash
python3 araclar/guncelle.py manifest
```

Betik hata vermemelidir. Uyarılar (örneğin örnek notların doğrulanmamış olması) beklenen bir durumdur.

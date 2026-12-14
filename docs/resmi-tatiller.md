# Türkiye tatil takvimi

`araclar/sure_hesapla.py` bu tabloyu çevrim dışı okur. Tarihler gün.ay biçimindedir. Son iki tarih sütununda **önce arife**, ardından bayramın bütün günleri yer alır. Arifelerde ve 28 Ekim'de tatil saat 13.00'te başlar. Aynı tarihe iki tatil denk gelirse tam gün önceliklidir.

| Yıl | Sabit tam günler | Sabit yarım gün | Ramazan | Kurban | Kaynak | Kontrol |
|---|---|---|---|---|---|---|
| 2026 | 01.01 23.04 01.05 19.05 15.07 30.08 29.10 | 28.10 | 19.03 20.03 21.03 22.03 | 26.05 27.05 28.05 29.05 30.05 | [Diyanet](https://vakithesaplama.diyanet.gov.tr/icerik.php?icerik=158) | 15.12.2026 |
| 2027 | 01.01 23.04 01.05 19.05 15.07 30.08 29.10 | 28.10 | 08.03 09.03 10.03 11.03 | 15.05 16.05 17.05 18.05 19.05 | [Diyanet](https://vakithesaplama.diyanet.gov.tr/icerik.php?icerik=159) | 15.12.2026 |
| 2028 | 01.01 23.04 01.05 19.05 15.07 30.08 29.10 | 28.10 | 25.02 26.02 27.02 28.02 | 04.05 05.05 06.05 07.05 08.05 | [Diyanet](https://vakithesaplama.diyanet.gov.tr/icerik.php?icerik=193) | 15.12.2026 |
| 2029 | 01.01 23.04 01.05 19.05 15.07 30.08 29.10 | 28.10 | 13.02 14.02 15.02 16.02 | 23.04 24.04 25.04 26.04 27.04 | [Diyanet](https://vakithesaplama.diyanet.gov.tr/icerik.php?icerik=194) | 15.12.2026 |
| 2030 | 01.01 23.04 01.05 19.05 15.07 30.08 29.10 | 28.10 | 03.02 04.02 05.02 06.02 | 12.04 13.04 14.04 15.04 16.04 | [Diyanet](https://vakithesaplama.diyanet.gov.tr/icerik.php?icerik=195) | 15.12.2026 |

## Kapsam ve bakım

- Yıllık listelerde sayfa başlığı eski bir yılı gösterebilir. İçerikteki yıl ve tarih satırlarını esas alın. Yeni yılı eklerken bütün tarihleri, resmî kaynak bağlantısını ve kontrol tarihini birlikte girin. Eksik veya hatalı tabloyla hesap yapılmaz.
- Tatil kapsamı için [2429 sayılı Kanun'un 1 ve 2. maddelerine](https://mevzuat.adalet.gov.tr/mevzuat/104952) bakın. İdari izinler, yerel kararlar ve özel tatil düzenlemeleri tabloda yer almaz.
- Hesap, [Hukuk Muhakemeleri Kanunu'nun 92 ve 93. maddelerindeki](https://mevzuat.adalet.gov.tr/mevzuat/103103) sayım biçimini ve hafta sonları çalışılmadığını varsayar. Araç, 102–104. maddelerdeki adli tatil bakımından yalnızca 20 Temmuz ile 31 Ağustos arasını işaretler. Kanun bağlantıları 15.12.2026 tarihinde kontrol edildi.
- Hangi kuralın uygulanacağını, sürenin başlangıcını, son saati ve olası uzamaları avukat dosya özelinde kontrol eder. Ayrıntılar için [süre ve takvim rehberine](sure-ve-takvim.md) bakın.

# Yapay zekâ kullanım politikası (iskelet)

> Büronuzun kendi kararlarıyla doldurun. Aşağıdaki başlıklar yalnızca karar verilmesi gereken konuları gösterir.

## 1. Kullanılan araçlar
| Araç | Hesap türü | Veriyi nerede işler | Eğitimde kullanır mı | Saklama süresi |
|---|---|---|---|---|
| [Araç] | [Bireysel / kurumsal] | [Ülke / yerel] | [Evet / hayır / kapatıldı] | [ ] |

Yurt dışındaki sağlayıcılar için aktarım dayanağınızı (KVKK m. 9) ayrıca belgeleyin. Sağlayıcıya standart sözleşme bilgi talebi yazmak ve yanıtları kayda geçirmek için isteğe bağlı bir skill vardır: `docs/ek-kaynaklar.md`, 4. bölüm.

| Araç | Sağlayıcının sözleşme tarafı | Aktarım dayanağı | Belge / yazışma | Son kontrol |
|---|---|---|---|---|
| [Araç] | [ ] | [ ] | [ ] | [ ] |

## 2. Gizlilik düzeyleri
Her dosyanın `gizlilik` alanı şu üç değerden birini alır (ayrıntı: `docs/gizlilik-duzeyleri.md`):

| Düzey | Anlamı | Hangi araçlar |
|---|---|---|
| `standart` | Olağan dosya | [ ] |
| `hassas` | Özel nitelikli veri, ceza, aile, ticari sır | [ ] |
| `yerel` | Bulut araçlarına hiç verilmez | Yalnızca yerel model |

## 3. Araca verilmeyecek veriler
[Örneğin: kimlik numaraları, sağlık verisi, çocuklara ilişkin bilgiler, müvekkilin açıkça yasakladığı belgeler.]

## 4. Maskeleme ve anonimleştirme
[Hangi dosyalarda belge yapay zekâ aracına verilmeden önce maskelenir, hangi araçla, raporu kim kontrol eder, anahtar dosyası nerede tutulur. Kasadaki düzen: `docs/maskeleme.md`.]

## 5. Çıktının denetimi
- Her karar künyesi ve madde atfı kaynağından doğrulanır.
- Ajanın yazdığı metin avukat okumadan büro dışına çıkmaz.
- [Kim gözden geçirir, nasıl kayıt altına alınır.]

## 6. Müvekkilin bilgilendirilmesi
[Aydınlatma metninde ve ücret sözleşmesinde nasıl yer alır.]

## 7. Gözden geçirme
Bu politika [aralık] bir ve kullanılan araçların koşulları değiştiğinde gözden geçirilir. Son gözden geçirme: [tarih]

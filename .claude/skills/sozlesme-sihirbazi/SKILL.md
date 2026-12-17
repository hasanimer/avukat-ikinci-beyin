---
name: sozlesme-sihirbazi
description: Sözleşmeyi soru sorarak adım adım hazırlar. Şablonu seçer, soru formunu kaydeder, cevapları toplar ve açık soruları gösteren bir taslak üretir. Kullanıcı "sözleşme sihirbazı", "sözleşmeyi birlikte hazırlayalım", "kira sözleşmesi hazırla", "gizlilik sözleşmesi lazım", "sulh protokolü yaz" dediğinde kullan. Dilekçe ve ihtarname için dilekce-taslak uygundur.
---

# Sözleşme sihirbazı

## Hazırlık

1. Sözleşmenin ait olduğu dosyayı kesinleştir. Dosya yoksa önce `yeni-dosya` akışını öner. `dosya.md` ön bilgisini oku. Bulut modeliyle çalışıyorsan ve dosya `yerel` ise dur. Formu ve taslağı açamayacağını söyle, yerel modelle çalışmayı öner.
2. `python3 araclar/sozlesme_sihirbazi.py --liste` çalıştır ve kullanıcının işine uyan şablonu seç. Büronun kendi şablonu varsa onu öne al. Uygun şablon yoksa en yakın şablonu öner ve farkını söyle. Şablonun başındaki `not` uyarısını kullanıcıya aktar.
3. `python3 araclar/sozlesme_sihirbazi.py --form <şablon>` çıktısını `10-dosyalar/<dosya>/taslaklar/YYYY-AA-GG-<şablon>-cevaplar.md` olarak kaydet. Aynı adda dosya varsa üzerine yazma; yeni bir ad seç ya da mevcut formdan devam et.

## Sorular

1. Soruları kullanıcıya küçük gruplar hâlinde sor: önce Temel bilgiler tablosu, sonra her bölüm. Her turda en fazla üç bölüm sor ve kalan bölüm sayısını söyle.
2. `dosya.md`, `kronoloji.md` ve izin verilen belgelerden bulunabilen cevabı kaynağıyla birlikte öner ve kullanıcıya onaylat. Onaylanmayan olguyu forma yazma.
3. Bilinmeyen tarihi, tutarı, kimlik ve adres bilgisini tahmin etme; boş bırak. Kimlik numarası ve adres yalnızca kullanıcı verirse ya da dosyadaki belgede açıkça varsa yazılır.
4. Kullanıcının kararlaştırdığı hususu sözleşme diliyle forma yaz. Cezai şart oranı, artış sınırı, güvence sınırı veya yetkili mahkeme gibi kurallara bağlı hükümleri hafızadan yazma. Dayanağı `30-bilgi/` notundan ya da bağlı kaynaktan aynı oturumda doğrula, doğrulayamadığını açık soru bırak.
5. Her turdan sonra cevapları formun ilgili başlığının altına ekle. `>` ile başlayan soru satırlarını silme, başlıkları değiştirme.

## Taslak

1. `python3 araclar/sozlesme_sihirbazi.py --taslak <form yolu>` çalıştır. Çıkış 1 ise açık soruları ve uyarıları kullanıcıya listele. Çıkış 2 ise nedenini söyle ve formu başka yolla açma.
2. Çıktıyı `10-dosyalar/<dosya>/taslaklar/YYYY-AA-GG-<şablon>.md` olarak kaydet. Aynı adda dosya varsa üzerine yazma.
3. Taslağı `yazim-kilavuzu` akışıyla yalnız yazım ve noktalama yönünden gözden geçir. İçeriği değiştirme.
4. `yapilacaklar.md` dosyasına "sözleşme taslağını gözden geçir" maddesini ekle. `50-takip/gunluk.md` dosyasına dosya numarasıyla tek satır yaz; ad ve tutar yazma.
5. Kullanıcıya taslağın yolunu, açık soruları ve doğrulanacak hükümleri bildir.

Taslağı kimseye gönderme, imzaya sunma, hiçbir sisteme yükleme.

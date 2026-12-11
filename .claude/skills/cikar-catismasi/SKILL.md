---
name: cikar-catismasi
description: Yeni bir iş almadan önce çıkar çatışması taraması yapar. Kullanıcı "çıkar çatışması", "bu kişiyle çalıştık mı", "karşı tarafı tara", "iş kabul kontrolü" dediğinde kullan.
---

# Çıkar çatışması taraması

1. Taranacak adları topla: muhtemel müvekkil, karşı taraf, bunların bilinen ortakları, bağlı şirketleri ve yakınları. Yazım farklarını (unvan kısaltmaları, evlilik öncesi soyadı, şirket unvanının kısa ve uzun hâli) çoğalt.
2. Her adı `python3 araclar/ara.py "<ad>"` ile ara; betik Türkçe harfe duyarsızdır, `.udf` metinlerini de tarar. Bakılacak yerler: `20-muvekkiller/`, `10-dosyalar/` (kapalı dosyalar dâhil; `dosya.md` taraf tabloları ve `karsi_taraf` alanı), `00-gelen/`. Betiğin sonunda saydığı taranmayan yolları not et.
3. Sınırlar (bulut modeliyle çalışıyorsan):
   - `yerel` dosyalarda yalnızca `dosya.md` ön bilgisindeki `muvekkil` ve `karsi_taraf` alanlarına bak; içeriği tarama. `yerel` dosyası olan müvekkilin `20-muvekkiller/` notunda da yalnızca ön bilgiye (`ad`) bak.
   - `hassas` dosyaların `belgeler/` klasöründe yalnızca maskeli kopyalar taranır.
   - Tarafı etiketle (`[ŞİRKET_1]` gibi) yazılmış dosyaları eşleştiremezsin. Anahtar dosyasına bakma.
   - `dosya.md` dosyası okunamayan (erişim engeli, bozuk ön bilgi) klasörü taranmamış say.
   - Bu gruplardaki dosyaları raporda "taranamadı" başlığıyla tek tek say. Taranamayan tek bir dosya bile varsa sonuç en iyi ihtimalle "belirsiz"dir; "eşleşme yok" yazma.
4. Her eşleşme için bildir: hangi dosya, kişi o dosyada hangi sıfatta, dosya açık mı kapalı mı.
5. Sonucu üç gruptan birine koy ama kararı verme:
   - **Eşleşme yok** (her yer tarandı, hiçbir ad çıkmadı)
   - **Eşleşme var, değerlendirilmeli** (örneğin karşı taraf eski müvekkil)
   - **Belirsiz** (ad benzerliği var ve aynı kişi olup olmadığı doğrulanmalı, ya da taranamayan dosya var)
6. Tarama yalnızca bu depodaki kayıtları kapsar. Bunu raporda açıkça yaz; depoda olmayan eski işler için avukatın kendi kayıtlarına bakması gerekir.
7. Sonuç "eşleşme yok" değilse iş, avukat açıkça karar verene kadar alınmış sayılmaz: dosya açma, müvekkil notu yazma. İş alınırsa taramanın tarihini, sonucunu ve taranamayanları müvekkil notuna işle.

İşin kabul edilip edilemeyeceğine avukat, meslek kurallarına göre karar verir.

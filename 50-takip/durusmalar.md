# Duruşmalar

Tarihler UYAP'taki kayıtla karşılaştırılarak girilir. Her duruşma tek satırdır ve yedi hücre taşır; hücre sayısı başlıkla tutmayan satır okunamaz, denetim bunu hata sayar ve oturum başı özeti en üstte uyarır.

- **Tarih:** `GG.AA.YYYY`. **Saat:** `10.00`.
- **Mahkeme:** Yer adı, numara ve tür, kısaltmasız: `Bakırköy 8. Asliye Ceza Mahkemesi`, `Silivri Asliye Ceza Mahkemesi`, `İnegöl Sulh Ceza Hâkimliği`. İzinli hakim listeleriyle eşleştirme bu biçime dayanır; planlı duruşmada bu biçimde olmayan hücreyi denetim uyarır.
- **Dosya:** Dosya numarası. Bu tablo git'te izlenir; müvekkil adı yazılmaz.
- **Durum:** `planli`, `yapildi`, `ertelendi`, `iptal`. Karşılaştırmada büyük/küçük harf, Türkçe harf (`planlı` = `planli`), boşluk ve ters tırnak fark etmez; bu dört değerin dışındaki her şey "tanımsız durum" hatasıdır.

Ertelenen duruşmanın satırı silinmez; durumu `ertelendi` yapılır ve yeni tarih için yeni satır açılır. Dosya kapanırken yapılmayacak duruşma `iptal` olur.

| Tarih | Saat | Dosya | Mahkeme | İşlem | Hazırlık notu | Durum |
|---|---|---|---|---|---|---|
| 12.03.2026 | 10.00 | 2026-001 (örnek) | [Mahkeme] | Ön inceleme | `notlar/2026-03-12-durusma.md` | planli |

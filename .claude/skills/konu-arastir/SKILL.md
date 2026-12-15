---
name: konu-arastir
description: Bir hukuki meseleyi araştırıp konu sayfası oluşturur veya günceller; bulunan kararları emsal notu olarak kaydeder. Konu sayfası oluşturan veya güncelleyen araştırmalarda kullan. Yalnızca emsal araması ve karar karşılaştırması için emsal-bul kullan.
---

# Konu araştırması

1. Soruyu tek cümlede netleştir: hangi hukuki mesele, hangi olgular, kimin lehine aranıyor. Belirsizse sor.
2. Önce depoya bak: `30-bilgi/konular/`, `30-bilgi/emsal/`, `30-bilgi/mevzuat/`. Var olan bilgiyi yeniden aratma.
3. Karar derlemeleri kuruluysa (`docs/ek-kaynaklar.md`) önce orada konu başlığına göre ara: hangi kararların bulunduğunu ve nasıl tasnif edildiğini gösterir. Oradan aldığın her karar alıntıdır ve doğrulanmamıştır; sonraki adımda resmî kaynaktan tam metnini ara.
4. Bağlı hukuk kaynağı araçlarıyla ara: önce mevzuat (yürürlükteki madde metni), sonra içtihat. Kaynak aracı bağlı değilse bunu söyle ve dur; hafızadan karar yazma.
5. İçtihat ararken leh ve aleyh kararları birlikte topla. Daireler arasında görüş ayrılığı, içtihadı birleştirme kararı veya yakın tarihli içtihat değişikliği var mı kontrol et.
6. İşe yarayan her karar için `emsal-kaydet` iş akışını uygula; her madde için `40-sablonlar/notlar/mevzuat.md` şablonuyla mevzuat notu aç. Konu sayfasının "Süreler" bölümüne süre uzunluğunu yalnızca bu adımda kaynaktan aldığın madde metnine dayanarak yaz; kaynak yoksa bölümü boş bırak ve bunu "Açık sorular" bölümüne yaz.
7. `40-sablonlar/notlar/konu.md` şablonuyla konu sayfasını yaz veya güncelle. "Karşı görüşler ve riskler" bölümünü boş bırakma; aleyhe bir şey bulamadıysan ne aradığını yaz. Yaptığın aramaları (araç, sorgu) ve bakamadıklarını "Kaynak aramaları" bölümüne işle.
8. Sayfa anonimdir: dosyaya özgü ad ve ayrıntı yazma. Dosyaya özgü değerlendirmeyi dosyanın `notlar/` klasörüne `40-sablonlar/notlar/arastirma.md` şablonuyla ayrı bir araştırma notu olarak kaydet. Bağlantı tek yönlüdür: araştırma notundan konu sayfasına bağlantı ver; konu sayfasına dosya notunun adını ya da bağlantısını yazma.
9. `guncelleme` tarihini bugüne çek; `50-takip/gunluk.md` dosyasına satır ekle.
10. Kullanıcıya kısa cevabı, en güçlü üç dayanağı, en ciddi riski ve araştırılamayan noktaları bildir.

# Hukuk kaynağı bağlama

Depodaki "uydurma yok" kuralı, ajanın karar ve mevzuat metnine gerçekten ulaşabilmesine dayanır. Kaynak bağlı değilse ajan arama yapamaz ve notları `dogrulanmadi` olarak bırakır.

## Seçenekler

1. **MCP sunucusu:** İçtihat ve mevzuat araması sunan bir MCP sunucusunu ajanınıza bağlayın. Türk hukuku için açık kaynak ve ticari seçenekler vardır; hangisini seçerseniz seçin şunları kontrol edin:
   - Karar metnini mi yoksa yalnızca özetini mi döndürüyor?
   - Kaynağı (UYAP Emsal, Yargıtay, Danıştay, AYM, mevzuat.gov.tr) açıkça belirtiyor mu?
   - Arama sorgularınızı nerede işliyor ve saklıyor?
2. **Elle:** Kararı veya maddeyi resmî kaynaktan kendiniz bulup metni `00-gelen/` klasörüne koyun; ajan oradan işler.

## Karar derlemeleri

Resmî kaynağın yerini tutmayan ama araştırmayı hızlandıran isteğe bağlı bir kaynak da vardır: konu başlıklarına göre tasnif edilmiş emsal karar derlemeleri. Kurulum ve kullanım kuralları: `docs/ek-kaynaklar.md`. Derlemeden bulunan karar yine aşağıdaki anlamda doğrulanmalıdır.

## Doğrulama ne demek

Bir emsal notunda `dogrulama: dogrulandi` yazabilmek için ajan, künyedeki mahkeme, daire, esas, karar ve tarih bilgisini **o oturumda** kaynak metinle karşılaştırmış olmalıdır. Bir aracın "bulundu" demesi resmî kaynakla birebir eşleşme kanıtı değildir; dilekçede kullanmadan önce kritik kararları resmî kaynaktan bir kez de siz kontrol edin.

## Aramayı kayda geçirme

Araştırma notlarının "Kaynak aramaları" bölümüne hangi araçta hangi sorguyla arandığı yazılır. Böylece arama tekrarlanabilir ve neyin aranmadığı da görülür.

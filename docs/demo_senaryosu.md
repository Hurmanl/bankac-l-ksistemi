---
title: Kredi Riski Tahminleme - Canlı Demo Senaryosu (yaklaşık 5 dakika)
---

**Hazırlık:** `Baslat.bat` dosyasına çift tıklayın; tarayıcı kendisi açılır. Panel dolu gelir. Analist alanına adınızı yazın. İnternet gerekmez (ilk kurulum hariç). Siyah pencereyi kapatmayın.

| Süre | Yapılacak | Görülecek | Söylenecek |
|---|---|---|---|
| 0:00 | Açılış ekranını göster | Ayşe Y., 15.000 $: PD %97,2, RİSKLİ | "Sonuç kayıtlı modelden geliyor, eşik sabit %33." |
| 0:40 | Sarı uyarıyı göster | Yapay veri kalıbı | "Bu veri setinde %31 üstü kiracıların tamamı temerrütte. Riskin abartılı olabileceğini sistem kendisi söylüyor." |
| 1:20 | Senaryo tablosunu göster | 12.000 $: %7,4 UYGUN, 9.000 $: %6,9 UYGUN | "Tutar azalınca oran sınırın altına iniyor." |
| 2:00 | Ev sahipliğini **İpotekli**, kredi notunu **D** yap, **Hesapla** | PD %36,05 RİSKLİ; 12.000 $ ile %27,2 UYGUN | "Yapay kuralın dışındaki daha gerçekçi bir örnek." |
| 3:00 | Tutarı 14.000, vadeyi 36 yap, **Senaryo Ekle** | Tabloya yeni satır eklenir | "Kendi senaryomuzu da ekleyebiliyoruz." |
| 3:40 | Yalnız vadeyi 48 yap, **Senaryo Ekle** | Taksit değişir, PD aynı kalır | "Faiz ve vade modele girmiyor, yalnızca ödeme planını değiştiriyor." |
| 4:20 | Alttaki bilgi notunu göster | Karar destek açıklaması | "Kararı sistem değil, banka çalışanı veriyor." |

**Yedek plan:** Uygulama açılmazsa `reports/screenshots/panel.png` ve `panel_uygun.png` görüntülerini kullanın. 8600 doluysa uygulama başka bir port seçer ve adresi siyah pencereye yazar.

---
title: Kredi Riski Tahminleme - Canlı Demo Senaryosu (yaklaşık 6 dakika)
---

**Hazırlık:** `streamlit run app/streamlit_app.py`, tarayıcı %90 yakınlaştırma, Dashboard'da "Test setinden 25 gerçek kaydı ekle" düğmesine önceden basılmış olsun. İnternet kesilirse uygulama yine çalışır (yalnızca yazı tipi değişir).

| Süre | Ekran | Yapılacak | Söylenecek |
|---|---|---|---|
| 0:00 | Ana Dashboard | KPI kartlarını göster | "Kayıtlı analizlerin özeti." |
| 0:45 | Yeni Başvuru | Boş formda "Doğrula" (hata mesajları), sonra 1 numaralı test kaydını yükle | "Geçersiz veri tahmine gitmez." |
| 1:30 | Risk Analizi | Gösterge, faktörler, "Lojistik regresyon adım adım" sekmesi | "Sayı nereden geliyor, görebiliyoruz." |
| 2:45 | What-If | Gelir %20 artır, vadeyi 60 yap, senaryoyu kaydet | "Model aynı, girdi değişiyor." |
| 3:45 | Kredi Optimizasyonu | Eşik %16,67; sonra kenar çubuğundan %30 | "Politika öneriyi değiştiriyor." |
| 4:30 | Risk Haritası | Tutar x Gelir sekmesi | "Mavi çizginin solu eşik altı." |
| 5:00 | Portföy | ρ 0'dan 0,20'ye | "Kuyruk riski büyüyor." |
| 5:30 | Raporlama | PDF indir ve aç | "Karar çalışana ait; rapor dosyaya eklenir." |

**Yedek plan:** Uygulama açılmazsa `reports/screenshots/` klasöründeki görüntüler kullanılır.

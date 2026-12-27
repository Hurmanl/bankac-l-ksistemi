---
title: Kredi Riski Tahminleme - Canlı Demo Senaryosu (yaklaşık 6 dakika)
---

**Hazırlık:** `Baslat.bat` ile uygulamayı açın (http://localhost:8600), tarayıcıyı %90 yakınlaştırın. Uygulama gerçek bir test kaydıyla dolu açılır, ekstra hazırlık gerekmez. İnternet kesilirse uygulama yine çalışır (yalnızca yazı tipi değişir).

| Süre | Menü / bölüm | Yapılacak | Söylenecek |
|---|---|---|---|
| 0:00 | Başvuru Analizi (açılış ekranı) | Ekran dolu gelir: Test örneği #1, 17.000 $. Özet kartını göster | "Eğitimde görülmemiş gerçek bir kayıt: ödememe ihtimali %36,6, puan 63,4, gereken 75." |
| 0:45 | Başvuru Analizi, Nedenler | İlk nedeni göster: kredi/gelir oranı %34 | "En büyük neden, istenen tutarın gelire göre yüksek olması." |
| 1:15 | Başvuru Analizi, Öneri | Talep ve öneri sütunlarını karşılaştır | "15.000 $ eşiğe uyuyor; taksit ve toplam faiz de düşüyor." |
| 2:00 | Senaryolar, Ne olursa? | Geliri önce %10, sonra %20 artır | "Risk basamaklı değişiyor: %10 yetmiyor, %20 sınırı geçiyor." |
| 3:00 | Senaryolar, En yüksek tutar | "Eşik değişirse öneri nasıl değişir?" tablosunu göster | "Politika öneriyi değiştiriyor." |
| 3:45 | Senaryolar, Risk haritası | Tutar × Konut durumu sekmesi | "Kiracılarda ani sıçrama var; veri setindeki yapay kuraldan geliyor." |
| 4:30 | Senaryolar, Portföy | Korelasyon ρ değerini 0'dan 0,20'ye getir | "Kuyruk riski büyüyor." |
| 5:00 | Model ve Rapor, Rapor indir | PDF indir ve aç | "Karar çalışana ait; rapor dosyaya eklenir." |
| 5:30 | Model ve Rapor, Model başarısı | "Veri sorunları" sekmesi | "Skor 0,869; yapay gruplar çıkınca 0,766. Bunu saklamıyoruz." |

**Yedek plan:** Uygulama açılmazsa `reports/screenshots/` klasöründeki görüntüler kullanılır.

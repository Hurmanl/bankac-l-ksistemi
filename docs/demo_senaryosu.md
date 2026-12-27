---
title: Kredi Riski Tahminleme - Canlı Demo Senaryosu (yaklaşık 6 dakika)
---

**Hazırlık:** `Baslat.bat` ile uygulamayı açın (http://localhost:8600), tarayıcıyı %90 yakınlaştırın. Uygulama gerçek bir test kaydıyla dolu açılır, ekstra hazırlık gerekmez. İnternet kesilirse uygulama yine çalışır (yalnızca yazı tipi değişir).

| Süre | Menü / bölüm | Yapılacak | Söylenecek |
|---|---|---|---|
| 0:00 | Başvuru Analizi (açılış ekranı) | Ekran dolu gelir: Test örneği #1. Özet kartını göster, "Senaryo dene" sekmesinde bir senaryo ekle | "Eğitimde görülmemiş gerçek bir kayıt: ödememe ihtimali %31,3, puan 68,7, altında nedenleri." |
| 1:00 | Başvuru Analizi | "Teknik detay" sekmesi, "Lojistik regresyon adım adım" | "Sayı nereden geliyor, görebiliyoruz." |
| 2:00 | Senaryolar, Ne olursa? | Geliri %20 artır, vadeyi 60 ay yap, senaryoyu kaydet | "Model aynı, girdi değişiyor." |
| 3:00 | Senaryolar, En yüksek tutar | Soldaki "Bankanın kuralları" bölümünde "70 puan (en fazla %30 risk)" seç, sonra geri al | "Politika öneriyi değiştiriyor." |
| 3:45 | Senaryolar, Risk haritası | Tutar x Gelir sekmesi | "Mavi çizgi inceleme eşiği." |
| 4:30 | Senaryolar, Portföy | Korelasyon ρ değerini 0'dan 0,20'ye getir | "Kuyruk riski büyüyor." |
| 5:00 | Model ve Rapor, Rapor indir | PDF indir ve aç | "Karar çalışana ait; rapor dosyaya eklenir." |
| 5:30 | Model ve Rapor, Model başarısı | ROC sekmesi | "Sayılar modelin görmediği test verisinden." |

**Yedek plan:** Uygulama açılmazsa `reports/screenshots/` klasöründeki görüntüler kullanılır.

---
title: Kredi Riski Tahminleme - Canlı Demo Senaryosu (yaklaşık 6 dakika)
---

**Hazırlık:** `Baslat.bat` ile uygulamayı açın (http://localhost:8600), tarayıcıyı %90 yakınlaştırın. Özet ekranı dolu görünsün istiyorsanız "Test setinden 25 gerçek kaydı analiz edip ekle" düğmesine önceden basın. İnternet kesilirse uygulama yine çalışır (yalnızca yazı tipi değişir).

| Süre | Menü / bölüm | Yapılacak | Söylenecek |
|---|---|---|---|
| 0:00 | Başvuru Analizi (açılış ekranı) | "Örnek başvuru" düğmesine bas, "Senaryo dene" sekmesinde bir senaryo ekle | "Tek tıkla gerçek bir test kaydı: ödememe ihtimali, eşiğe göre durum, üç neden." |
| 1:00 | Başvuru Analizi | "Teknik detay" sekmesi, "Lojistik regresyon adım adım" | "Sayı nereden geliyor, görebiliyoruz." |
| 2:00 | Senaryolar, Ne olursa? | Geliri %20 artır, vadeyi 60 ay yap, senaryoyu kaydet | "Model aynı, girdi değişiyor." |
| 3:00 | Senaryolar, En yüksek tutar | Soldaki "Bankanın kuralları" bölümünde "70 puan (en fazla %30 risk)" seç, sonra geri al | "Politika öneriyi değiştiriyor." |
| 3:45 | Senaryolar, Risk haritası | Tutar x Gelir sekmesi | "Mavi çizgi inceleme eşiği." |
| 4:30 | Senaryolar, Portföy | Korelasyon ρ değerini 0'dan 0,20'ye getir | "Kuyruk riski büyüyor." |
| 5:00 | Model ve Rapor, Rapor indir | PDF indir ve aç | "Karar çalışana ait; rapor dosyaya eklenir." |
| 5:30 | Model ve Rapor, Model başarısı | ROC sekmesi | "Sayılar modelin görmediği test verisinden." |

**Yedek plan:** Uygulama açılmazsa `reports/screenshots/` klasöründeki görüntüler kullanılır.

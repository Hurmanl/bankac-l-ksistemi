---
title: Kredi Riski Tahminleme - Aşama Aşama Ne Yaptık, Neden, Nasıl
---

## 1. Veri setini bulma ve doğrulama
- **Ne yaptık?** 396.030 x 27 boyutlu dosyayı bulduk, SHA-256 ile sabitledik, iki alternatifle karşılaştırdık.
- **Neden?** Yanlış sürümle çalışmak bütün sonuçları geçersiz kılar.
- **Nasıl?** GitHub'daki herkese açık kopyadan indirip satır, sütun, sınıf sayılarını inceledik.
- **Kazancı:** Her sayı yeniden üretilebilir.
- **Hocaya:** "Kopyanın kaynağını ve sınırını raporda açıkça yazdık."

## 2. Sızıntı kontrolü
- **Ne?** Başvuru anında bilinmeyen sütunları ve adresi çıkardık.
- **Neden?** Gerçek hayatta elimizde olmayacak bilgiyle başarı ölçmek yanıltıcıdır.
- **Nasıl?** Her sütun için "bu bilgi ne zaman oluşuyor?" diye sorduk; posta kodu bazında temerrüt oranına baktık.
- **Kazancı:** Dürüst bir model.
- **Hocaya:** "Faizi ekleseydik skor 0,727 olurdu ama sahte olurdu."

## 3. Ön işleme ve EDA
- **Ne?** Temizlik, türetilen özellikler, 14 grafik.
- **Neden?** Modelden önce veriyi tanımak gerekir.
- **Nasıl?** İstatistikleri yalnızca eğitimden öğrenen FeatureBuilder.
- **Kazancı:** Eğitimde ve uygulamada aynı dönüşüm.
- **Hocaya:** "Test verisi hiçbir dönüşüm kuralını etkilemedi."

## 4. Modeller ve kalibrasyon
- **Ne?** LR, XGBoost, LightGBM.
- **Neden?** Açıklanabilir temel ile güçlü modeli karşılaştırmak.
- **Nasıl?** Ayar eğitim içinde, kalibrasyon doğrulamada, son ölçüm testte.
- **Kazancı:** Güvenilir olasılıklar.
- **Hocaya:** "Sadece sıralama değil, olasılığın doğruluğu da önemli."

## 5. Maliyet tabanlı eşik
- **Ne?** %16,67 başlangıç eşiği.
- **Neden?** Kaçan temerrüt, yanlış alarmdan pahalıdır (varsayım 5:1).
- **Nasıl?** C_FP/(C_FP+C_FN) ve doğrulama taraması.
- **Kazancı:** Eşik keyfi değil.
- **Hocaya:** "Oran varsayım; değiştirince eşik de değişir."

## 6. What-If ve optimizasyon
- **Ne?** Senaryo üretimi ve ızgara araması.
- **Neden?** Projenin karar desteği değeri burada.
- **Nasıl?** Bağımlı değişkenleri güncelleyip aynı modeli çalıştırdık.
- **Kazancı:** "Hayır" yerine seçenek sunabilmek.
- **Hocaya:** "Bu nedensel tahmin değil, model simülasyonu."

## 7. SHAP, puan, harita, Monte Carlo
- **Ne?** Açıklama, akademik puan, iki boyutlu harita, portföy zararı.
- **Neden?** Anlaşılırlık ve portföy bakışı.
- **Nasıl?** TreeSHAP, log-odds ölçeklemesi, ızgara tahmini, tek faktörlü kopula.
- **Kazancı:** Tekil başvurudan portföye uzanan analiz.
- **Hocaya:** "SHAP log-odds cinsindendir; rho ve LGD varsayımdır."

## 8. Arayüz ve test
- **Ne?** Dört menülü Streamlit uygulaması (Özet, Başvuru Analizi, Senaryolar, Model ve Rapor), 55 test.
- **Neden?** Çalıştığını göstermek gerekir.
- **Nasıl?** pytest ve Streamlit AppTest.
- **Kazancı:** Demo güvenilirliği.
- **Hocaya:** "Bir test gerçek bir hata buldu; düzelttik."

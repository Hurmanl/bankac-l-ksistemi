---
title: Kredi Riski Tahminleme - Aşama Aşama Ne Yaptık, Neden, Nasıl
---

## 1. Veri setini seçme ve doğrulama
- **Ne yaptık?** 32.581 x 12 boyutlu Credit Risk Dataset'i seçtik, SHA-256 ile sabitledik, iki alternatifle karşılaştırdık.
- **Neden?** Alanları başvuruda kolay sorulur, tutar ve gelir senaryolarına uygundur.
- **Nasıl?** Satır, sütun, sınıf sayılarını inceledik; tekrarları ve hatalı yaş, çalışma süresi kayıtlarını sildik (kalan 32.409).
- **Kazancı:** Her sayı yeniden üretilebilir.
- **Hocaya:** "Verinin zayıf yanını da raporda açıkça yazdık."

## 2. Yapay eşikler ve sızıntı kontrolü
- **Ne?** Faiz ve kredi notunu çıkardık. Üç grupta gerçekçi olmayan keskin temerrüt sınırları bulduk.
- **Neden?** Gerçek hayatta elimizde olmayacak bilgi veya yapay kural, sahte başarı yaratır.
- **Nasıl?** Her sütun için "bu bilgi ne zaman oluşuyor?" diye sorduk; konut, gelir ve oran dilimlerinde temerrüde baktık.
- **Kazancı:** Dürüst ölçüm: tüm testte 0,869, yapay gruplar hariç 0,766.
- **Hocaya:** "Faiz ve notu ekleseydik 0,942 görünürdü ama sahte olurdu."

## 3. Ön işleme ve EDA
- **Ne?** Temizlik, kredi/gelir oranı, 14 grafik.
- **Neden?** Modelden önce veriyi tanımak gerekir.
- **Nasıl?** Medyan ve kırpma sınırını yalnızca eğitimden öğrenen FeatureBuilder.
- **Kazancı:** Eğitimde ve uygulamada aynı dönüşüm.
- **Hocaya:** "Test verisi hiçbir dönüşüm kuralını etkilemedi."

## 4. Modeller ve kalibrasyon
- **Ne?** LR, XGBoost, LightGBM.
- **Neden?** Açıklanabilir temel ile güçlü modeli karşılaştırmak.
- **Nasıl?** Ayar eğitim içinde, kalibrasyon doğrulamada, son ölçüm testte. Monotonluk kısıtı koyduk.
- **Kazancı:** Güvenilir olasılıklar ve tutarlı senaryolar.
- **Hocaya:** "Kısıtsız modelde 200 test başvurusunun 110 tanesinde gelir artınca risk yükseliyordu; kısıtla bu sorun kalktı."

## 5. Maliyet tabanlı eşik
- **Ne?** %25 eşik, yani en az 75 puan.
- **Neden?** Kaçan temerrüt, yanlış alarmdan pahalıdır (varsayım 3:1).
- **Nasıl?** C_FP/(C_FP+C_FN) = 1/4. Doğrulama verisinde maliyeti kontrol ettik, test verisine bakarak seçmedik.
- **Kazancı:** Eşik keyfi değil.
- **Hocaya:** "Oran varsayım; değiştirince eşik de değişir."

## 6. What-If, optimizasyon ve taksit
- **Ne?** Senaryo üretimi, en yüksek uygun tutar, taksit hesabı.
- **Neden?** Projenin karar desteği değeri burada.
- **Nasıl?** Kredi/gelir oranını yeniden hesaplayıp aynı modeli çalıştırdık; bütün tutarları denedik.
- **Kazancı:** "Hayır" yerine seçenek sunabilmek.
- **Hocaya:** "Bu nedensel tahmin değil, model simülasyonu. Vade veride yok, yalnızca taksiti etkiler."

## 7. SHAP, puan, harita, Monte Carlo
- **Ne?** Açıklama, akademik puan, iki boyutlu harita, portföy zararı.
- **Neden?** Anlaşılırlık ve portföy bakışı.
- **Nasıl?** TreeSHAP, log-odds ölçeklemesi, ızgara tahmini, tek faktörlü kopula.
- **Kazancı:** Tekil başvurudan portföye uzanan analiz.
- **Hocaya:** "SHAP log-odds cinsindendir; rho ve LGD varsayımdır."

## 8. Arayüz ve test
- **Ne?** Dört menülü Streamlit uygulaması (Özet, Başvuru Analizi, Senaryolar, Model ve Rapor), 64 test.
- **Neden?** Çalıştığını göstermek gerekir.
- **Nasıl?** pytest ve Streamlit AppTest.
- **Kazancı:** Demo güvenilirliği.
- **Hocaya:** "Bir test gerçek bir hata buldu; düzelttik."

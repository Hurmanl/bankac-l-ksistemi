---
title: Kredi Riski Tahminleme - Aşama Aşama Ne Yaptık, Neden, Nasıl
---

## 1. Veri setini seçme ve doğrulama
- **Ne yaptık?** 32.581 x 12 boyutlu Credit Risk Dataset'i seçtik, SHA-256 ile sabitledik, iki alternatifle karşılaştırdık.
- **Neden?** Alanları başvuruda kolay sorulur, tutar ve gelir senaryolarına uygundur.
- **Nasıl?** Satır, sütun, sınıf sayılarını inceledik; tekrarları ve hatalı yaş, çalışma süresi kayıtlarını sildik (kalan 32.409).
- **Kazancı:** Her sayı yeniden üretilebilir.
- **Hocaya:** "Verinin zayıf yanını da raporda açıkça yazdık."

## 2. Yapay eşikler ve kredi notu
- **Ne?** Faizi çıkardık, kredi notunu bıraktık. Üç grupta gerçekçi olmayan keskin temerrüt sınırları bulduk.
- **Neden?** Yapay kural ve cevabı taşıyan bilgi skoru olduğundan iyi gösterir.
- **Nasıl?** Her birini çıkarıp testi yeniden ölçtük.
- **Kazancı:** ROC-AUC 0,949; yapay gruplar hariç 0,912; kredi notu olmadan 0,908.
- **Hocaya:** "Kredi notunun başvuru anında hazır olduğunu varsaydık ve etkisini ölçtük."

## 3. Ön işleme ve EDA
- **Ne?** Temizlik, kredi/gelir oranı, 14 grafik, %80 / %20 ayrım.
- **Neden?** Modelden önce veriyi tanımak gerekir.
- **Nasıl?** Medyan, ölçekleme ve one-hot tek bir Pipeline içinde, yalnızca eğitimden öğrenildi.
- **Kazancı:** Eğitimde ve panelde aynı dönüşüm.
- **Hocaya:** "Test verisi hiçbir dönüşüm kuralını etkilemedi."

## 4. Modeller
- **Ne?** Lojistik Regresyon, Random Forest, XGBoost.
- **Neden?** Açıklanabilir temel ile güçlü modelleri karşılaştırmak.
- **Nasıl?** Aynı eğitim ve test verisi, aynı ölçütler.
- **Kazancı:** XGBoost en iyisi: 0,949 (Random Forest 0,933, Lojistik Regresyon 0,873).
- **Hocaya:** "Çapraz doğrulama 0,944; sonuç şans eseri değil."

## 5. Maliyet tabanlı eşik
- **Ne?** Sabit %33 eşik.
- **Neden?** Kaçan temerrüt, yanlış alarmdan pahalıdır (varsayım 3:1).
- **Nasıl?** 0,10-0,90 arasını 0,01 adımla taradık.
- **Kazancı:** %50'ye göre 51 riskli müşteri daha yakalanıyor.
- **Hocaya:** "Eşiği test verisinde taradık, bu bir sınırlılık. Yalnız eğitim verisiyle %28 çıkıyor, ceza farkı küçük."

## 6. What-If ve ödeme planı
- **Ne?** Tutar, faiz ve vade senaryoları; taksit, toplam geri ödeme, toplam faiz.
- **Neden?** Projenin karar desteği değeri burada.
- **Nasıl?** Tutar değişince kredi/gelir oranı yeniden hesaplanır, aynı model çalışır.
- **Kazancı:** "Hayır" yerine seçenek sunabilmek.
- **Hocaya:** "Bu nedensel tahmin değil, model simülasyonu. Faiz ve vade PD'yi değiştirmez."

## 7. SHAP, en yüksek tutar, harita, Monte Carlo
- **Ne?** Rapor için ek analizler.
- **Neden?** Modelin nasıl davrandığını ve portföy etkisini görmek.
- **Nasıl?** `scripts/analiz.py` hepsini ana modelden üretir.
- **Kazancı:** Tekil başvurudan portföye uzanan analiz.
- **Hocaya:** "SHAP log-odds cinsindendir; rho ve LGD varsayımdır."

## 8. Panel, servis ve test
- **Ne?** Tek sayfa panel (web/index.html), FastAPI servisi (web/api.py), 84 test.
- **Neden?** Modelin gerçekten çalıştığını göstermek gerekir.
- **Nasıl?** Panel `POST /api/what-if` adresine istek atar; hesap serviste yapılır.
- **Kazancı:** Ekranda uydurma sonuç olamaz.
- **Hocaya:** "Panel ile model aynı sonucu veriyor mu diye test yazdık."

---
title: Kredi Riski Tahminleme - Hocanın Sorabileceği Sorular ve Cevaplar
---

## Problem ve sistem

**1. Projenin amacı nedir?**

Temerrüt olasılığını tahmin etmek, açıklamak, senaryoları karşılaştırmak ve eşiğe uygun tutarı aramak. Karar çalışanındır.

**2. Neden otomatik onay/ret yok?**

Model hata yapar, ayırma gücü orta düzeydedir ve kredi kararı hesap verebilir bir insan gerektirir.

**3. Karar destek sistemi ile tahmin modeli farkı nedir?**

Model yalnızca olasılık verir; sistem doğrulama, açıklama, senaryo, optimizasyon ve raporlama ekler.

**4. Üç aktör kimdir?**

Banka çalışanı, karar destek sistemi, ML modeli.

**5. Temerrüt nasıl tanımlandı?**

loan_status = Charged Off ise 1, Fully Paid ise 0.

**6. Sonuçlanmamış krediler ne olurdu?**

Eğitim dışı bırakılır; başarılı sayılmaz. Kullandığımız alt kümede yok.

## Veri

**7. Veriyi nereden aldınız?**

Kaggle erişilemediği için GitHub'daki herkese açık bir kopyadan; boyut 396.030 x 27 ve SHA-256 özeti kayıtlı. Özgün dosyayla bayt düzeyinde karşılaştırılmadı.

**8. Neden LendingClub?**

Büyük, gelir, tutar ve vade bilgisi var; What-If için uygun.

**9. Credit Risk Dataset neden değil?**

Kredi/gelir >= 0,31 olan kiracıların tamamı temerrüt; yapay kural. Vade de yok.

**10. German Credit neden değil?**

1.000 kayıt, gelir yok, eski.

**11. Eksik veriler?**

En çok mort_acc (%9,5), emp_title, emp_length. Sayısal eksikler eğitim medyanıyla doldurulur.

**12. Neden satır silmediniz?**

Bilgi kaybı ve yanlılık yaratır. Yalnızca geliri sıfır olan kayıt çıkarıldı.

**13. Aykırı değerler?**

Mantıksız DTI ve kullanım oranları eksik sayıldı; uçlar eğitimden öğrenilen %99,5 sınırında kırpıldı.

**14. Sınıf dengesizliği için SMOTE neden yok?**

Olasılıkları bozar. Kalibre olasılık istiyoruz; dengesizliği eşikle yönetiyoruz.

**15. Veri Türkiye'ye uygulanabilir mi?**

Hayır, doğrudan değil. Farklı ülke, ürün, dönem ve yalnızca onaylanmış krediler.

**16. Seçim yanlılığı nedir?**

Reddedilen başvuruların sonucu bilinmez; model yalnızca onaylananlardan öğrenir.

## Sızıntı

**17. Veri sızıntısı nedir?**

Tahmin anında bilinmeyen bilginin eğitime girmesi; testte sahte başarı yaratır.

**18. int_rate neden çıkarıldı?**

Faiz platformun risk değerlendirmesinden sonra belirlenir.

**19. installment neden çıkarıldı?**

Faiz, tutar ve vadeden hesaplanır; faizi taşır.

**20. Sızıntının etkisini ölçtünüz mü?**

Evet: int_rate ve sub_grade eklenince ROC-AUC 0,701'den 0,727'ye çıkıyor.

**21. Adreste ne buldunuz?**

Bazı posta kodları %100, bazıları %0 temerrüt. Yapay sızıntı; çıkarıldı.

**22. verification_status neden yok?**

Kredi verenin iç sürecine bağlı; eklenince kazanç küçük (0,701 -> 0,705).

**23. Ön işleme sızıntısını nasıl önlediniz?**

Medyan, kırpma sınırı ve ölçekleme yalnızca eğitimde fit edildi.

## Modeller

**24. Lojistik regresyon nasıl çalışır?**

z = beta0 + toplam(beta_i x_i); P = 1/(1+e^-z). Katsayılar log-loss en aza indirilerek bulunur.

**25. Katsayı nasıl yorumlanır?**

Standartlaştırılmış özellikte 1 std artış odds'u e^beta ile çarpar; diğerleri sabitken.

**26. XGBoost nedir?**

Her ağacın önceki hataları düzelttiği gradyan artırma yöntemi.

**27. Overfitting'i nasıl kontrol ettiniz?**

Erken durdurma, derinlik, min_child_weight, lambda, alt örnekleme ve ayrı test seti.

**28. Hiperparametreler nasıl seçildi?**

14 rastgele deneme, eğitim içinden ayrılan dilimde log-loss.

**29. Monotonluk kısıtı nedir?**

Seçili özellik artarken tahmin yalnız bir yönde değişebilir. Bedeli yaklaşık 0,003 ROC-AUC.

**30. Neden ana model XGBoost?**

LR'den iyi, LightGBM'e çok yakın, TreeSHAP ile açıklanabilir ve istenen temel modellerden.

**31. LightGBM sonucu?**

Test ROC-AUC 0,701; XGBoost ile hemen hemen aynı.

## Metrikler ve eşik

**32. Accuracy neden yanıltıcı?**

Herkes öder diyen model %80,4 alır ama hiç temerrüt yakalamaz.

**33. Precision ve recall?**

Precision: işaretlenenlerin kaçı gerçekten temerrüt. Recall: temerrütlerin kaçı yakalandı.

**34. ROC-AUC 0,70 ne demek?**

Rastgele bir temerrütlü, rastgele bir ödeyenden yaklaşık %70 olasılıkla daha yüksek skor alır.

**35. PR-AUC neden?**

Dengesiz sınıfta pozitif sınıfa odaklanır; taban çizgisi temerrüt oranıdır.

**36. Brier skoru?**

Olasılık ile gerçekleşen (0/1) arasındaki ortalama kare fark; düşük iyidir.

**37. Kalibrasyon nedir, nasıl yapıldı?**

Tahmin edilen olasılığın gözlenen sıklığa uyması. Doğrulama setinde Platt ölçeklemesi.

**38. 0,1667 nereden geliyor?**

C_FP/(C_FP+C_FN) = 1/6. p\*5 > (1-p)\*1 koşulundan.

**39. 5:1 gerçek mi?**

Hayır, akademik varsayım. Arayüzden değiştirilebilir.

**40. Bu eşikte kaç kişi incelemeye gider?**

Test setinin yaklaşık yarısı; bu operasyonel bir maliyettir.

## What-If, optimizasyon, açıklama

**41. What-If'te model yeniden eğitilir mi?**

Hayır. Aynı model yeni girdiyle tahmin yapar.

**42. Gelir değişince ne güncellenir?**

DTI, kredi/gelir, anapara yükü, bakiye/gelir.

**43. What-If nedensel mi?**

Hayır. Modelin o profile ne dediğini gösterir.

**44. Optimizasyon nasıl çalışır?**

Tutar x vade ızgarasının tamamında tahmin; destek içinde ve eşik altındaki en büyük tutar.

**45. Neden ikili arama değil?**

Monotonluğun her durumda geçerli olduğunu varsaymamak için; 160 kombinasyon zaten hızlı.

**46. Uygun tutar yoksa?**

Sistem açıkça 'bulunamadı' der.

**47. SHAP nedir?**

Oyun teorisindeki Shapley değerine dayanan katkı dağıtımı; toplamları tahmini verir.

**48. SHAP değeri yüzde puan mı?**

Hayır, log-odds.

**49. Risk puanı nasıl hesaplanır?**

600 + 50/ln2 \* ln(((1-p)/p)/4), 300-850. Findeks değildir.

## Monte Carlo, teknik, etik

**50. Beklenen zarar?**

EL = PD x LGD x EAD.

**51. Bağımlılık modellendi mi?**

Evet, tek faktörlü Gauss kopulası; rho varsayımdır, kalibre edilmedi.

**52. %99 yüzdeliği ne demek?**

Simülasyonların %99'unda zarar bu değerin altındadır.

**53. Neden Streamlit?**

Python içinde hızlı ve çok sayfalı; React + FastAPI bu kapsam için fazla karmaşık.

**54. Testler neleri kapsıyor?**

51 test: girdi, sızıntı, what-if, optimizasyon, kayıt-yükleme, SHAP, Monte Carlo, rapor, performans, arayüz.

**55. Model adil mi?**

Ölçemiyoruz: veride korunan özellikler yok. Dolaylı vekil riski var.

**56. Gerçek bankada kullanılabilir mi?**

Hayır. Yerel veri, doğrulama, izleme, KVKK ve düzenleyici uyum gerekir.

**57. Model zamanla bozulur mu?**

Evet, veri kayabilir. PSI ve temerrüt takibi ile izlenmeli.

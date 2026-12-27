---
title: Kredi Riski Tahminleme - Hocanın Sorabileceği Sorular ve Cevaplar
---

## Problem ve sistem

**1. Projenin amacı nedir?**

Temerrüt olasılığını tahmin etmek, açıklamak, senaryoları karşılaştırmak ve eşiğe uygun tutarı aramak. Karar çalışanındır.

**2. Neden otomatik onay/ret yok?**

Model hata yapar, veride yapay kalıplar vardır ve kredi kararı hesap verebilir bir insan gerektirir.

**3. Karar destek sistemi ile tahmin modeli farkı nedir?**

Model yalnızca olasılık verir; sistem doğrulama, açıklama, senaryo, optimizasyon ve raporlama ekler.

**4. Üç aktör kimdir?**

Banka çalışanı, karar destek sistemi, ML modeli.

**5. Temerrüt nasıl tanımlandı?**

loan_status = 1 ise temerrüt, 0 ise ödenmiş.

**6. Veriyi nasıl temizlediniz?**

165 tekrarlanan satır, 100 yaş ve üstü 5 kayıt ve yaşla çelişen çalışma süresi olan 2 kayıt silindi. 32.581 kayıttan 32.409 kaldı.

## Veri

**7. Veriyi nereden aldınız?**

Kaggle'daki Credit Risk Dataset (Tse, 2020). SHA-256 özeti kayıtlı. Verinin nasıl toplandığı orada ayrıntılı belgelenmemiş.

**8. Neden bu veri seti?**

Alanları başvuruda kolay sorulur; gelir, tutar, yaş ve geçmiş ödeme bilgisi var; tutar ve gelir senaryolarına uygun.

**9. Neden LendingClub değil?**

Onu da denedik, sistem çalıştı (ROC-AUC 0,701). Daha büyük ve gerçek platform verisi ama form uzundu ve yaş yoktu. Skorlar farklı verilerde ölçüldüğü için doğrudan karşılaştırılamaz.

**10. German Credit neden değil?**

1.000 kayıt, gelir yok, eski.

**11. Eksik veriler?**

Yalnızca çalışma süresi (%2,7) ve faiz (%9,6). Faiz modele girmiyor; çalışma süresi eğitim medyanıyla dolduruluyor.

**12. Veride bir sorun buldunuz mu?**

Evet, yapay eşikler: kredi/gelir oranı %31 ve üstü olan 2.247 kiracının, geliri 48.000 $ altında olup ev tadilatı isteyen 408 kiracının tamamı temerrütte; geliri 20.000 $ altında olanların %81'i temerrütte.

**13. Yapay kayıtları neden silmediniz?**

Silmek veriyi istediğimiz gibi şekillendirmek olurdu. Bunun yerine etkisini ölçtük: çıkarılınca ROC-AUC 0,869'dan 0,766'ya iniyor. Uygulama bu bölgelerde uyarı veriyor.

**14. Sınıf dengesizliği için SMOTE neden yok?**

Olasılıkları bozar. Kalibre olasılık istiyoruz; dengesizliği eşikle yönetiyoruz.

**15. Veri Türkiye'ye uygulanabilir mi?**

Hayır. Ülkesi, dönemi ve para birimi bile belgelenmemiş; yerel veri gerekir.

**16. Seçim yanlılığı nedir?**

Reddedilen başvuruların sonucu bilinmezse model yalnızca onaylananlardan öğrenir. Bu veride reddedilenlerin olup olmadığı bilinmiyor.

## Sızıntı

**17. Veri sızıntısı nedir?**

Tahmin anında bilinmeyen bilginin eğitime girmesi; testte sahte başarı yaratır.

**18. Faiz neden çıkarıldı?**

Faiz, kredi verenin risk değerlendirmesinden sonra belirlenir.

**19. Kredi notu neden çıkarıldı?**

Kredi verenin kendi risk notudur; cevabın bir kısmını hazır taşır. Notu D olanlarda temerrüt oranı C'ye göre bir anda yaklaşık üç katına çıkıyor.

**20. Sızıntının etkisini ölçtünüz mü?**

Evet: faiz ve kredi notu eklenince ROC-AUC 0,869'dan 0,942'ye çıkıyor.

**21. Hazır kredi/gelir sütununu neden kullanmadınız?**

İki basamağa yuvarlanmış. Senaryolarda tutarlı olması için oranı tutar ve gelirden biz hesaplıyoruz.

**22. Vade neden modelde yok?**

Veri setinde vade yok. Uygulamada yalnızca taksit hesabında kullanılıyor; riski etkilemediği ekranda yazıyor.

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

Seçili özellik artarken tahmin yalnız bir yönde değişebilir. Bedeli 0,03 ROC-AUC. Kısıtsız modelde 200 test başvurusunun 110 tanesinde gelir artınca risk yükseliyordu.

**30. Neden ana model XGBoost?**

LR'den belirgin iyi (0,869 ve 0,800), LightGBM ile aynı düzeyde, TreeSHAP ile açıklanabilir.

**31. LightGBM sonucu?**

Test ROC-AUC 0,869; XGBoost ile hemen hemen aynı.

## Metrikler ve eşik

**32. Accuracy neden yanıltıcı?**

Herkes öder diyen model %78,1 alır ama hiç temerrüt yakalamaz.

**33. Precision ve recall?**

Precision: işaretlenenlerin kaçı gerçekten temerrüt. Recall: temerrütlerin kaçı yakalandı.

**34. ROC-AUC 0,87 ne demek?**

Rastgele bir temerrütlü, rastgele bir ödeyenden yaklaşık %87 olasılıkla daha yüksek skor alır. Yapay gruplar çıkınca bu %77'ye iner.

**35. PR-AUC neden?**

Dengesiz sınıfta pozitif sınıfa odaklanır; taban çizgisi temerrüt oranıdır.

**36. Brier skoru?**

Olasılık ile gerçekleşen (0/1) arasındaki ortalama kare fark; düşük iyidir.

**37. Kalibrasyon nedir, nasıl yapıldı?**

Tahmin edilen olasılığın gözlenen sıklığa uyması. Doğrulama setinde Platt ölçeklemesi.

**38. %25 eşiği nereden geliyor?**

C_FP/(C_FP+C_FN) = 1/4. p\*3 > (1-p)\*1 koşulundan. Puan olarak en az 75.

**39. 3:1 gerçek mi?**

Hayır, ekibin varsayımı. Arayüzden değiştirilebilir.

**40. Bu eşikte kaç kişi incelemeye gider?**

Test setinin yaklaşık %25'i; bunların %62'si gerçekten temerrüt.

## What-If, optimizasyon, açıklama

**41. What-If'te model yeniden eğitilir mi?**

Hayır. Aynı model yeni girdiyle tahmin yapar.

**42. Gelir değişince ne güncellenir?**

Kredi/gelir oranı ve taksitin gelire oranı.

**43. What-If nedensel mi?**

Hayır. Modelin o profile ne dediğini gösterir.

**44. Optimizasyon nasıl çalışır?**

500 $ adımlarla bütün tutarlar denenir; destek içinde ve eşik altındaki en büyük tutar seçilir.

**45. Risk neden bir anda sıçrıyor?**

Ağaç tabanlı model basamaklı tahmin yapar. Örnekte 15.000 $ ile 17.000 $ arasında risk %19,6'dan %36,6'ya çıkıyor çünkü kredi/gelir oranı bir sınırı geçiyor.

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

64 test: girdi, temizlik, yapay eşik uyarısı, sızıntı, monotonluk, what-if, optimizasyon, kayıt-yükleme, SHAP, Monte Carlo, rapor, performans, arayüz.

**55. Model adil mi?**

Tam olarak ölçemiyoruz. Yaş gruplarına baktık: yanlış alarm oranları yakın (%11,8-12,4), yakalama oranı 36 yaş üstünde daha düşük. Cinsiyet gibi bilgiler veride yok.

**56. Gerçek bankada kullanılabilir mi?**

Hayır. Yerel veri, doğrulama, izleme, KVKK ve düzenleyici uyum gerekir.

**57. Model zamanla bozulur mu?**

Evet, veri kayabilir. PSI ve temerrüt takibi ile izlenmeli.

**58. Yaşı kullanmak doğru mu?**

Birçok ülkede kredi kararında yaş kullanımı sınırlıdır. Çıkarınca ROC-AUC yalnızca 0,003 düşüyor; gerek görülürse kolayca kaldırılır.

**59. İlk çalışma defterinizde skor 0,949'du, neden düştü?**

Orada kredi notu modele girmişti ve eşik test verisinde seçilmişti. İkisini düzelttik. Daha düşük ama daha güvenilir bir skor.

**60. Sonuç şans eseri olabilir mi?**

Test seti dışında 5 katlı çapraz doğrulama yaptık: 0,869 ± 0,006.

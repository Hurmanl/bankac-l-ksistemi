---
title: Kredi Riski Tahminleme - Hocanın Sorabileceği Sorular ve Cevaplar
---

## Problem ve sistem

**1. Projenin amacı nedir?**

Temerrüt olasılığını tahmin etmek ve kredi koşullarını karşılaştırmak. Karar çalışanındır.

**2. Neden otomatik onay/ret yok?**

Model hata yapar, veride yapay kalıplar vardır ve kredi kararı hesap verebilir bir insan gerektirir.

**3. Karar destek sistemi ile tahmin modeli farkı nedir?**

Model yalnızca olasılık verir; sistem doğrulama, eşik, ödeme planı ve senaryo karşılaştırması ekler.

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

Onu da denedik (ROC-AUC 0,701). Daha büyük ve gerçek platform verisi ama form uzundu ve yaş yoktu. Skorlar farklı verilerde ölçüldüğü için doğrudan karşılaştırılamaz.

**10. German Credit neden değil?**

1.000 kayıt, gelir yok, eski.

**11. Eksik veriler?**

Yalnızca çalışma süresi (%2,7) ve faiz (%9,6). Faiz modele girmiyor; çalışma süresi eğitim medyanıyla dolduruluyor.

**12. Veride bir sorun buldunuz mu?**

Evet, yapay eşikler: kredi/gelir oranı %31 ve üstü olan 2.247 kiracının, geliri 48.000 $ altında olup ev tadilatı isteyen 408 kiracının tamamı temerrütte; geliri 20.000 $ altında olanların %81'i temerrütte.

**13. Yapay kayıtları neden silmediniz?**

Silmek veriyi istediğimiz gibi şekillendirmek olurdu. Etkisini ölçtük: testten çıkarılınca ROC-AUC 0,949'dan 0,912'ye, recall %78'den %62'ye iniyor. Panel bu bölgelerde uyarı veriyor.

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

**19. Kredi notunu neden modelde bıraktınız?**

Bankada başvuru anında hazır bir not bulunduğunu varsaydık. Yoksa bu bir sızıntıdır. Bu yüzden etkisini ölçtük.

**20. Kredi notu olmasa ne olurdu?**

ROC-AUC 0,949'dan 0,908'e, recall %78'den %67'ye iner. Faizi eklemek ise neredeyse hiçbir şey değiştirmiyor (0,949).

**21. Kredi/gelir oranını neden yeniden hesapladınız?**

Hazır sütun iki basamağa yuvarlanmış. Senaryolarda tutar değişince oranın tutarlı değişmesi için tutar ve gelirden hesaplıyoruz.

**22. Vade neden modelde yok?**

Veri setinde vade yok. Panelde yalnızca ödeme planında kullanılıyor; riski etkilemediği ekranda yazıyor.

**23. Ön işleme sızıntısını nasıl önlediniz?**

Medyan, ölçekleme ve one-hot aynı Pipeline içinde, yalnızca eğitim verisinde fit edildi.

## Modeller

**24. Lojistik regresyon nasıl çalışır?**

z = beta0 + toplam(beta_i x_i); P = 1/(1+e^-z). Katsayılar log-loss en aza indirilerek bulunur.

**25. Katsayı nasıl yorumlanır?**

Ölçeklenmiş sayısal özellikte 1 standart sapma artış odds'u e^beta ile çarpar; diğerleri sabitken.

**26. XGBoost nedir?**

Her ağacın önceki hataları düzelttiği gradyan artırma yöntemi.

**27. Overfitting'i nasıl kontrol ettiniz?**

Küçük öğrenme oranı (0,05), sınırlı derinlik (5), satır ve sütun örneklemesi (0,8), ayrı test seti ve çapraz doğrulama.

**28. Hiperparametreler nasıl seçildi?**

Yaygın ve ılımlı değerler kullanıldı; geniş bir arama yapılmadı. Bu geliştirilebilir.

**29. Tutar azalınca risk neden bazen artıyor?**

Model bu konuda kısıtlanmadı ve veriyi ağaçlarla böler. Tutarı %20 azaltınca test kayıtlarının yaklaşık %9'unda risk 1 puandan fazla artıyor, 6.482 kayıttan 19'unda durum değişiyor. Kontrol modelinde kısıtla önledik; bedeli skor düşüşü.

**30. Neden ana model XGBoost?**

Test ROC-AUC 0,949; Random Forest 0,933, Lojistik Regresyon 0,873. Kaçan ve yanlış alarm sayıları da en düşük.

**31. Random Forest ile farkı ne?**

Random Forest ağaçları bağımsız kurup ortalamasını alır; XGBoost art arda kurup hataları düzeltir. %33 eşiğinde Random Forest 326, XGBoost 311 temerrüt kaçırıyor.

## Metrikler ve eşik

**32. Accuracy neden yanıltıcı?**

Herkes öder diyen model %78,1 alır ama hiç temerrüt yakalamaz.

**33. Precision ve recall?**

Precision: işaretlenenlerin kaçı gerçekten temerrüt. Recall: temerrütlerin kaçı yakalandı.

**34. ROC-AUC 0,95 ne demek?**

Rastgele bir temerrütlü, rastgele bir ödeyenden yaklaşık %95 olasılıkla daha yüksek skor alır. Yapay gruplar çıkınca %91.

**35. PR-AUC neden?**

Dengesiz sınıfta pozitif sınıfa odaklanır; taban çizgisi temerrüt oranıdır.

**36. Brier skoru?**

Olasılık ile gerçekleşen (0/1) arasındaki ortalama kare fark; düşük iyidir.

**37. Kalibrasyon nedir?**

Tahmin edilen olasılığın gözlenen sıklığa uyması. XGBoost eğrisi köşegene yakın; ayrıca düzeltme yapmadık.

**38. %33 eşiği nereden geliyor?**

Kaçanı 3, yanlış alarmı 1 puan saydık ve toplam cezanın en düşük olduğu eşiği aradık.

**39. 3:1 gerçek mi?**

Hayır, ekibin varsayımı. 1:1 ile %50, 4:1 ile %22 çıkıyor.

**40. Bu eşikte kaç kişi incelemeye gider?**

Test setinin %19'u; bunların %91'i gerçekten temerrüt.

## What-If, optimizasyon, açıklama

**41. What-If'te model yeniden eğitilir mi?**

Hayır. Aynı model yeni girdiyle tahmin yapar.

**42. Tutar değişince ne güncellenir?**

Kredi/gelir oranı, PD, taksit, toplam geri ödeme ve toplam faiz.

**43. What-If nedensel mi?**

Hayır. Modelin o profile ne dediğini gösterir.

**44. En yüksek uygun tutarı nasıl buldunuz?**

500-35.000 $ arasını 100 $ adımla denedik; eşiğin altında kalan en büyük tutarı aldık. Bu rapor analizidir, panelde ayrı bir düğmesi yok.

**45. Ayşe'nin riski neden %97?**

Kiracı ve kredi/gelir oranı %31,25. Veride %31 ve üstü kiracıların tamamı temerrütte; model bunu öğrenmiş. 12.000 $ isterse %7,4'e iniyor.

**46. Eşiği kullanıcı değiştirebilir mi?**

Hayır. %33 serviste sabit; istekle gönderilirse servis reddediyor.

**47. SHAP nedir?**

Oyun teorisindeki Shapley değerine dayanan katkı dağıtımı; toplamları tahmini verir.

**48. SHAP değeri yüzde puan mı?**

Hayır, log-odds.

**49. Taksit nasıl hesaplanıyor?**

Anüite: Tutar × r / (1 − (1+r)^−n), r = yıllık faiz / 12. 15.000 $, %36, 24 ay: 885,71 $. Vergi, sigorta ve masraf dahil değil.

## Monte Carlo, teknik, etik

**50. Beklenen zarar?**

EL = PD x LGD x EAD.

**51. Bağımlılık modellendi mi?**

Evet, tek faktörlü Gauss kopulası; rho varsayımdır, kalibre edilmedi.

**52. %99 yüzdeliği ne demek?**

Simülasyonların %99'unda zarar bu değerin altındadır.

**53. Neden FastAPI ve tek sayfa HTML?**

Model Python'da olduğu için servis de Python; panel hafif, kurulumu kolay ve internet gerektirmiyor.

**54. Testler neleri kapsıyor?**

84 test: defter sonucunun üretilmesi, servis-model uyumu, sabit eşik, hatalı girdiler, taksit, faiz ve vadenin PD'yi değiştirmemesi, uyarılar ve ayrıntılı ekranlar.

**55. Model adil mi?**

Tam olarak ölçemiyoruz. Yaş gruplarında yanlış alarm %1,9-2,4 ve yakalama %76-80; farklar küçük. Cinsiyet gibi bilgiler veride yok.

**56. Gerçek bankada kullanılabilir mi?**

Hayır. Yerel veri, doğrulama, izleme, KVKK ve düzenleyici uyum gerekir.

**57. Model zamanla bozulur mu?**

Evet, veri kayabilir. PSI ve temerrüt takibi ile izlenmeli.

**58. Yaşı kullanmak doğru mu?**

Birçok ülkede kredi kararında yaş kullanımı sınırlıdır. Çıkarınca ROC-AUC yalnızca 0,002 düşüyor; gerek görülürse kolayca kaldırılır.

**59. Eşiği test verisinde seçmek doğru mu?**

İdeal değil, ayrı doğrulama seti daha doğru olurdu. Kontrol ettik: yalnız eğitim verisiyle %28 çıkıyor ve test cezası 1.051; %33'ünki 1.038.

**60. Sonuç şans eseri olabilir mi?**

Eğitim verisinde 5 katlı çapraz doğrulama yaptık: 0,944 ± 0,002.
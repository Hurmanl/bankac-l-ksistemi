---
title: Kredi Riski Tahminleme - Dört Kişilik Konuşma Metni
---

## Slayt 1:  (1. kişi)

Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden, nedenini açıklayan ve alternatif koşulları araştıran bir karar destek sistemi geliştirdik.

## Slayt 2:  (1. kişi)

Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve eşiği aşmadan ne kadar verilebilir. Sistem onay ya da ret vermez.

## Slayt 3:  (1. kişi)

Sistemde üç aktör var. Çalışan bilgileri girer, sistem doğrular ve kredi/gelir oranını hesaplar, model olasılığı tahmin eder. Alternatif koşullarda aynı model yeni girdilerle çalışır. Karar yine çalışanındır.

## Slayt 4:  (1. kişi)

Kaggle'daki Credit Risk Dataset'i kullandık. 32 bin 581 kayıttan tekrarları ve hatalı yaş, çalışma süresi gibi değerleri sildik, 32 bin 409 kayıt kaldı. Yaklaşık yüzde 22'si temerrüt. Veride vade ve tarih yok.

## Slayt 5:  (1. kişi)

Üç veri setini karşılaştırdık. Bu veri setini seçtik, çünkü başvuruda kolay sorulan alanlar içeriyor ve tutar ile gelir senaryolarına uygun. LendingClub'ı da denedik. Seçtiğimiz verinin zayıf yanını da bulduk; birazdan göstereceğiz.

## Slayt 6:  (1. kişi)

Model yalnızca başvuru anında bilinen bilgileri görmeli. Faiz ve kredi notu, kredi verenin risk değerlendirmesinden sonra oluşur. Bunları ekleseydik skor 0,94 görünecekti ama sahte olacaktı.

## Slayt 7:  (1. kişi)

Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil.

## Slayt 8:  (1. kişi)

Veriyi incelerken yapay eşikler bulduk. Kredi/gelir oranı yüzde 31 ve üstü olan kiracıların tamamı temerrütte. Gerçek hayatta böyle keskin bir sınır beklemeyiz. Bu kayıtları gizlemedik; etkisini ölçtük ve uygulamada uyarı koyduk.

## Slayt 9:  (2. kişi)

Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Gerçek bir test başvurusunda adımları ekranda görüyorsunuz. Pozitif katsayı riski artırır.

## Slayt 10:  (2. kişi)

XGBoost art arda ağaçlar kurar ve doğrusal olmayan ilişkileri öğrenir. Ekonomik mantık için monotonluk kısıtı koyduk: tutar artarken risk düşemez, gelir artarken yükselemez. Bunun bedeli 0,03 ROC-AUC; tutarlı senaryolar için kabul ettik.

## Slayt 11:  (2. kişi)

Test setinde XGBoost 0,869, lojistik regresyon 0,800 ROC-AUC verdi. Ama dürüst olalım: yapay grupları çıkarınca skor 0,766'ya iniyor. Yüzde 25 eşiğinde temerrütlerin yüzde 69'unu yakalıyoruz.

## Slayt 12:  (2. kişi)

Kalibrasyon eğrisinde noktalar köşegene yakın. Yüzde 25 ile 50 arasında model riski biraz yüksek tahmin ediyor. Eşik ve beklenen zarar hesaplarımız bu olasılıklara dayanıyor.

## Slayt 13:  (2. kişi)

Riskli müşteriyi kaçırmanın maliyetini yanlış alarmın üç katı varsaydık. Formül yüzde 25 veriyor. Bu eşiği test verisine bakarak seçmedik. Maliyet oranı bir varsayımdır ve arayüzden değiştirilebilir.

## Slayt 14:  (3. kişi)

SHAP her değişkenin tahmini ne yönde ittiğini gösterir. Değerler log-odds cinsindendir; 'bu değişken riski şu kadar puan artırdı' diye okumuyoruz.

## Slayt 15:  (3. kişi)

What-If ekranında tutarı ve geliri değiştiriyoruz; kredi/gelir oranı yeniden hesaplanıyor. Bu başvuruda tutar yüzde 20 azalınca risk yaklaşık yarıya iniyor. Risk basamaklı değiştiği için gelirde yüzde 10 artış neredeyse hiç etki etmiyor, yüzde 20 artış ise sınırı aştırıyor.

## Slayt 16:  (3. kişi)

Algoritma bütün tutarları tek tek dener. Bu örnekte 17 bin dolar istenmiş; yüzde 25 eşiğine uyan en yüksek tutar 15 bin dolar. Daha temkinli bir politikada 11 bin dolara iniyor. Taksit ayrıca hesaplanıyor.

## Slayt 17:  (3. kişi)

Risk haritasında iki değişkeni birlikte görüyoruz. Renk risk sınıfını, mavi çizgi inceleme eşiğini gösteriyor. Verinin desteklemediği bölgeler boş bırakılıyor.

## Slayt 18:  (3. kişi)

Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı ciddi biçimde büyütüyor. LGD ve korelasyon varsayımdır.

## Slayt 19:  (4. kişi)

Uygulamada başvuru formu solda, sonuç sağda. Üstte ödememe ihtimali, puan, taksit ve önerilen tutar; altında nedenler var. Şimdi canlı demoya geçebiliriz.

## Slayt 20:  (4. kişi)

Kod modülerdir. 64 otomatik test geçti. Testlerden biri açıklama hesabındaki bir hatayı yakaladı ve düzelttik.

## Slayt 21:  (4. kişi)

Güçlü yanımız sızıntıyı ve yapay eşikleri ölçüp açıkça göstermemiz. Zayıf yanımız verinin kaynağının belgelenmemiş olması, vade ve tarih bulunmaması.

## Slayt 22:  (4. kişi)

Sonuç olarak model karar vermiyor, karar vereni bilgilendiriyor. Gelecekte yerel veri, model izleme ve adalet analizi planlıyoruz.

## Slayt 23:  (Herkes)

Dinlediğiniz için teşekkür ederiz. Sorularınızı alabiliriz.

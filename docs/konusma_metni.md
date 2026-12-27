---
title: Kredi Riski Tahminleme - Dört Kişilik Konuşma Metni
---

## Slayt 1:  (1. kişi)

Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden, nedenini açıklayan ve alternatif koşulları araştıran bir karar destek sistemi geliştirdik.

## Slayt 2:  (1. kişi)

Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve eşiği aşmadan ne kadar verilebilir. Sistem onay ya da ret vermez.

## Slayt 3:  (1. kişi)

Sistemde üç aktör var. Çalışan bilgileri girer, sistem doğrular ve bağlı değişkenleri hesaplar, model olasılığı tahmin eder. Alternatif koşullarda aynı model yeni girdilerle çalışır. Karar yine çalışanındır.

## Slayt 4:  (1. kişi)

LendingClub'ın 396 bin kayıtlık alt kümesini kullandık. Kredilerin yaklaşık yüzde 19,6'sı temerrüde düşmüş. Veri ABD'de onaylanmış kredileri temsil ettiği için Türkiye'ye doğrudan genelleyemeyiz.

## Slayt 5:  (1. kişi)

Üç veri setini karşılaştırdık. Credit Risk Dataset'te belirli oranın üstündeki bütün kiracılar temerrüde düşmüş; bu yapay bir kural. German Credit küçük ve gelir bilgisi yok. Bu yüzden LendingClub'ı seçtik.

## Slayt 6:  (1. kişi)

Model yalnızca başvuru anında bilinen bilgileri görmeli. Faiz ve risk notu platformun kararından sonra oluşur. Adres sütununda bazı posta kodlarının yüzde 100 temerrüt gösterdiğini bulduk ve çıkardık.

## Slayt 7:  (1. kişi)

Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil.

## Slayt 8:  (1. kişi)

60 aylık kredilerde temerrüt belirgin biçimde yüksek. Bunu 'uzun vade riske neden olur' diye yorumlamıyoruz; uzun vadeyi seçenler farklı bir grup olabilir.

## Slayt 9:  (2. kişi)

Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Gerçek bir test başvurusunda adımları ekranda görüyorsunuz. Pozitif katsayı riski artırır.

## Slayt 10:  (2. kişi)

XGBoost art arda ağaçlar kurar ve doğrusal olmayan ilişkileri öğrenir. Ekonomik mantık için monotonluk kısıtı koyduk: tutar artarken model riski düşüremez.

## Slayt 11:  (2. kişi)

Test setinde XGBoost 0,701, lojistik regresyon 0,685 ROC-AUC verdi. Fark küçük ve ayırma gücü orta düzeyde. Eşik yüzde 16,67 iken temerrütlerin çoğunu yakalıyoruz ama yanlış alarm sayısı da yüksek.

## Slayt 12:  (2. kişi)

Kalibrasyon eğrisinde noktalar köşegene yakın. Yani model yüzde 20 dediği grupta gerçekten yaklaşık yüzde 20 temerrüt görülüyor. Eşik ve beklenen zarar hesaplarımız buna dayanıyor.

## Slayt 13:  (2. kişi)

Riskli müşteriyi kaçırmanın maliyetini yanlış alarmın beş katı varsaydık. Formül yüzde 16,67 veriyor; veride en düşük maliyet de yüzde 16 civarında. Bu maliyet oranı bir varsayımdır ve arayüzden değiştirilebilir.

## Slayt 14:  (3. kişi)

SHAP her değişkenin tahmini ne yönde ittiğini gösterir. Değerler log-odds cinsindendir; 'bu değişken riski şu kadar puan artırdı' diye okumuyoruz.

## Slayt 15:  (3. kişi)

What-If ekranında tutar, vade ve geliri değiştiriyoruz. Gelir değişince borç/gelir oranı da güncelleniyor. Gelir artışı yalnızca varsayımsal bir senaryodur.

## Slayt 16:  (3. kişi)

Algoritma bütün tutar ve vade kombinasyonlarını dener. Bu örnekte eşik yüzde 16,67 iken çok küçük bir tutar, yüzde 30 iken daha yüksek bir tutar çıkıyor. Yani politika tercihi sonucu büyük ölçüde belirliyor.

## Slayt 17:  (3. kişi)

Risk haritasında iki değişkeni birlikte görüyoruz. Renk risk sınıfını, mavi çizgi inceleme eşiğini gösteriyor. Verinin desteklemediği bölgeler boş bırakılıyor.

## Slayt 18:  (3. kişi)

Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı ciddi biçimde büyütüyor. LGD ve korelasyon varsayımdır.

## Slayt 19:  (4. kişi)

Uygulamada risk göstergesi, puan, faktörler ve eşik karşılaştırması tek ekranda. Şimdi canlı demoya geçebiliriz.

## Slayt 20:  (4. kişi)

Kod modülerdir. 53 otomatik test geçti. Testlerden biri açıklama hesabındaki bir hatayı yakaladı ve düzelttik.

## Slayt 21:  (4. kişi)

Güçlü yanımız sızıntı kontrolü ve tutarlılık. Zayıf yanımız orta düzey ayırma gücü, reddedilen başvuruların veride olmaması ve adalet denetimi yapamamamız.

## Slayt 22:  (4. kişi)

Sonuç olarak model karar vermiyor, karar vereni bilgilendiriyor. Gelecekte yerel veri, model izleme ve adalet analizi planlıyoruz.

## Slayt 23:  (Herkes)

Dinlediğiniz için teşekkür ederiz. Sorularınızı alabiliriz.

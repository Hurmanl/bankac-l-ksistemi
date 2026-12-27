---
title: Kredi Riski Tahminleme - Dört Kişilik Konuşma Metni
---

## Slayt 1:  (1. kişi)

Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden ve alternatif kredi koşullarını karşılaştıran bir karar destek sistemi geliştirdik.

## Slayt 2:  (1. kişi)

Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve ne kadar verilebilir. Sistem onay ya da ret vermez.

## Slayt 3:  (1. kişi)

Üç aktör var. Çalışan bilgileri girer, sistem doğrular ve kredi/gelir oranını hesaplar, model olasılığı tahmin eder. Yüzde 33 eşiğine göre RİSKLİ ya da UYGUN yazar. Karar çalışanındır.

## Slayt 4:  (1. kişi)

Kaggle'daki Credit Risk Dataset'i kullandık. Tekrarları ve hatalı yaş, çalışma süresi gibi kayıtları sildik, 32 bin 409 kayıt kaldı. Yaklaşık yüzde 22'si temerrüt. Veride vade ve tarih yok.

## Slayt 5:  (1. kişi)

Üç veri setini karşılaştırdık. Bu veri setini seçtik, çünkü başvuruda kolay sorulan alanlar içeriyor ve tutar senaryolarına uygun. Zayıf yanını da bulduk; birazdan göstereceğiz.

## Slayt 6:  (1. kişi)

Faizi çıkardık, çünkü risk değerlendirmesinden sonra belirleniyor. Kredi notunu bıraktık; bankada başvuru anında hazır olduğunu varsaydık. Bu varsayım önemli olduğu için etkisini ölçtük: notsuz ROC-AUC 0,949'dan 0,908'e iniyor.

## Slayt 7:  (1. kişi)

Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil.

## Slayt 8:  (1. kişi)

Veride yapay eşikler bulduk. Kredi/gelir oranı yüzde 31 ve üstü olan kiracıların tamamı temerrütte. Gerçek hayatta böyle keskin bir sınır beklemeyiz. Gizlemedik: etkisini ölçtük ve panele uyarı koyduk.

## Slayt 9:  (2. kişi)

Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Açıklaması kolaydır ama doğrusal olduğu için keskin sınırları öğrenemez.

## Slayt 10:  (2. kişi)

XGBoost art arda ağaçlar kurar, her ağaç öncekilerin hatasını düzeltir. Çapraz doğrulama sonucu 0,944; yani başarı tek bir bölünmeye bağlı değil.

## Slayt 11:  (2. kişi)

ROC-AUC lojistik regresyonda 0,873, Random Forest'ta 0,933, XGBoost'ta 0,949. Yüzde 33 eşiğinde bin 418 temerrüdün bin 107'sini yakalıyor, 311'ini kaçırıyoruz. 105 sağlam müşteriye yanlış alarm veriyoruz.

## Slayt 12:  (2. kişi)

Kalibrasyon eğrisinde noktalar köşegene yakın. Yani model yüzde 70 dediği grupta gerçekten o civarda temerrüt görülüyor.

## Slayt 13:  (2. kişi)

Riskli müşteriyi kaçırmayı yanlış alarmdan üç kat maliyetli saydık ve eşiği yüzde 33 bulduk. Eşiği test verisinde taradık; bu bir sınırlılık. Yalnız eğitim verisiyle kontrol edince yüzde 28 çıktı, ceza farkı yüzde 1 civarında.

## Slayt 14:  (3. kişi)

Tahmini en çok kredi notu ve kredi/gelir oranı etkiliyor. Değerler log-odds cinsindendir; yüzde puan diye okumuyoruz.

## Slayt 15:  (3. kişi)

Ayşe örneğinde en büyük neden, istenen tutarın gelire oranı. Hem kiracı hem yüzde 31'in üstünde olduğu için verideki yapay kurala denk geliyor. Panel bunu uyarı olarak gösteriyor.

## Slayt 16:  (3. kişi)

Tutarı yüzde 20 azaltınca Ayşe'nin riski yüzde 97'den yüzde 7'ye iniyor. İpotekli ve notu D olan başvuruda yüzde 36'dan yüzde 27'ye iniyor, yani eşiğin altına. Faiz ve vade yalnızca taksiti değiştiriyor.

## Slayt 17:  (3. kişi)

Bütün tutarları tek tek deneyip eşiğin altında kalan en yüksek tutarı aradık. İki örnekte de sınır 14 bin 500 dolar civarında.

## Slayt 18:  (3. kişi)

Haritada tutar ve geliri birlikte görüyoruz. Koyu çizgi yüzde 33 eşiği. Solda sınırın düz olması yapay kuraldan geliyor.

## Slayt 19:  (3. kişi)

Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı büyütüyor. LGD ve korelasyon varsayımdır.

## Slayt 20:  (4. kişi)

Panel tek sayfa. Solda başvuru ve kredi koşulları, sağda risk ve ödeme özeti, altta senaryo karşılaştırması. Şimdi canlı gösterelim.

## Slayt 21:  (4. kişi)

Ekran, FastAPI servisine istek atıyor; servis kayıtlı modeli çalıştırıyor. Ekranda sabit yazılmış sonuç yok. 84 otomatik test geçti.

## Slayt 22:  (4. kişi)

Güçlü yanımız, verinin sorunlarını ölçüp açıkça göstermemiz. Zayıf yanımız kredi notuna bağımlılık, eşiğin test verisinde seçilmesi ve bazen tutar azalınca riskin artması.

## Slayt 23:  (4. kişi)

Sonuç olarak model karar vermiyor, karar vereni bilgilendiriyor. Gelecekte yerel veri, ayrı doğrulama seti ve tutarlılık kısıtı planlıyoruz.

## Slayt 24:  (Herkes)

Dinlediğiniz için teşekkür ederiz. Sorularınızı alabiliriz.

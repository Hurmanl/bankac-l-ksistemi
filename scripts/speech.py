"""Slayt bazında konuşma metni: hem sunum notlarına hem ayrı belgeye yazılır. Sunum üretildikten sonra çalıştırın."""
from pptx import Presentation
from kredi_risk import config as C

S = [
 (1, "Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden, nedenini açıklayan ve alternatif koşulları araştıran bir karar destek sistemi geliştirdik."),
 (1, "Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve eşiği aşmadan ne kadar verilebilir. Sistem onay ya da ret vermez."),
 (1, "Sistemde üç aktör var. Çalışan bilgileri girer, sistem doğrular ve kredi/gelir oranını hesaplar, model olasılığı tahmin eder. Alternatif koşullarda aynı model yeni girdilerle çalışır. Karar yine çalışanındır."),
 (1, "Kaggle'daki Credit Risk Dataset'i kullandık. 32 bin 581 kayıttan tekrarları ve hatalı yaş, çalışma süresi gibi değerleri sildik, 32 bin 409 kayıt kaldı. Yaklaşık yüzde 22'si temerrüt. Veride vade ve tarih yok."),
 (1, "Üç veri setini karşılaştırdık. Bu veri setini seçtik, çünkü başvuruda kolay sorulan alanlar içeriyor ve tutar ile gelir senaryolarına uygun. LendingClub'ı da denedik. Seçtiğimiz verinin zayıf yanını da bulduk; birazdan göstereceğiz."),
 (1, "Model yalnızca başvuru anında bilinen bilgileri görmeli. Faiz ve kredi notu, kredi verenin risk değerlendirmesinden sonra oluşur. Bunları ekleseydik skor 0,94 görünecekti ama sahte olacaktı."),
 (1, "Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil."),
 (1, "Veriyi incelerken yapay eşikler bulduk. Kredi/gelir oranı yüzde 31 ve üstü olan kiracıların tamamı temerrütte. Gerçek hayatta böyle keskin bir sınır beklemeyiz. Bu kayıtları gizlemedik; etkisini ölçtük ve uygulamada uyarı koyduk."),
 (2, "Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Gerçek bir test başvurusunda adımları ekranda görüyorsunuz. Pozitif katsayı riski artırır."),
 (2, "XGBoost art arda ağaçlar kurar ve doğrusal olmayan ilişkileri öğrenir. Ekonomik mantık için monotonluk kısıtı koyduk: tutar artarken risk düşemez, gelir artarken yükselemez. Bunun bedeli 0,03 ROC-AUC; tutarlı senaryolar için kabul ettik."),
 (2, "Test setinde XGBoost 0,869, lojistik regresyon 0,800 ROC-AUC verdi. Ama dürüst olalım: yapay grupları çıkarınca skor 0,766'ya iniyor. Yüzde 25 eşiğinde temerrütlerin yüzde 69'unu yakalıyoruz."),
 (2, "Kalibrasyon eğrisinde noktalar köşegene yakın. Yüzde 25 ile 50 arasında model riski biraz yüksek tahmin ediyor. Eşik ve beklenen zarar hesaplarımız bu olasılıklara dayanıyor."),
 (2, "Riskli müşteriyi kaçırmanın maliyetini yanlış alarmın üç katı varsaydık. Formül yüzde 25 veriyor. Bu eşiği test verisine bakarak seçmedik. Maliyet oranı bir varsayımdır ve arayüzden değiştirilebilir."),
 (3, "SHAP her değişkenin tahmini ne yönde ittiğini gösterir. Değerler log-odds cinsindendir; 'bu değişken riski şu kadar puan artırdı' diye okumuyoruz."),
 (3, "What-If ekranında tutarı ve geliri değiştiriyoruz; kredi/gelir oranı yeniden hesaplanıyor. Bu başvuruda tutar yüzde 20 azalınca risk yaklaşık yarıya iniyor. Risk basamaklı değiştiği için gelirde yüzde 10 artış neredeyse hiç etki etmiyor, yüzde 20 artış ise sınırı aştırıyor."),
 (3, "Algoritma bütün tutarları tek tek dener. Bu örnekte 17 bin dolar istenmiş; yüzde 25 eşiğine uyan en yüksek tutar 15 bin dolar. Daha temkinli bir politikada 11 bin dolara iniyor. Taksit ayrıca hesaplanıyor."),
 (3, "Risk haritasında iki değişkeni birlikte görüyoruz. Renk risk sınıfını, mavi çizgi inceleme eşiğini gösteriyor. Verinin desteklemediği bölgeler boş bırakılıyor."),
 (3, "Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı ciddi biçimde büyütüyor. LGD ve korelasyon varsayımdır."),
 (4, "Uygulamada başvuru formu solda, sonuç sağda. Üstte ödememe ihtimali, puan, taksit ve önerilen tutar; altında nedenler var. Şimdi canlı demoya geçebiliriz."),
 (4, "Kod modülerdir. 64 otomatik test geçti. Testlerden biri açıklama hesabındaki bir hatayı yakaladı ve düzelttik."),
 (4, "Güçlü yanımız sızıntıyı ve yapay eşikleri ölçüp açıkça göstermemiz. Zayıf yanımız verinin kaynağının belgelenmemiş olması, vade ve tarih bulunmaması."),
 (4, "Sonuç olarak model karar vermiyor, karar vereni bilgilendiriyor. Gelecekte yerel veri, model izleme ve adalet analizi planlıyoruz."),
 (0, "Dinlediğiniz için teşekkür ederiz. Sorularınızı alabiliriz."),
]

p = C.ROOT / "docs" / "Kredi_Riski_Tahminleme_Sunum.pptx"
prs = Presentation(p)
assert len(prs.slides) == len(S), (len(prs.slides), len(S))
md = ["---", "title: Kredi Riski Tahminleme - Dört Kişilik Konuşma Metni", "---", ""]
for i, (slide, (who, text)) in enumerate(zip(prs.slides, S), 1):
    name = f"{who}. kişi" if who else "Herkes"
    slide.notes_slide.notes_text_frame.text = f"{name}: {text}"
    md += [f"## Slayt {i}: {slide.shapes.title.text if slide.shapes.title else ''} ({name})", "", text, ""]
prs.save(p)
(C.ROOT / "docs" / "konusma_metni.md").write_text("\n".join(md), encoding="utf-8")

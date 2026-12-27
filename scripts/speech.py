"""Slayt bazında konuşma metni: hem sunum notlarına hem ayrı belgeye yazılır. Sunum üretildikten sonra çalıştırın."""
from pptx import Presentation
from kredi_risk import config as C

S = [
 (1, "Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden, nedenini açıklayan ve alternatif koşulları araştıran bir karar destek sistemi geliştirdik."),
 (1, "Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve eşiği aşmadan ne kadar verilebilir. Sistem onay ya da ret vermez."),
 (1, "Sistemde üç aktör var. Çalışan bilgileri girer, sistem doğrular ve bağlı değişkenleri hesaplar, model olasılığı tahmin eder. Alternatif koşullarda aynı model yeni girdilerle çalışır. Karar yine çalışanındır."),
 (1, "LendingClub'ın 396 bin kayıtlık alt kümesini kullandık. Kredilerin yaklaşık yüzde 19,6'sı temerrüde düşmüş. Veri ABD'de onaylanmış kredileri temsil ettiği için Türkiye'ye doğrudan genelleyemeyiz."),
 (1, "Üç veri setini karşılaştırdık. Credit Risk Dataset'te belirli oranın üstündeki bütün kiracılar temerrüde düşmüş; bu yapay bir kural. German Credit küçük ve gelir bilgisi yok. Bu yüzden LendingClub'ı seçtik."),
 (1, "Model yalnızca başvuru anında bilinen bilgileri görmeli. Faiz ve risk notu platformun kararından sonra oluşur. Adres sütununda bazı posta kodlarının yüzde 100 temerrüt gösterdiğini bulduk ve çıkardık."),
 (1, "Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil."),
 (1, "60 aylık kredilerde temerrüt belirgin biçimde yüksek. Bunu 'uzun vade riske neden olur' diye yorumlamıyoruz; uzun vadeyi seçenler farklı bir grup olabilir."),
 (2, "Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Gerçek bir test başvurusunda adımları ekranda görüyorsunuz. Pozitif katsayı riski artırır."),
 (2, "XGBoost art arda ağaçlar kurar ve doğrusal olmayan ilişkileri öğrenir. Ekonomik mantık için monotonluk kısıtı koyduk: tutar artarken model riski düşüremez."),
 (2, "Test setinde XGBoost 0,701, lojistik regresyon 0,685 ROC-AUC verdi. Fark küçük ve ayırma gücü orta düzeyde. Eşik yüzde 16,67 iken temerrütlerin çoğunu yakalıyoruz ama yanlış alarm sayısı da yüksek."),
 (2, "Kalibrasyon eğrisinde noktalar köşegene yakın. Yani model yüzde 20 dediği grupta gerçekten yaklaşık yüzde 20 temerrüt görülüyor. Eşik ve beklenen zarar hesaplarımız buna dayanıyor."),
 (2, "Riskli müşteriyi kaçırmanın maliyetini yanlış alarmın beş katı varsaydık. Formül yüzde 16,67 veriyor; veride en düşük maliyet de yüzde 16 civarında. Bu maliyet oranı bir varsayımdır ve arayüzden değiştirilebilir."),
 (3, "SHAP her değişkenin tahmini ne yönde ittiğini gösterir. Değerler log-odds cinsindendir; 'bu değişken riski şu kadar puan artırdı' diye okumuyoruz."),
 (3, "What-If ekranında tutar, vade ve geliri değiştiriyoruz. Gelir değişince borç/gelir oranı da güncelleniyor. Gelir artışı yalnızca varsayımsal bir senaryodur."),
 (3, "Algoritma bütün tutar ve vade kombinasyonlarını dener. Bu örnekte eşik yüzde 16,67 iken çok küçük bir tutar, yüzde 30 iken daha yüksek bir tutar çıkıyor. Yani politika tercihi sonucu büyük ölçüde belirliyor."),
 (3, "Risk haritasında iki değişkeni birlikte görüyoruz. Renk risk sınıfını, mavi çizgi inceleme eşiğini gösteriyor. Verinin desteklemediği bölgeler boş bırakılıyor."),
 (3, "Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı ciddi biçimde büyütüyor. LGD ve korelasyon varsayımdır."),
 (4, "Uygulamada risk göstergesi, puan, faktörler ve eşik karşılaştırması tek ekranda. Şimdi canlı demoya geçebiliriz."),
 (4, "Kod modülerdir. 51 otomatik test geçti. Testlerden biri açıklama hesabındaki bir hatayı yakaladı ve düzelttik."),
 (4, "Güçlü yanımız sızıntı kontrolü ve tutarlılık. Zayıf yanımız orta düzey ayırma gücü, reddedilen başvuruların veride olmaması ve adalet denetimi yapamamamız."),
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

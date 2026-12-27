"""Slayt bazında konuşma metni: hem sunum notlarına hem ayrı belgeye yazılır. Sunum üretildikten sonra çalıştırın."""
from pptx import Presentation
from kredi_risk import config as C

S = [
 (1, "Merhaba. Projemiz Kredi Riski Tahminleme. Kredi başvurusunun riskini tahmin eden ve alternatif kredi koşullarını karşılaştıran bir karar destek sistemi geliştirdik."),
 (1, "Banka çalışanına yalnızca 'riskli' demek yetmez. Dört soruya cevap veriyoruz: ne kadar riskli, neden, ne değişirse ne olur ve ne kadar verilebilir. Sistem onay ya da ret vermez."),
 (1, "Üç aktör var. Çalışan bilgileri girer, sistem doğrular ve kredi/gelir oranını hesaplar, model olasılığı tahmin eder. Yüzde 33 eşiğine göre RİSKLİ ya da UYGUN yazar. Karar çalışanındır."),
 (1, "Kaggle'daki Credit Risk Dataset'i kullandık. Tekrarları ve hatalı yaş, çalışma süresi gibi kayıtları sildik, 32 bin 409 kayıt kaldı. Yaklaşık yüzde 22'si temerrüt. Veride vade ve tarih yok."),
 (1, "Üç veri setini karşılaştırdık. Bu veri setini seçtik, çünkü başvuruda kolay sorulan alanlar içeriyor ve tutar senaryolarına uygun. Zayıf yanını da bulduk; birazdan göstereceğiz."),
 (1, "Faizi çıkardık, çünkü risk değerlendirmesinden sonra belirleniyor. Kredi notunu bıraktık; bankada başvuru anında hazır olduğunu varsaydık. Bu varsayım önemli olduğu için etkisini ölçtük: notsuz ROC-AUC 0,949'dan 0,908'e iniyor."),
 (1, "Kredi/gelir oranı yükseldikçe temerrüt artıyor. Simülasyonumuzun temel mantığı bu. Ancak bu bir ilişki; tek başına nedensellik kanıtı değil."),
 (1, "Veride yapay eşikler bulduk. Kredi/gelir oranı yüzde 31 ve üstü olan kiracıların tamamı temerrütte. Gerçek hayatta böyle keskin bir sınır beklemeyiz. Gizlemedik: etkisini ölçtük ve panele uyarı koyduk."),
 (2, "Lojistik regresyon özelliklerin ağırlıklı toplamını alır ve sigmoid ile olasılığa çevirir. Açıklaması kolaydır ama doğrusal olduğu için keskin sınırları öğrenemez."),
 (2, "XGBoost art arda ağaçlar kurar, her ağaç öncekilerin hatasını düzeltir. Çapraz doğrulama sonucu 0,944; yani başarı tek bir bölünmeye bağlı değil."),
 (2, "ROC-AUC lojistik regresyonda 0,873, Random Forest'ta 0,933, XGBoost'ta 0,949. Yüzde 33 eşiğinde bin 418 temerrüdün bin 107'sini yakalıyor, 311'ini kaçırıyoruz. 105 sağlam müşteriye yanlış alarm veriyoruz."),
 (2, "Kalibrasyon eğrisinde noktalar köşegene yakın. Yani model yüzde 70 dediği grupta gerçekten o civarda temerrüt görülüyor."),
 (2, "Riskli müşteriyi kaçırmayı yanlış alarmdan üç kat maliyetli saydık ve eşiği yüzde 33 bulduk. Eşiği test verisinde taradık; bu bir sınırlılık. Yalnız eğitim verisiyle kontrol edince yüzde 28 çıktı, ceza farkı yüzde 1 civarında."),
 (3, "Tahmini en çok kredi notu ve kredi/gelir oranı etkiliyor. Değerler log-odds cinsindendir; yüzde puan diye okumuyoruz."),
 (3, "Ayşe örneğinde en büyük neden, istenen tutarın gelire oranı. Hem kiracı hem yüzde 31'in üstünde olduğu için verideki yapay kurala denk geliyor. Panel bunu uyarı olarak gösteriyor."),
 (3, "Tutarı yüzde 20 azaltınca Ayşe'nin riski yüzde 97'den yüzde 7'ye iniyor. İpotekli ve notu D olan başvuruda yüzde 36'dan yüzde 27'ye iniyor, yani eşiğin altına. Faiz ve vade yalnızca taksiti değiştiriyor."),
 (3, "Bütün tutarları tek tek deneyip eşiğin altında kalan en yüksek tutarı aradık. İki örnekte de sınır 14 bin 500 dolar civarında."),
 (3, "Haritada tutar ve geliri birlikte görüyoruz. Koyu çizgi yüzde 33 eşiği. Solda sınırın düz olması yapay kuraldan geliyor."),
 (3, "Portföy düzeyinde Monte Carlo yaptık. Korelasyon beklenen zararı değiştirmiyor ama kötü senaryodaki kaybı büyütüyor. LGD ve korelasyon varsayımdır."),
 (4, "Panel tek sayfa. Solda başvuru ve kredi koşulları, sağda risk ve ödeme özeti, altta senaryo karşılaştırması. Şimdi canlı gösterelim."),
 (4, "Ekran, FastAPI servisine istek atıyor; servis kayıtlı modeli çalıştırıyor. Ekranda sabit yazılmış sonuç yok. 84 otomatik test geçti."),
 (4, "Güçlü yanımız, verinin sorunlarını ölçüp açıkça göstermemiz. Zayıf yanımız kredi notuna bağımlılık, eşiğin test verisinde seçilmesi ve bazen tutar azalınca riskin artması."),
 (4, "Sonuç olarak model karar vermiyor, karar vereni bilgilendiriyor. Gelecekte yerel veri, ayrı doğrulama seti ve tutarlılık kısıtı planlıyoruz."),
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

// Akademik rapor (Word). Çalıştırma: node scripts/report.js
const fs = require('fs'), path = require('path');
const d = require('docx');
const R = path.join(__dirname, '..', 'reports');
const F = JSON.parse(fs.readFileSync(path.join(R, 'facts.json')));
const notes = JSON.parse(fs.readFileSync(path.join(R, 'grafik_yorumlari.json')));
const csv = f => fs.readFileSync(path.join(R, f), 'utf8').trim().split('\n').map(l => {
  const out = []; let c = '', q = false;
  for (const ch of l.replace(/\r$/, '')) { if (ch === '"') q = !q; else if (ch === ',' && !q) { out.push(c); c = ''; } else c += ch; }
  out.push(c); return out; });
const pct = (x, n = 1) => '%' + (x * 100).toFixed(n).replace('.', ',');
const num = x => Math.round(x).toLocaleString('tr-TR');
const dec = (x, n = 3) => x.toFixed(n).replace('.', ',');
const W = 9026;
const P = (t, o = {}) => new d.Paragraph({ children: [new d.TextRun({ text: t, italics: o.i, bold: o.b, size: o.s })], spacing: { after: 120 }, alignment: o.a });
const H1 = t => new d.Paragraph({ text: t, heading: d.HeadingLevel.HEADING_1 });
const H2 = t => new d.Paragraph({ text: t, heading: d.HeadingLevel.HEADING_2 });
const B = a => a.map(t => new d.Paragraph({ text: t, numbering: { reference: 'b', level: 0 } }));
const T = (rows, widths) => {
  const n = rows[0].length; const w = widths || Array(n).fill(Math.floor(W / n));
  return [new d.Table({ width: { size: w.reduce((a, b) => a + b, 0), type: d.WidthType.DXA }, columnWidths: w,
    rows: rows.map((r, i) => new d.TableRow({ tableHeader: i === 0, cantSplit: true, children: r.map((c, j) => new d.TableCell({
      width: { size: w[j], type: d.WidthType.DXA }, margins: { left: 80, right: 80, top: 40, bottom: 40 },
      shading: i === 0 ? { type: d.ShadingType.CLEAR, fill: '0F172A' } : undefined,
      children: [new d.Paragraph({ children: [new d.TextRun({ text: String(c), size: 16, bold: i === 0, color: i === 0 ? 'FFFFFF' : '0F172A' })] })] })) })) }), P('')];
};
const IMG = (file, maxW = 600, maxH = 640) => {
  const buf = fs.readFileSync(path.join(R, file)); const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const k = Math.min(maxW / w, maxH / h);
  return new d.Paragraph({ alignment: d.AlignmentType.CENTER, keepNext: true, children: [new d.ImageRun({ type: 'png', data: buf, transformation: { width: w * k, height: h * k } })] });
};
const FIG = (file, cap, maxH) => [IMG(file, 580, maxH || 420), P(cap, { i: true, s: 18 })];
const m = F.meta, A = m.artifacts;                                              // veri temizliği ve yapay eşik ölçümleri
const N = JSON.parse(fs.readFileSync(path.join(R, 'ana_model.json')));          // web arayüzündeki ana model
const xg = N.modeller['XGBoost'].e33, x5 = N.modeller['XGBoost'].e50, lr = N.modeller['Lojistik Regresyon'].e33, D = N.deney, Y = N.yapay, E3 = N.esik[1];
const sg = x => (x > 0 ? '+' : '') + dec(x, 2);

const body = [
  new d.Paragraph({ text: 'Kredi Riski Tahminleme', heading: d.HeadingLevel.TITLE, alignment: d.AlignmentType.CENTER, spacing: { before: 2400 } }),
  P('Makine Öğrenmesi Destekli Kredi Risk Analizi, What-If Simülasyonu ve Kredi Optimizasyonu Karar Destek Sistemi', { a: 'center', s: 28 }),
  P('Dokuz Eylül Üniversitesi · Yönetim Bilişim Sistemleri · 4. Sınıf Projesi', { a: 'center' }),
  P('Ekip: [Ad Soyad 1] · [Ad Soyad 2] · [Ad Soyad 3] · [Ad Soyad 4]    Danışman: [Ad Soyad]', { a: 'center' }),
  P('2026', { a: 'center' }),
  new d.Paragraph({ children: [new d.PageBreak()] }),
  H1('Özet'),
  P(`Bu çalışmada, kredi başvurusunun temerrüt olasılığını tahmin eden ve alternatif kredi koşullarını karşılaştıran bir karar destek prototipi geliştirilmiştir. ${num(N.n.toplam)} kayıtlık Credit Risk Dataset ile Lojistik Regresyon, Random Forest ve XGBoost eğitilmiştir. Seçilen XGBoost modeli test verisinde ${dec(xg.roc_auc)} ROC-AUC, ${dec(xg.pr_auc)} PR-AUC ve ${dec(xg.brier)} Brier skoru elde etmiştir. 3:1 maliyet varsayımıyla belirlenen sabit %33 eşiğinde temerrütlerin ${pct(xg.recall)} kadarı yakalanmaktadır. Başarının bir bölümü veri setindeki yapay eşiklerden ve kredi notundan gelmektedir: yapay gruplar çıkarıldığında ROC-AUC ${dec(Y.uc_grup_haric.roc_auc)}, kredi notu çıkarıldığında ${dec(D.notsuz.roc_auc)} olmaktadır. Sistem onay veya ret vermez; nihai karar banka çalışanınındır.`),
  H1('1. Giriş ve Amaç'),
  P('Kredi değerlendirmesinde yalnızca "riskli / risksiz" etiketi karar vericiye yeterli bilgi vermez. Bu proje dört soruya yanıt arar: (1) Temerrüt olasılığı nedir? (2) Tahmini hangi bilgiler etkiliyor? (3) Tutar değişirse risk ve ödeme planı nasıl değişir? (4) Eşiği aşmayan en yüksek tutar nedir?'),
  P('Not: Aşama 1 ve Aşama 2 PDF belgeleri bu rapor hazırlanırken erişilebilir değildi; teslimden önce belgelerle karşılaştırılmalıdır.', { i: true }),
  H1('2. İş Analizi ve Sistem Tasarımı'),
  P('Üç aktör vardır: banka çalışanı, karar destek sistemi ve makine öğrenmesi modeli.'),
  ...T([['Gereksinim', 'Karşılayan bileşen'], ['Girdi doğrulama', 'web/api.py: Musteri, Kosullar'], ['Temerrüt tahmini', 'kredi_modeli.joblib (ön işleme + XGBoost)'], ['Sabit %33 eşik', 'web/api.py: SABIT_ESIK (istekle değiştirilemez)'], ['What-If ve ödeme planı', 'POST /api/what-if'], ['Kullanıcı ekranı', 'web/index.html'], ['Açıklama, en yüksek tutar, risk haritası, portföy', 'scripts/analiz.py (rapor analizleri)']], [4000, 5026]),
  ...FIG('diagrams/1_is_akisi.png', 'Şekil: İş akış diyagramı', 620),
  ...FIG('diagrams/2_use_case.png', 'Şekil: Use Case diyagramı'),
  ...FIG('diagrams/3_mimari.png', 'Şekil: Sistem mimarisi'),
  ...FIG('diagrams/4_veri_akisi.png', 'Şekil: Veri akış diyagramı'),
  ...FIG('diagrams/5_ml_sureci.png', 'Şekil: Makine öğrenmesi süreci', 560),
  H1('3. Veri Seti'),
  H2('3.1 Seçim gerekçesi'),
  P(`Kullanılan dosya credit_risk_dataset.csv, ${num(m.n_raw)} satır ve 12 sütundur (Tse, 2020). Ekip kararıyla seçilmiştir: başvuruda kolay sorulabilen alanlar içerir (yaş, gelir, konut, çalışma süresi, kredi geçmişi, geçmişte ödememe), tutar ve gelir What-If analizine uygundur ve ekibin çalışma defteriyle aynı veridir. Bedeli açıktır: vade, tarih ve para birimi bilgisi yoktur, verinin nasıl toplandığı belgelenmemiştir ve 3.2'de gösterilen yapay eşikleri içerir. Dosyanın SHA-256 özeti: ${m.sha256}`),
  P('LendingClub alt kümesi de denenmiştir; karşılaştırma aşağıdadır. Skorlar farklı veri setlerinde ölçüldüğü için modellerin üstünlüğünü göstermez.'),
  ...T(csv('veri_seti_karsilastirma.csv'), [2000, 2600, 2500, 1926]),
  H2('3.2 Veri setindeki yapay eşikler'),
  P('Gerçek hayatta bir müşteri grubunun tamamının temerrüde düşmesi beklenmez. Veride üç grupta böyle keskin sınırlar bulunmuştur:'),
  ...T([['Grup', 'Kayıt', 'Temerrüt oranı'], ...A.rules.map(r => [r.ad, num(r.n), pct(r.temerrut)])], [5426, 1500, 2100]),
  P(`Karşılaştırma: kredi/gelir oranı %31 altındaki kiracılarda oran ${pct(A.kiraci_alt)}, %31 ve üstündeki kiracı olmayanlarda ${pct(A.kiraci_olmayan_ust)}, geliri 20.000-25.000 $ olanlarda ${pct(A.gelir_ust)}. Bu üç grup kayıtların ${pct(A.toplam_n / m.n_clean)} kadarını, bütün temerrütlerin ise ${pct(A.temerrut_payi)} kadarını oluşturur. Bu keskinlik verinin üretiminden veya işlenmesinden gelen kurallara işaret eder. Kayıtlar silinmemiş, etkileri ayrıca ölçülmüştür (Bölüm 7.2) ve uygulama bu bölgelerdeki başvurularda uyarı gösterir.`),
  H2('3.3 Veri sözlüğü ve değişken kararları'),
  ...T([['Sütun', 'Türkçe', 'Anlam', 'Tip', 'Eksik %', 'Kullanım'], ...csv('veri_sozlugu.csv').slice(1).map(r => r.slice(0, 6))], [2300, 1400, 1900, 1000, 800, 1626]),
  H2('3.4 Hedef değişken'),
  P(`loan_status: 0 = ödedi, 1 = temerrüt. Temizlikten sonra ${num(m.n_clean)} kayıt kalmıştır ve temerrüt oranı ${pct(m.base_rate)} olmuştur.`),
  H2('3.5 Faiz oranı ve kredi notu kararı'),
  P('Faiz oranı, kredi verenin risk değerlendirmesinden sonra belirlendiği için modele alınmamıştır. Kredi notu da kredi verenin değerlendirmesidir; bankada başvuru anında hazır bir not bulunduğu varsayımıyla modelde tutulmuştur. Bu varsayım geçerli değilse not bir sızıntı kaynağıdır. Bu nedenle etkisi ölçülmüştür:'),
  ...T([['Deney (XGBoost, test)', 'ROC-AUC', 'Recall (%33)', 'Precision (%33)'], ...[['Ana model', D.ana], ['Kredi notu çıkarılırsa', D.notsuz], ['Faiz oranı eklenirse', D.faizli], ['Yaş çıkarılırsa', D.yassiz]].map(([n, r]) => [n, dec(r.roc_auc), pct(r.recall), pct(r.precision)])], [3626, 1800, 1800, 1800]),
  P(`Notlara göre temerrüt oranı: ${Object.entries(N.not_temerrut).map(([k, v]) => k + ' ' + pct(v, 0)).join(', ')}. C ile D arasındaki sıçrama, notun cevabın önemli bir bölümünü taşıdığını gösterir.`),
  H1('4. Ön İşleme ve Özellik Mühendisliği'),
  ...B([...m.steps.slice(1).map(([t, n], i) => `${t}: ${num(m.steps[i][1])} kayıttan ${num(n)} kayda inmiştir.`),
    `Tabakalı ayrım: eğitim ${num(N.n.egitim)}, test ${num(N.n.test)} (%80 / %20, random_state = 42).`,
    'Sayısal eksikler medyanla doldurulup ölçeklenmiş, kategorik değişkenler one-hot kodlanmıştır. Bütün değerler yalnızca eğitim verisinden öğrenilmiştir (scikit-learn Pipeline).',
    'Kredi/gelir oranı tutar ve gelirden yeniden hesaplanmıştır (dört basamak).',
    'Vade veri setinde yoktur. Vade ve faiz yalnızca ödeme planında kullanılır, tahmini etkilemez.',
    'Sınıf dengesizliği için yeniden örnekleme kullanılmamış, dengesizlik eşik seçimiyle yönetilmiştir.']),
  H1('5. Keşifsel Veri Analizi'),
  ...notes.filter(n => +n.file.slice(0, 2) <= 14).flatMap(n => [H2(n.title), IMG('figures/' + n.file, 560, 400), P(n.comment)]),
  H1('6. Modeller'),
  H2('6.1 Lojistik Regresyon'),
  P('Doğrusal bir skor hesaplanır ve sigmoid fonksiyonuyla 0-1 aralığına çevrilir:'),
  P('z = β₀ + β₁x₁ + … + βₙxₙ          P(temerrüt) = 1 / (1 + e^(−z))', { a: 'center', b: true }),
  P(`Arayüzün açılış örneğinde (Ayşe Y., varsayımsal başvuru: 27 yaş, 48.000 $ gelir, kiracı, not B, 15.000 $ talep) β₀ = ${dec(N.lr.b0, 4)}, z = ${dec(N.lr.z, 4)} ve P = ${pct(N.lr.p, 2)} bulunur. Aynı başvuruya XGBoost ${pct(N.ayse.pd, 2)} vermektedir. Fark, XGBoost'un 3.2'deki yapay kiracı kuralını öğrenmesinden, doğrusal modelin öğrenememesinden kaynaklanır.`),
  ...T([['Özellik', 'β'], ...N.lr.katsayi.map(([n, v]) => [n, dec(v)])], [6000, 3026]),
  H2('6.2 Random Forest'),
  P('300 karar ağacının oylarının ortalaması alınır. Doğrusal olmayan ilişkileri öğrenir ve tek ağaca göre ezberlemeye daha dayanıklıdır.'),
  H2('6.3 XGBoost'),
  P('Her biri öncekilerin hatasını düzelten 300 ağaç art arda eklenir (öğrenme oranı 0,05, derinlik 5, satır ve sütun örneklemesi 0,8). Üç model arasında en yüksek ROC-AUC değerini verdiği için ana model seçilmiştir.'),
  H1('7. Sonuçlar'),
  P('Test seti, eşik %33:', { b: true }),
  ...T([['Model', 'Accuracy', 'Precision', 'Recall', 'F1', 'ROC-AUC', 'PR-AUC', 'Brier', 'Ceza (3:1)'], ...Object.entries(N.modeller).map(([n, { e33: r }]) => [n, dec(r.accuracy), dec(r.precision), dec(r.recall), dec(r.f1), dec(r.roc_auc), dec(r.pr_auc), dec(r.brier), num(r.maliyet)])], [2106, 865, 865, 865, 865, 865, 865, 865, 865]),
  P(`XGBoost, ${num(xg.tp + xg.fn)} temerrütlü müşterinin ${num(xg.tp)} tanesini yakalamış, ${num(xg.fn)} tanesini kaçırmış, ${num(xg.fp)} sağlam müşteriye yanlış alarm vermiştir. Eşik %50 olsaydı kaçan ${num(x5.fn)}, yanlış alarm ${num(x5.fp)} olurdu. Eğitim verisinde 5 katlı çapraz doğrulama ROC-AUC değeri ${dec(N.cv.ortalama)} ± ${dec(N.cv.std)} bulunmuştur; sonuç tek bir bölünmeye bağlı değildir.`),
  ...FIG('figures/a01_roc.png', 'Şekil: ROC eğrisi', 360), ...FIG('figures/a02_pr.png', 'Şekil: Precision-Recall eğrisi. Kesikli çizgi temerrüt oranıdır.', 360),
  ...FIG('figures/a04_karisiklik.png', 'Şekil: Karışıklık matrisleri, eşik %33. Sol alt hücre kaçırılan temerrütlerdir.'),
  H2('7.1 Kalibrasyon'),
  P('Noktalar köşegene yakınsa, örneğin %20 denilen grubun yaklaşık %20\'si gerçekten temerrüde düşmüştür. XGBoost %20 civarında riski biraz yüksek, %70 civarında biraz düşük tahmin etmektedir.'),
  ...FIG('figures/a03_kalibrasyon.png', 'Şekil: Kalibrasyon eğrisi', 360),
  H2('7.2 Skorun ne kadarı yapay eşiklerden geliyor?'),
  ...T([['Test kayıtları', 'Kayıt', 'Temerrüt', 'ROC-AUC', 'Recall', 'Precision'], ...[['Tüm test seti', Y.hepsi], ['Kiracı-oran kuralı hariç', Y.kural1_haric], ['Üç yapay grup hariç', Y.uc_grup_haric]].map(([n, r]) => [n, num(r.n), pct(r.temerrut), dec(r.roc_auc), pct(r.recall), pct(r.precision)])], [3026, 1200, 1200, 1200, 1200, 1200]),
  P(`Yapay gruplar çıkarıldığında recall ${pct(Y.hepsi.recall)} değerinden ${pct(Y.uc_grup_haric.recall)} değerine düşer. Gerçek hayattaki başarı için bu değerler daha gerçekçi bir göstergedir.`),
  H2('7.3 Kontrol modeli'),
  P(`Kredi notunu kullanmayan, olasılıkları ayrıca kalibre edilen ve "tutar artınca risk azalamaz, gelir artınca artamaz" kısıtı taşıyan ikinci bir XGBoost modeli kontrol amacıyla eğitilmiştir. ROC-AUC değeri ${dec(A.test_hepsi.roc_auc)}, yapay gruplar hariç ${dec(A.test_haric.roc_auc)} olmuştur. Arayüz ana modeli kullanır; kontrol modeli projedeki isteğe bağlı ayrıntılı ekranlarda (app/ klasörü) yer alır.`),
  H1('8. Maliyet Tabanlı Karar Eşiği'),
  P('Kaçırılan temerrüt (FN), yanlış alarmdan (FP) daha maliyetli kabul edilmiş ve üç oran denenmiştir. Ceza puanı birimsizdir; para tutarı değildir.'),
  ...T([['Oran FN:FP', 'Seçilen eşik', 'Recall', 'Precision', 'Kaçan', 'Yanlış alarm', 'Ceza', 'Yalnız eğitim verisiyle eşik'], ...N.esik.map(r => [r.oran, pct(r.test_esik, 0), pct(r.recall), pct(r.precision), num(r.fn), num(r.fp), num(r.test_maliyet), pct(r.cv_esik, 0)])], [1100, 1100, 1000, 1100, 1000, 1200, 1000, 1526]),
  P(`3:1 oranı ve %33 eşiği, precision ve F1 dengesini koruduğu için seçilmiştir. 4:1 oranı ${N.esik[1].fn - N.esik[2].fn} riskli başvuruyu daha yakalar, ancak ${N.esik[2].fp - N.esik[1].fp} sağlam başvuruya daha yanlış alarm verir.`),
  P(`Sınırlılık: eşik test verisi üzerinde taranmıştır. Kontrol için aynı tarama yalnızca eğitim verisinde 5 katlı çapraz doğrulamayla yapılmış ve ${pct(E3.cv_esik, 0)} bulunmuştur. Bu eşiğin test cezası ${num(E3.cv_esigin_test_maliyeti)}, %33 eşiğininki ${num(E3.test_maliyet)} puandır; fark küçüktür ve %33 kararı bu aralıkta kararlıdır.`),
  ...FIG('figures/a05_esik.png', 'Şekil: Eşik ve ceza puanı', 330),
  ...T([['Eşik', 'İncelemeye giden', 'Yakalanan', 'Kaçan', 'Yanlış alarm', 'Ceza (3:1)'], ...N.esik_tablo.map(r => [pct(r.esik, 0), pct(r.isaretlenen), num(r.tp), num(r.fn), num(r.fp), num(r.maliyet)])]),
  H1('9. Açıklanabilirlik (SHAP)'),
  P('TreeSHAP, her bilginin tahmini log-odds cinsinden ne kadar yukarı veya aşağı ittiğini verir; taban değerle toplamı sigmoidden geçirilince modelin olasılığı elde edilir. Katkılar nedensellik kanıtı değildir ve yüzde puan olarak okunmaz.'),
  ...FIG('figures/a06_onem.png', `Şekil: Ortalama etki. En etkili bilgiler: ${N.onem.slice(0, 3).map(r => r[0].toLocaleLowerCase('tr-TR')).join(', ')}.`, 330),
  P(`Ayşe Y. örneğinde taban ${dec(N.ayse.taban, 2)}, katkılarla toplam ${dec(N.ayse.toplam, 2)} ve olasılık ${pct(N.ayse.pd, 1)} olur. En büyük katkılar:`),
  ...B(N.ayse.katki.slice(0, 4).map(([a, b, v]) => `${a} (${b}): ${sg(v)}`)),
  ...FIG('figures/a07_ornek.png', 'Şekil: Ayşe Y. örneğinde katkılar', 340),
  H1('10. What-If Simülasyonu'),
  P('Müşteri profili sabit tutulur, kredi koşulları değiştirilir. Tutar değişince kredi/gelir oranı yeniden hesaplanır ve aynı model çalışır. Faiz ve vade yalnızca ödeme planını değiştirir. Taksit anüite formülüyle hesaplanır; vergi (KKDF/BSMV), sigorta ve dosya masrafı dahil değildir.'),
  P('Taksit = Tutar × r / (1 − (1 + r)^(−n)),  r = yıllık faiz / 12', { a: 'center', b: true }),
  ...T([['Başvuru (%36 faiz, 24 ay)', 'Tutar', 'Aylık taksit', 'Toplam faiz', 'PD', 'Durum'], ...[['Ayşe Y. (kira, not B)', N.ayse], ['İpotekli, not D', N.ornek2]].flatMap(([n, o]) => o.senaryo.map(r => [n, num(r.tutar) + ' $', dec(r.aylik_taksit, 2) + ' $', num(r.toplam_faiz_maliyeti) + ' $', pct(r.pd), r.pd >= 0.33 ? 'RİSKLİ' : 'UYGUN']))], [2726, 1200, 1400, 1300, 1100, 1300]),
  ...FIG('figures/a08_tutar.png', 'Şekil: Tutara göre risk. Ayşe Y. örneğindeki dik sıçrama yapay kiracı kuralıdır.', 340),
  P(`Model ağaç tabanlı ve kısıtsız olduğu için risk basamaklı ve yer yer dalgalı değişir. Tutar %20 azaltıldığında test kayıtlarının ${pct(N.tutarsiz.oran)} kadarında PD 1 puandan fazla artmış, ${N.tutarsiz.donen} kayıtta durum UYGUN'dan RİSKLİ'ye dönmüştür.`),
  ...FIG('diagrams/6_whatif.png', 'Şekil: What-If algoritması', 480),
  H1('11. En Yüksek Uygun Tutar'),
  P(`500-35.000 $ aralığında ${N.ayse.denenen} tutar 100 $ adımla denenmiş ve %33 eşiğinin altında kalan en yüksek tutar aranmıştır. Ayşe Y. için ${num(N.ayse.en_yuksek)} $ (PD ${pct(N.ayse.en_yuksek_pd)}), ipotekli ve notu D olan başvuru için ${num(N.ornek2.en_yuksek)} $ (PD ${pct(N.ornek2.en_yuksek_pd)}) bulunmuştur. Bu hesap rapor analizidir; arayüzde tutarı değiştirip senaryo ekleyerek aynı sonuca ulaşılabilir.`),
  ...FIG('diagrams/7_optimizasyon.png', 'Şekil: Arama algoritması', 520),
  H1('12. Risk Haritası ve Portföy Zararı'),
  ...FIG('figures/a09_harita.png', 'Şekil: Tutar ve gelire göre risk. Koyu çizgi %33 eşiği, yıldız 15.000 $ / 48.000 $ başvurusudur.'),
  P('Monte Carlo: beklenen zarar = PD × LGD × EAD. 1.000 test kredisi, LGD = %45 (varsayım), 10.000 simülasyon. Bağımlılık tek faktörlü Gauss kopulasıyla modellenir; ρ varsayımdır.'),
  ...T([['Senaryo', 'Beklenen zarar ($)', '%95 ($)', '%99 ($)'], ...Object.entries(N.mc).map(([k, v]) => [k, num(v.mean), num(v.p95), num(v.p99)])]),
  P('Korelasyon beklenen zararı değiştirmez, kötü senaryodaki kaybı büyütür.'),
  H1('13. Uygulama ve Test'),
  P('Arayüz tek sayfalık bir paneldir ve beş bölümden oluşur: başvuru girdileri, What-If koşulları, risk değerlendirmesi ve ödeme özeti, müşteri profili özeti, karşılaştırmalı senaryo tablosu. Tarayıcı hiçbir olasılık hesaplamaz; bütün sonuçlar FastAPI servisinin POST /api/what-if adresinden gelir. Servis sütun sırasını meta dosyasından alır, kredi/gelir oranını kendisi hesaplar ve eşiği sabit uygular. İsim modele gönderilmez.'),
  IMG('screenshots/panel.png', 600, 400), P('Ekran görüntüsü: açılış ekranı', { i: true, s: 18 }),
  IMG('screenshots/panel_uygun.png', 600, 400), P('Ekran görüntüsü: ipotekli, not D örneği', { i: true, s: 18 }),
  P('84 otomatik test çalıştırılmış ve tamamı geçmiştir. Yeni servis için: defter sonucunun birebir üretilmesi, servisin doğrudan modelle aynı sonucu vermesi, faiz ve vadenin PD değerini değiştirmemesi, sabit eşik, hatalı isteklerin reddi, taksit formülü ve uyarılar denetlenmiştir.'),
  H1('14. Etik Değerlendirme'),
  ...B(['İnsan denetimi: sistem onay veya ret vermez.', 'Yaş modele girmektedir. Birçok ülkede yaşın kredi kararında kullanımı sınırlıdır; çıkarılması ROC-AUC değerini yalnızca ' + dec(D.ana.roc_auc - D.yassiz.roc_auc) + ' düşürür.', 'Cinsiyet gibi bilgiler veride olmadığı için modelin adil olduğu söylenemez; ev sahipliği dolaylı vekil olabilir.', 'Türkiye\'de gerçek kullanım için KVKK uyumu, düzenleyici onay ve yerel veriyle yeniden eğitim gerekir.']),
  P('Yaş gruplarında %33 eşiğinin sonuçları (test):', { b: true }),
  ...T([['Yaş', 'Kayıt', 'Gerçek temerrüt', 'Ortalama tahmin', 'Yanlış alarm', 'Recall'], ...N.yas_gruplari.map(r => [r.grup, num(r.n), pct(r.temerrut), pct(r.ort_pd), pct(r.yanlis_alarm), pct(r.recall)])]),
  P('Gruplar arasındaki farklar küçüktür.'),
  H1('15. Sınırlılıklar'),
  ...B(['Verinin kaynağı, ülkesi, dönemi ve para birimi belgelenmemiştir; sonuçlar Türkiye\'deki başvurulara genellenemez.', `Veride yapay eşikler vardır; bu gruplar hariç ROC-AUC ${dec(Y.uc_grup_haric.roc_auc)} olur. Arayüz bu durumlarda uyarı gösterir.`, `Kredi notu en etkili bilgidir ve başvuru anında bulunduğu varsayılmıştır; notsuz ROC-AUC ${dec(D.notsuz.roc_auc)} olur.`, 'Karar eşiği ve model seçimi test verisi üzerinde yapılmıştır; ayrı bir doğrulama seti daha doğru olurdu.', 'Tutar azalınca riskin arttığı tutarsız durumlar görülebilir (Bölüm 10).', 'Vade ve tarih yoktur: vadenin riske etkisi ölçülemez, zaman bazlı test yapılamaz.', 'What-If nedensel tahmin değildir; LGD ve korelasyon varsayımdır.']),
  H1('16. Güçlü Yönler'),
  ...B(['Verideki yapay eşikler ve kredi notunun etkisi ölçülüp açıkça raporlanmıştır.', 'Eşik keyfi değil, maliyet varsayımına bağlıdır.', 'Arayüz gerçek modele bağlıdır; ekranda sabit yazılmış sonuç yoktur.', 'Eğitim tek komutla aynı sonucu üretir ve testlidir.']),
  H1('17. Sonuç ve Gelecek Çalışmalar'),
  P('Sistem, bir temerrüt modelini sorgulanabilir bir karar desteğine dönüştürmektedir. Gelecekte yerel ve güncel veri, ayrı doğrulama setiyle eşik seçimi, tutar ve gelirde tutarlılık kısıtı, adalet analizi, model izleme ve vadeyi içeren bir veri seti ele alınabilir.'),
  H1('Kaynakça'),
  ...['Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1), 1–3.',
    'Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785–794). ACM. https://doi.org/10.1145/2939672.2939785',
    'Elkan, C. (2001). The foundations of cost-sensitive learning. In Proceedings of the 17th International Joint Conference on Artificial Intelligence (pp. 973–978). Morgan Kaufmann.',
    'Hofmann, H. (1994). Statlog (German credit data) [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5NC77',
    'Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems, 30, 3146–3154.',
    'Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., & Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. Nature Machine Intelligence, 2(1), 56–67. https://doi.org/10.1038/s42256-019-0138-9',
    'Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765–4774.',
    'Niculescu-Mizil, A., & Caruana, R. (2005). Predicting good probabilities with supervised learning. In Proceedings of the 22nd International Conference on Machine Learning. ACM.',
    'Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432. https://doi.org/10.1371/journal.pone.0118432',
    'Tse, L. (2020). Credit risk dataset [Data set]. Kaggle. https://www.kaggle.com/datasets/laotse/credit-risk-dataset',
  ].map(t => new d.Paragraph({ text: t, indent: { left: 720, hanging: 720 }, spacing: { after: 120 } })),
];
const st = (size, extra = {}) => ({ run: { font: 'Calibri', size, bold: true, color: '0F172A' }, paragraph: { spacing: { before: 240, after: 140 }, keepNext: true, ...extra } });
const doc = new d.Document({
  styles: { default: { document: { run: { font: 'Calibri', size: 22 } }, title: st(56), heading1: st(30), heading2: st(25) } },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: d.LevelFormat.BULLET, text: '•', alignment: d.AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new d.Footer({ children: [new d.Paragraph({ alignment: 'center', children: [new d.TextRun({ children: [d.PageNumber.CURRENT], size: 18 })] })] }) },
    children: body }],
});
d.Packer.toBuffer(doc).then(b => fs.writeFileSync(path.join(__dirname, '..', 'docs', 'Kredi_Riski_Tahminleme_Akademik_Rapor.docx'), b));

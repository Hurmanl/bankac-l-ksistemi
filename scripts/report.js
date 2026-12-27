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
const m = F.meta, A = m.artifacts, ex = F.example, names = ['Lojistik Regresyon', 'XGBoost', 'LightGBM', 'XGBoost (kısıtsız)'];
const test = Object.fromEntries(F.test.map(r => [r.model, r]));
const xg = test['XGBoost'], lr = test['Lojistik Regresyon'];

const body = [
  new d.Paragraph({ text: 'Kredi Riski Tahminleme', heading: d.HeadingLevel.TITLE, alignment: d.AlignmentType.CENTER, spacing: { before: 2400 } }),
  P('Makine Öğrenmesi Destekli Kredi Risk Analizi, What-If Simülasyonu ve Kredi Optimizasyonu Karar Destek Sistemi', { a: 'center', s: 28 }),
  P('Dokuz Eylül Üniversitesi · Yönetim Bilişim Sistemleri · 4. Sınıf Projesi', { a: 'center' }),
  P('Ekip: [Ad Soyad 1] · [Ad Soyad 2] · [Ad Soyad 3] · [Ad Soyad 4]    Danışman: [Ad Soyad]', { a: 'center' }),
  P('2026', { a: 'center' }),
  new d.Paragraph({ children: [new d.PageBreak()] }),
  H1('Özet'),
  P(`Bu çalışmada, kredi başvurusunun temerrüt olasılığını tahmin eden, tahmini açıklayan ve alternatif kredi koşullarını araştıran bir karar destek prototipi geliştirilmiştir. ${num(m.n_clean)} kayıtlık Credit Risk Dataset ile Lojistik Regresyon, XGBoost ve LightGBM eğitilmiştir. Kredi verenin değerlendirmesinden sonra oluşan değişkenler (faiz, kredi notu) dışarıda bırakılmıştır. Ana model XGBoost, hiç görülmemiş test setinde ${dec(xg.roc_auc)} ROC-AUC, ${dec(xg.pr_auc)} PR-AUC ve ${dec(xg.brier)} Brier skoru elde etmiştir. Bu başarının bir bölümü veri setindeki yapay eşiklerden gelmektedir: bu kayıtlar çıkarıldığında ROC-AUC ${dec(A.test_haric.roc_auc)} olmaktadır. Sistem otomatik onay veya ret vermez, nihai karar banka çalışanınındır.`),
  H1('1. Giriş ve Amaç'),
  P('Kredi değerlendirmesinde yalnızca "riskli / risksiz" etiketi karar vericiye yeterli bilgi vermez. Bu proje dört soruya yanıt arar: (1) Temerrüt olasılığı nedir? (2) Tahmini hangi faktörler etkiliyor? (3) Tutar veya gelir değişirse risk nasıl değişir? (4) Bankanın risk eşiğini aşmayan en yüksek tutar nedir?'),
  P('Not: Aşama 1 ve Aşama 2 PDF belgeleri bu rapor hazırlanırken erişilebilir değildi. Gereksinimler, ekibin master prompt metninden alınmıştır; teslimden önce belgelerle karşılaştırılmalıdır.', { i: true }),
  H1('2. İş Analizi ve Sistem Tasarımı'),
  P('Üç aktör vardır: banka çalışanı, karar destek sistemi ve makine öğrenmesi modeli.'),
  ...T([['Gereksinim', 'Karşılayan bileşen'], ['Girdi doğrulama', 'engine.validate'], ['Temerrüt tahmini', 'RiskModel.predict_pd'], ['Açıklama', 'TreeSHAP katkıları'], ['What-If', 'engine.scenario'], ['Maksimum tutar', 'engine.optimize'], ['Risk haritası', 'engine.heatmap'], ['Portföy zararı', 'montecarlo.simulate'], ['Raporlama', 'reporting (PDF, Excel)']], [4000, 5026]),
  ...FIG('diagrams/1_is_akisi.png', 'Şekil: İş akış diyagramı', 620),
  ...FIG('diagrams/2_use_case.png', 'Şekil: Use Case diyagramı'),
  ...FIG('diagrams/3_mimari.png', 'Şekil: Sistem mimarisi'),
  ...FIG('diagrams/4_veri_akisi.png', 'Şekil: Veri akış diyagramı'),
  ...FIG('diagrams/5_ml_sureci.png', 'Şekil: Makine öğrenmesi süreci', 560),
  H1('3. Veri Seti'),
  H2('3.1 Seçim gerekçesi'),
  P(`Kullanılan dosya credit_risk_dataset.csv, ${num(m.n_raw)} satır ve 12 sütundur (Tse, 2020). Ekip kararıyla seçilmiştir: başvuruda kolay sorulabilen alanlar içerir (yaş, gelir, konut, çalışma süresi, kredi geçmişi, geçmişte ödememe), tutar ve gelir What-If analizine uygundur ve ekibin çalışma defteriyle aynı veridir. Bedeli açıktır: vade, tarih ve para birimi bilgisi yoktur, verinin nasıl toplandığı belgelenmemiştir ve 3.2'de gösterilen yapay eşikleri içerir. Dosyanın SHA-256 özeti: ${m.sha256}`),
  P('Daha önce LendingClub alt kümesiyle de aynı sistem kurulmuş ve test edilmiştir; karşılaştırma aşağıdadır. Skorlar farklı veri setlerinde ölçüldüğü için modellerin üstünlüğünü göstermez.'),
  ...T(csv('veri_seti_karsilastirma.csv'), [2000, 2600, 2500, 1926]),
  H2('3.2 Veri setindeki yapay eşikler'),
  P('Gerçek hayatta bir müşteri grubunun tamamının temerrüde düşmesi beklenmez. Veride üç grupta böyle keskin sınırlar bulunmuştur:'),
  ...T([['Grup', 'Kayıt', 'Temerrüt oranı'], ...A.rules.map(r => [r.ad, num(r.n), pct(r.temerrut)])], [5426, 1500, 2100]),
  P(`Karşılaştırma: kredi/gelir oranı %31 altındaki kiracılarda oran ${pct(A.kiraci_alt)}, %31 ve üstündeki kiracı olmayanlarda ${pct(A.kiraci_olmayan_ust)}, geliri 20.000-25.000 $ olanlarda ${pct(A.gelir_ust)}. Bu üç grup kayıtların ${pct(A.toplam_n / m.n_clean)} kadarını, bütün temerrütlerin ise ${pct(A.temerrut_payi)} kadarını oluşturur. Bu keskinlik verinin üretiminden veya işlenmesinden gelen kurallara işaret eder. Kayıtlar silinmemiş, etkileri ayrıca ölçülmüştür (Bölüm 7.1) ve uygulama bu bölgelerdeki başvurularda uyarı gösterir.`),
  H2('3.3 Veri sözlüğü ve değişken kararları'),
  ...T([['Sütun', 'Türkçe', 'Anlam', 'Tip', 'Eksik %', 'Kullanım'], ...csv('veri_sozlugu.csv').slice(1).map(r => r.slice(0, 6))], [2300, 1400, 1900, 1000, 800, 1626]),
  P('Çıkarılan değişkenlerin gerekçeleri:', { b: true }),
  ...B(csv('veri_sozlugu.csv').slice(1).filter(r => r[5].startsWith('Çıkarıldı')).map(r => `${r[0]}: ${r[6]}`)),
  H2('3.4 Hedef değişken'),
  P(`loan_status: 0 = ödedi, 1 = temerrüt. Temizlikten sonra ${num(m.n_clean)} kayıt kalmıştır ve temerrüt oranı ${pct(m.base_rate)} olmuştur.`),
  H2('3.5 Veri sızıntısı: faiz ve kredi notu'),
  P(`Faiz oranı ve kredi notu, kredi verenin risk değerlendirmesinin sonucudur; başvuru anında henüz yoktur. Modele eklenselerdi ROC-AUC ${dec(m.ablation['Ana model'])} yerine ${dec(m.ablation['+ faiz ve kredi notu (SIZINTILI, kullanılmadı)'])} görünecekti. Bu artış gerçek kullanımda elde edilemeyecek sahte bir başarıdır.`),
  H1('4. Ön İşleme ve Özellik Mühendisliği'),
  ...B([`Tabakalı ayrım: eğitim ${num(m.n_train)}, doğrulama ${num(m.n_valid)}, test ${num(m.n_test)}.`,
    ...m.steps.slice(1).map(([t, n], i) => `${t}: ${num(m.steps[i][1])} kayıttan ${num(n)} kayda inmiştir.`),
    'Çalışma süresindeki eksikler medyanla doldurulmuş, gelir, çalışma süresi ve kredi geçmişi %99,5 sınırında kırpılmıştır. Medyan ve sınırlar yalnızca eğitim verisinden öğrenilmiştir.',
    'Kategorik değişkenler one-hot; ilk kategori referanstır.',
    'Türetilen özellik: kredi/gelir oranı. Ham sütun iki basamağa yuvarlandığı için oran tutar ve gelirden yeniden hesaplanmıştır.',
    'Vade veri setinde yoktur. Uygulamada yalnızca taksit hesabında kullanılır, risk tahminini etkilemez.',
    'Sınıf dengesizliği için yeniden örnekleme veya sınıf ağırlığı kullanılmamıştır; bunlar olasılıkları bozar. Dengesizlik eşik seçimiyle yönetilmiştir.']),
  H1('5. Keşifsel Veri Analizi'),
  ...notes.filter(n => +n.file.slice(0, 2) <= 14).flatMap(n => [H2(n.title), IMG('figures/' + n.file, 560, 400), P(n.comment)]),
  H1('6. Modeller'),
  H2('6.1 Lojistik Regresyon'),
  P('Doğrusal bir skor hesaplanır ve sigmoid fonksiyonuyla 0-1 aralığına çevrilir:'),
  P('z = β₀ + β₁x₁ + … + βₙxₙ          P(Default) = 1 / (1 + e^(−z))', { a: 'center', b: true }),
  P('Katsayılar standartlaştırılmış özellikler içindir: β > 0 riski artırır, e^β bir standart sapmalık artışta odds çarpanıdır. Birbiriyle ilişkili özelliklerde (tutar, gelir, oran) tek tek katsayı işaretleri yanıltıcı olabilir.'),
  ...T([['Özellik', 'β (standart)', 'Odds çarpanı'], ...F.lr_coef.map(r => [r.feature, dec(r.beta_std), dec(r.odds_ratio_1sd)])]),
  H2('6.2 Gerçek örnek: olasılık nasıl hesaplandı?'),
  P(`Test setindeki bir başvuru: ${num(ex.app.loan_amnt)} $, yıllık gelir ${num(ex.app.annual_inc)} $, konut kredili, amaç borç birleştirme. (Gösterime uygun olduğu için 200 test kaydı arasından seçilmiştir; gerçekte ${ex.outcome ? 'temerrüde düşmüştür' : 'ödenmiştir'}.) Lojistik regresyon: β₀ = ${dec(m.lr_intercept,4)}, z = ${dec(ex.lr_z,4)}, ham olasılık 1/(1+e^(−z)) = ${pct(ex.lr_raw,2)}, kalibrasyondan sonra ${pct(ex.lr_pd,2)}. Aynı başvuruda XGBoost ${pct(ex.pd,2)} tahmin eder; risk puanı ${ex.score}, sınıf ${ex.cls}.`),
  H2('6.3 XGBoost ve LightGBM'),
  P(`XGBoost, her biri öncekilerin hatasını düzelten karar ağaçları ekler; doğrusal olmayan ilişkileri ve etkileşimleri öğrenir. 14 rastgele hiperparametre denemesi eğitim içinden ayrılan bir dilimde log-loss ile karşılaştırılmıştır. Seçilen: derinlik ${m.best_params.max_depth}, öğrenme oranı ${m.best_params.learning_rate}, min_child_weight ${m.best_params.min_child_weight}, subsample ${m.best_params.subsample}, colsample ${m.best_params.colsample_bytree}, lambda ${m.best_params.reg_lambda}, ${m.trees} ağaç (erken durdurma). LightGBM üçüncü karşılaştırma modelidir.`),
  P(`Monotonluk kısıtı: tutar ve kredi/gelir oranı artarken risk azalamaz, gelir artarken artamaz, geçmişte ödememe kaydı riski azaltamaz. Amaç What-If sonuçlarının ekonomik olarak tutarlı olmasıdır. Bedeli küçük değildir: kısıtsız modelin ROC-AUC değeri ${dec(test['XGBoost (kısıtsız)'].roc_auc)}, kısıtlı modelinki ${dec(xg.roc_auc)}. Buna karşılık kısıtsız modelde ${m.paradox.n} test başvurusunun ${m.paradox.kisitsiz} tanesinde gelir artınca risk 1 puandan fazla yükselmektedir; kısıtlı modelde bu sayı ${m.paradox.kisitli} olmuştur. What-If için tutarlı sonuç gerektiğinden kısıtlı model seçilmiştir.`),
  H1('7. Sonuçlar'),
  P('Test seti, eşik %25:', { b: true }),
  ...T([['Model', 'Accuracy', 'Precision', 'Recall', 'F1', 'ROC-AUC', 'PR-AUC', 'Brier', 'Maliyet'], ...names.map(n => { const r = test[n]; return [n, dec(r.accuracy), dec(r.precision), dec(r.recall), dec(r.f1), dec(r.roc_auc), dec(r.pr_auc), dec(r.brier, 4), num(r.cost)]; })], [2106, 865, 865, 865, 865, 865, 865, 865, 865]),
  P(`Yorum: XGBoost, lojistik regresyondan ROC-AUC'de ${dec(xg.roc_auc - lr.roc_auc)} daha iyidir. %25 eşiğinde temerrütlerin ${pct(xg.recall)} kadarı yakalanır, başvuruların ${pct(xg.flagged / m.n_test)} kadarı incelemeye gider ve bunların ${pct(xg.precision)} kadarı gerçekten temerrüttür. 0,50 eşiğinde accuracy ${pct(F.test05.find(r=>r.model==='XGBoost').accuracy)} olur ama recall ${pct(F.test05.find(r=>r.model==='XGBoost').recall)} değerine düşer. Test seti dışında, eğitim ve doğrulama verisinde yapılan 5 katlı çapraz doğrulamada ROC-AUC ${dec(m.cv.mean)} ± ${dec(m.cv.std)} bulunmuştur; sonuç tek bir bölünmeye bağlı değildir.`),
  ...notes.filter(n => +n.file.slice(0, 2) >= 15).flatMap(n => [H2(n.title), IMG('figures/' + n.file, 560, 420), P(n.comment)]),
  H2('7.1 Skorun ne kadarı yapay eşiklerden geliyor?'),
  ...T([['Test kayıtları', 'Kayıt', 'Temerrüt', 'ROC-AUC', 'Recall', 'Precision'], ...[['Tüm test seti', A.test_hepsi], ['Kiracı-oran kuralı hariç', A.test_kural1_haric], ['Üç yapay grup hariç', A.test_haric]].map(([n, r]) => [n, num(r.n), pct(r.temerrut), dec(r.roc_auc), pct(r.recall), pct(r.precision)])], [3026, 1200, 1200, 1200, 1200, 1200]),
  P(`Yapay gruplar testten çıkarıldığında ROC-AUC ${dec(A.test_hepsi.roc_auc)} değerinden ${dec(A.test_haric.roc_auc)} değerine, recall ${pct(A.test_hepsi.recall)} değerinden ${pct(A.test_haric.recall)} değerine düşer. Modelin gerçek hayattaki başarısı için ikinci değerler daha gerçekçi bir göstergedir.`),
  H2('7.2 Sızıntı ve yaş deneyleri'),
  ...T([['Deney (XGBoost)', 'Test ROC-AUC'], ...Object.entries(m.ablation).map(([k, v]) => [k, dec(v, 4)])], [6500, 2526]),
  P('Yaşın katkısı çok küçüktür. Veri setinde tarih bulunmadığı için zaman bazlı test yapılamamıştır.'),
  H1('8. Maliyet Tabanlı Risk Eşiği'),
  P('Kalibre bir olasılık p için, incelemeye yönlendirmek p × C_FN > (1 − p) × C_FP olduğunda daha ucuzdur. Buradan:'),
  P('Eşik = C_FP / (C_FP + C_FN) = 1 / (1 + 3) = 0,25', { a: 'center', b: true }),
  P(`3:1 oranı ekibin varsayımıdır, gerçek bir bankanın maliyeti değildir. Doğrulama verisinde en düşük maliyet ${pct(F['best_doğrulama'][0],0)} eşiğinde bulunmuştur (${num(F['best_doğrulama'][1])}); %25 eşiğinin maliyeti ${num(F.cost_default_valid)} ile buna yakındır. Eşik test verisine bakılarak seçilmemiştir. Ekibin ilk çalışma defterindeki %33 eşiği, test verisi üzerinde ve kredi notu modele girmişken seçildiği için kullanılmamıştır.`),
  ...T([['Eşik', 'Senaryo', 'İncelemeye giden', 'Yakalanan temerrüt', 'Kaçan', 'Yanlış alarm', 'Maliyet'], ...F.thresholds.map(t => [pct(t.t, 2), t.label, num(t.flagged), num(t.tp), num(t.fn), num(t.fp), num(t.cost)])], [900, 2226, 1300, 1300, 1000, 1150, 1150]),
  H1('9. Açıklanabilirlik (SHAP)'),
  P('TreeSHAP her özelliğin log-odds cinsinden katkısını verir; taban değer ile katkıların toplamı sigmoidden geçirilince model olasılığı elde edilir (testle doğrulanmıştır). Örnek başvuru için:'),
  ...B(ex.factors),
  P('Bu katkılar modelin davranışını anlatır; nedensellik kanıtı değildir ve yüzde puan olarak okunmamalıdır.'),
  H1('10. What-If Simülasyonu'),
  P('Model yeniden eğitilmez. Tutar veya gelir değiştiğinde kredi/gelir oranı yeniden hesaplanır ve aynı model çalışır. Risk farkı yüzde puan olarak verilir. Ağaç tabanlı model basamaklı davranır: küçük değişikliklerde risk aynı kalabilir, bir sınır aşıldığında sıçrayabilir.'),
  ...T([['Senaryo', 'PD'], ['Mevcut başvuru', pct(ex.pd, 2)], ['Tutar -%20', pct(ex.amount['-20'], 2)], ['Tutar +%20', pct(ex.amount['20'], 2)], ...Object.entries(ex.income).map(([k, v]) => ['Gelir ' + k, pct(v, 2)])], [6000, 3026]),
  ...FIG('diagrams/6_whatif.png', 'Şekil: What-If algoritması', 480),
  H1('11. Kredi Optimizasyonu'),
  P('Tüm tutarlar denenir; monotonluk varsayımıyla ikili arama yapılmaz. Destek aralığı: ' + `${num(m.support.loan_min)}-${num(m.support.loan_max)} $ tutar, ${num(m.support.inc_min)}-${num(m.support.inc_max)} $ gelir, kredi/gelir ≤ ${dec(m.support.lti_max,2)}.`),
  P(`Örnek başvuruda talep ${num(ex.app.loan_amnt)} $ (risk ${pct(ex.pd)}). %25 eşiğiyle önerilen en yüksek tutar ${num(ex.opt['0.25'].best.loan_amnt)} $, %15 eşiğiyle ${num(ex.opt['0.15'].best.loan_amnt)} $ olmuştur (${ex.opt['0.25'].tried} tutar denenmiştir). Eşik politikası öneriyi değiştirir; bu nedenle ekranda varsayımlar gösterilir.`),
  P(`Taksit anüite formülüyle hesaplanır. %11 yıllık faiz ve 36 ay varsayımıyla talebin aylık taksiti ${num(ex.plan.monthly)} $, toplam faizi ${num(ex.plan.interest)} $; önerinin taksiti ${num(ex.offer_plan.monthly)} $, toplam faizi ${num(ex.offer_plan.interest)} $ olur. Vergi, sigorta ve dosya masrafı dahil değildir. Vade ve faiz risk tahminini etkilemez.`),
  ...FIG('diagrams/7_optimizasyon.png', 'Şekil: Optimizasyon algoritması', 560),
  H1('12. Risk Haritası, Risk Puanı ve Monte Carlo'),
  P('Risk sınıfları inceleme eşiğinden bağımsızdır: düşük < %10 (genel temerrüt oranının yaklaşık yarısı), orta %10-30, yüksek ≥ %30 (genel oranın yaklaşık 1,4 katı). Bu sınırlar bir tasarım kararıdır.'),
  P('Puan = 600 + (50 / ln 2) × ln( ((1 − p) / p) / 4 ), 300-850 aralığına kırpılır. Findeks veya banka notu değildir.', { b: true }),
  P('Monte Carlo: EL = PD × LGD × EAD. 1.000 test kredisi, LGD = %45 (varsayım), 10.000 simülasyon, seed 42. Bağımlılık tek faktörlü Gauss kopulasıyla modellenir; ρ kalibre edilmemiştir.'),
  ...T([['Senaryo', 'Beklenen zarar ($)', '%95 ($)', '%99 ($)'], ['Bağımsız (ρ=0)', num(F.mc['rho0.0'].mean), num(F.mc['rho0.0'].p95), num(F.mc['rho0.0'].p99)], ...Object.entries(F.mc_stress).map(([k, v]) => [k + ', ρ=0,10', num(v.mean), num(v.p95), num(v.p99)])]),
  P('Beklenen zarar korelasyondan etkilenmez, kuyruk kayıpları ise belirgin biçimde büyür. Bağımsızlık varsayımı riski olduğundan küçük gösterir.'),
  H1('13. Uygulama ve Test'),
  P('Arayüz Streamlit ile geliştirilmiştir ve dört menüden oluşur: Özet, Başvuru Analizi (solda form, sağda sonuç), Senaryolar (ne olursa, en yüksek tutar, risk haritası, portföy) ve Model ve Rapor. Sonuçta önce temerrüt olasılığı, eşiğe göre durum ve riski artıran üç neden gösterilir; teknik ayrıntılar Teknik detay sekmesindedir. Açık ve koyu tema ile telefon ekranı desteklenir. Gradio hızlı model demosuna uygundur ancak çok sayfalı kurumsal düzen için daha sınırlıdır; React + FastAPI en yüksek tasarım özgürlüğünü verir fakat dört kişilik dönem projesi için iki ayrı kod tabanı gereksiz karmaşıklık getirir.'),
  P('64 otomatik test çalıştırılmış ve tamamı geçmiştir: eksik/geçersiz girdi, temizlik adımları, yapay eşik uyarısı, sızıntı, monotonluk, oran güncelleme, eşik, maksimum tutar, uygun tutar yok, kaydet-yükle, SHAP tutarlılığı, Monte Carlo, raporlar, performans ve arayüz testleri (dört menü ve altındaki bölümler). Testler sırasında SHAP açıklamasının erken durdurmadan sonraki ağaçları da kullandığı bir hata bulunmuş ve düzeltilmiştir.'),
  ...['01_dashboard', '03_risk', '04_whatif', '05_optimizasyon', '06_harita'].flatMap(n => [IMG(`screenshots/${n}.png`, 580, 390), P('Ekran görüntüsü: ' + n.slice(3), { i: true, s: 18 })]),
  H1('14. Etik Değerlendirme'),
  ...B(['İnsan denetimi: sistem onay/ret vermez.', 'Yaş modele girmektedir. Birçok ülkede yaşın kredi kararında kullanımı sınırlıdır; gerçek kullanımda hukuki inceleme gerekir. Yaş çıkarılsa ROC-AUC neredeyse değişmez, bu yüzden kolayca kaldırılabilir.', 'Cinsiyet gibi bilgiler veride olmadığı için modelin adil olduğu söylenemez; konut durumu dolaylı vekil olabilir.', 'Uygulama kimlik numarası istemez; isteğe bağlı ad alanı modele verilmez ve kaydedilmez.', 'Açıklamalar müşteriye kesin neden olarak sunulmamalıdır.', 'Türkiye\'de gerçek kullanım için KVKK uyumu, düzenleyici onay, yerel veriyle yeniden eğitim ve izleme gerekir.']),
  P('Yaş gruplarında %25 eşiğinin sonuçları (test):', { b: true }),
  ...T([['Yaş', 'Kayıt', 'Gerçek temerrüt', 'Ortalama tahmin', 'Yanlış alarm', 'Recall'], ...m.age_groups.map(r => [r.grup, num(r.n), pct(r.temerrut), pct(r.ortalama_pd), pct(r.yanlis_alarm), pct(r.recall)])]),
  P('Yanlış alarm oranları birbirine yakındır; recall 36 yaş ve üstünde daha düşüktür. Bu grup küçük olduğu için fark dikkatle yorumlanmalıdır.'),
  H1('15. Sınırlılıklar'),
  ...B(['Verinin kaynağı, ülkesi, dönemi ve para birimi belgelenmemiştir; sonuçlar Türkiye\'deki başvurulara genellenemez.', `Veride yapay eşikler vardır. Bu kayıtlar hariç tutulduğunda ROC-AUC ${dec(A.test_haric.roc_auc)} olur.`, 'Vade ve tarih yoktur: vadenin riske etkisi ölçülemez, zaman bazlı test yapılamaz.', 'Reddedilen başvuruların veride olup olmadığı bilinmemektedir (olası seçim yanlılığı).', 'Kalibrasyon eğrisi köşegene yakındır, ancak %25-50 aralığında model riski bir miktar yüksek tahmin eder.', 'Kalibrasyon ve eşik taraması aynı doğrulama setinde yapılmıştır; test sonuçları ayrıca raporlanmıştır.', 'LGD ve korelasyon varsayımdır. Makroekonomik değişken yoktur.', 'What-If nedensel tahmin değildir: "gelir artsa model ne derdi" sorusunu yanıtlar.']),
  H1('16. Güçlü Yönler'),
  ...B(['Sızıntının ve verideki yapay eşiklerin etkisi ölçülüp açıkça raporlanmıştır.', 'Olasılıklar kalibre edilmiş, eşik maliyetle ilişkilendirilmiştir.', 'Açıklama, simülasyon ve optimizasyon aynı modeli kullanır.', 'Eğitim tek komutla yeniden üretilebilir ve testlidir.']),
  H1('17. Sonuç ve Gelecek Çalışmalar'),
  P('Sistem, bir temerrüt modelini açıklanabilir ve sorgulanabilir bir karar desteğine dönüştürmektedir. Gelecekte: yerel ve güncel veri, reddedilen başvurular için reject inference, zaman içinde model izleme (PSI), adalet analizi, LGD modeli, faiz etkisini içeren nedensel fiyatlama analizi ve kimlik doğrulamalı çok kullanıcılı sürüm ele alınabilir.'),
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

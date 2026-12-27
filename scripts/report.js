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
const m = F.meta, ex = F.example, names = ['Lojistik Regresyon', 'XGBoost', 'LightGBM', 'XGBoost (kısıtsız)'];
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
  P(`Bu çalışmada, kredi başvurusunun temerrüt olasılığını tahmin eden, tahmini açıklayan ve alternatif kredi koşullarını araştıran bir karar destek prototipi geliştirilmiştir. ${num(m.n_clean)} LendingClub kredisinden oluşan veriyle Lojistik Regresyon, XGBoost ve LightGBM eğitilmiştir. Başvuru anında bilinemeyen değişkenler (faiz, risk notu, taksit) dışarıda bırakılmıştır. Ana model XGBoost, hiç görülmemiş test setinde ${dec(xg.roc_auc)} ROC-AUC, ${dec(xg.pr_auc)} PR-AUC ve ${dec(xg.brier)} Brier skoru elde etmiştir. Bu ayırma gücü orta düzeydedir; sistem otomatik onay veya ret vermez, nihai karar banka çalışanınındır.`),
  H1('1. Giriş ve Amaç'),
  P('Kredi değerlendirmesinde yalnızca "riskli / risksiz" etiketi karar vericiye yeterli bilgi vermez. Bu proje dört soruya yanıt arar: (1) Temerrüt olasılığı nedir? (2) Tahmini hangi faktörler etkiliyor? (3) Tutar, vade veya gelir değişirse risk nasıl değişir? (4) Bankanın risk eşiğini aşmayan en yüksek tutar nedir?'),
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
  P(`Kullanılan dosya lending_club_loan_two.csv, ${num(m.n_raw)} satır ve 27 sütundur. Kaggle'a erişilemediği için GitHub'daki herkese açık üçüncü taraf bir kopya (GauravAero/Lending-Club-Project) kullanılmıştır. Satır ve sütun sayısı beklenen sürümle eşleşir; ancak özgün Kaggle dosyasıyla bayt düzeyinde karşılaştırma yapılamamıştır. Dosyanın SHA-256 özeti: ${m.sha256}`),
  ...T(csv('veri_seti_karsilastirma.csv'), [2000, 2500, 2400, 2126]),
  H2('3.2 Credit Risk Dataset\'te kiracı sorunu'),
  P(`Bu veri setinde kiracı olup kredi/gelir oranı 0,31 ve üzerinde olan ${num(F.renter.n_high)} kaydın ${pct(F.renter.rate_high,0)} kadarı temerrüttür; 0,31 altındaki kiracılarda oran ${pct(F.renter.rate_low)}, kiracı olmayanlarda aynı yüksek oran bölgesinde ${pct(F.renter.owners_high)}. Bu kadar keskin bir sınır gerçek davranıştan çok yapay üretim kuralına işaret eder. Model bu kuralı ezberleyip sahte başarı gösterir; veri seti bu nedenle tercih edilmemiştir.`),
  H2('3.3 Veri sözlüğü ve değişken kararları'),
  ...T([['Sütun', 'Türkçe', 'Anlam', 'Tip', 'Eksik %', 'Kullanım'], ...csv('veri_sozlugu.csv').slice(1).map(r => r.slice(0, 6))], [1800, 1500, 2100, 1100, 900, 1626]),
  P('Çıkarılan değişkenlerin gerekçeleri:', { b: true }),
  ...B(csv('veri_sozlugu.csv').slice(1).filter(r => r[5].startsWith('Çıkarıldı')).map(r => `${r[0]}: ${r[6]}`)),
  H2('3.4 Hedef değişken'),
  P(`Fully Paid = 0, Charged Off = 1. Bu alt kümede başka durum yoktur. Başka bir sürümde "Current" veya "Late" gibi sonuçlanmamış durumlar görülürse bu kayıtlar eğitim dışı bırakılır; başarılı ödeme sayılmaz. Temizlikten sonra ${num(m.n_clean)} kayıt kalmıştır (geliri sıfır olan kayıtlar çıkarılmıştır). Temerrüt oranı ${pct(m.base_rate)}.`),
  H2('3.5 Veri sızıntısı bulgusu: adres'),
  P('address sütunundaki posta kodlarının bazılarında temerrüt oranı tam %100, bazılarında %0\'dır. Bu gerçek hayatta beklenmez ve veri hazırlanırken oluşmuş yapay bir sızıntıya işaret eder. Bu sütun kullanılsaydı başarı ciddi biçimde şişerdi. Ayrıca konum, ayrımcılık vekili olabilir.'),
  ...T([['Posta kodu', 'Kayıt', 'Temerrüt oranı'], ...csv('posta_kodu_sizintisi.csv').slice(1).map(r => [r[0], num(+r[1]), pct(+r[2])])]),
  H1('4. Ön İşleme ve Özellik Mühendisliği'),
  ...B([`Tabakalı ayrım: eğitim ${num(m.n_train)}, doğrulama ${num(m.n_valid)}, test ${num(m.n_test)}.`,
    'DTI < 0 veya > 100 ve kredi kullanım oranı > %150 mantıksız sayılıp eksik yapılmıştır.',
    'Medyan doldurma ve %99,5 kırpma sınırları yalnızca eğitim verisinden öğrenilmiştir.',
    'Kategorik değişkenler one-hot; ilk kategori referanstır.',
    'Türetilen özellikler: kredi/gelir, yıllık anapara yükü / gelir (faiz içermez), döner bakiye / gelir, açık hesap oranı, kredi geçmişi (yıl).',
    'Tekrarlanan satır bulunmamıştır.',
    'Sınıf dengesizliği için yeniden örnekleme veya sınıf ağırlığı kullanılmamıştır; bunlar olasılıkları bozar. Dengesizlik eşik seçimiyle yönetilmiştir.']),
  H1('5. Keşifsel Veri Analizi'),
  ...notes.filter(n => +n.file.slice(0, 2) <= 14).flatMap(n => [H2(n.title), IMG('figures/' + n.file, 560, 400), P(n.comment)]),
  H1('6. Modeller'),
  H2('6.1 Lojistik Regresyon'),
  P('Doğrusal bir skor hesaplanır ve sigmoid fonksiyonuyla 0-1 aralığına çevrilir:'),
  P('z = β₀ + β₁x₁ + … + βₙxₙ          P(Default) = 1 / (1 + e^(−z))', { a: 'center', b: true }),
  P('Katsayılar standartlaştırılmış özellikler içindir: β > 0 riski artırır, e^β bir standart sapmalık artışta odds çarpanıdır. Birbiriyle ilişkili özelliklerde (tutar, oranlar, bakiye) tek tek katsayı işaretleri yanıltıcı olabilir.'),
  ...T([['Özellik', 'β (standart)', 'Odds çarpanı'], ...F.lr_coef.map(r => [r.feature, dec(r.beta_std), dec(r.odds_ratio_1sd)])]),
  H2('6.2 Gerçek örnek: olasılık nasıl hesaplandı?'),
  P(`Test setindeki bir başvuru: ${num(ex.app.loan_amnt)} $, ${ex.app.term} ay, yıllık gelir ${num(ex.app.annual_inc)} $. Lojistik regresyon: β₀ = ${dec(m.lr_intercept,4)}, z = ${dec(ex.lr_z,4)}, ham olasılık 1/(1+e^(−z)) = ${pct(ex.lr_raw,2)}, kalibrasyondan sonra ${pct(ex.lr_pd,2)}. Aynı başvuruda XGBoost ${pct(ex.pd,2)} tahmin eder; risk puanı ${ex.score}, sınıf ${ex.cls}.`),
  H2('6.3 XGBoost ve LightGBM'),
  P(`XGBoost, her biri öncekilerin hatasını düzelten karar ağaçları ekler; doğrusal olmayan ilişkileri ve etkileşimleri öğrenir. 14 rastgele hiperparametre denemesi eğitim içinden ayrılan bir dilimde log-loss ile karşılaştırılmıştır. Seçilen: derinlik ${m.best_params.max_depth}, öğrenme oranı ${m.best_params.learning_rate}, min_child_weight ${m.best_params.min_child_weight}, subsample ${m.best_params.subsample}, colsample ${m.best_params.colsample_bytree}, lambda ${m.best_params.reg_lambda}, ${m.trees} ağaç (erken durdurma). LightGBM üçüncü karşılaştırma modelidir.`),
  P('Monotonluk kısıtı: tutar, kredi/gelir, anapara yükü, DTI ve bakiye/gelir artarken risk azalamaz; gelir artarken artamaz. Amaç What-If sonuçlarının ekonomik olarak tutarlı olmasıdır. Kısıtın bedeli aşağıdaki tabloda kısıtsız modelle karşılaştırılarak görülür. Vadeye kısıt konmamıştır.'),
  H1('7. Sonuçlar'),
  P('Test seti, eşik %16,67:', { b: true }),
  ...T([['Model', 'Accuracy', 'Precision', 'Recall', 'F1', 'ROC-AUC', 'PR-AUC', 'Brier', 'Maliyet'], ...names.map(n => { const r = test[n]; return [n, dec(r.accuracy), dec(r.precision), dec(r.recall), dec(r.f1), dec(r.roc_auc), dec(r.pr_auc), dec(r.brier, 4), num(r.cost)]; })], [2106, 865, 865, 865, 865, 865, 865, 865, 865]),
  P(`Yorum: XGBoost lojistik regresyondan ROC-AUC'de ${dec(xg.roc_auc - lr.roc_auc)} daha iyidir; fark gerçek ama küçüktür. %16,67 eşiğinde temerrütlerin ${pct(xg.recall)} kadarı yakalanır, fakat başvuruların ${pct(xg.flagged / m.n_test)} kadarı incelemeye gider ve bunların yalnızca ${pct(xg.precision)} kadarı gerçekten temerrüttür. 0,50 eşiğinde accuracy ${pct(F.test05.find(r=>r.model==='XGBoost').accuracy)} olur ama recall ${pct(F.test05.find(r=>r.model==='XGBoost').recall)} değerine düşer.`),
  ...notes.filter(n => +n.file.slice(0, 2) >= 15).flatMap(n => [H2(n.title), IMG('figures/' + n.file, 560, 420), P(n.comment)]),
  H2('7.1 Sızıntı ve zaman dayanıklılığı deneyleri'),
  ...T([['Deney (XGBoost)', 'Test ROC-AUC'], ...Object.entries(m.ablation).map(([k, v]) => [k, dec(v, 4)])], [6500, 2526]),
  P('Zaman bazlı testte skorun bir miktar düşmesi, gerçek kullanımda performansın rastgele ayrımdaki kadar iyi olmayabileceğini gösterir. 2015-2016 kredilerinin bir kısmı veri alındığında sonuçlanmadığı için son yıllarda seçim yanlılığı vardır.'),
  H1('8. Maliyet Tabanlı Risk Eşiği'),
  P('Kalibre bir olasılık p için, incelemeye yönlendirmek p × C_FN > (1 − p) × C_FP olduğunda daha ucuzdur. Buradan:'),
  P('Eşik = C_FP / (C_FP + C_FN) = 1 / (1 + 5) = 0,1667', { a: 'center', b: true }),
  P(`5:1 oranı akademik bir varsayımdır, gerçek bir bankanın maliyeti değildir. Doğrulama verisinde en düşük maliyet ${pct(F['best_doğrulama'][0],0)} eşiğinde bulunmuştur; bu, teorik değere çok yakındır.`),
  ...T([['Eşik', 'Senaryo', 'İncelemeye giden', 'Yakalanan temerrüt', 'Kaçan', 'Yanlış alarm', 'Maliyet'], ...F.thresholds.map(t => [pct(t.t, 2), t.label, num(t.flagged), num(t.tp), num(t.fn), num(t.fp), num(t.cost)])], [900, 2226, 1300, 1300, 1000, 1150, 1150]),
  H1('9. Açıklanabilirlik (SHAP)'),
  P('TreeSHAP her özelliğin log-odds cinsinden katkısını verir; taban değer ile katkıların toplamı sigmoidden geçirilince model olasılığı elde edilir (testle doğrulanmıştır). Örnek başvuru için:'),
  ...B(ex.factors),
  P('Bu katkılar modelin davranışını anlatır; nedensellik kanıtı değildir ve yüzde puan olarak okunmamalıdır.'),
  H1('10. What-If Simülasyonu'),
  P('Model yeniden eğitilmez. Gelir değiştiğinde mevcut aylık borç sabit kabul edilir: yeni DTI = eski DTI × eski gelir / yeni gelir. Risk farkı yüzde puan olarak verilir.'),
  ...T([['Senaryo', 'PD'], ['Mevcut başvuru', pct(ex.pd, 2)], ...Object.entries(ex.income).map(([k, v]) => ['Gelir ' + k, pct(v, 2)]), [`Vade ${ex.app.term === 36 ? 60 : 36} ay`, pct(ex.term60, 2)]], [6000, 3026]),
  ...FIG('diagrams/6_whatif.png', 'Şekil: What-If algoritması', 480),
  H1('11. Kredi Optimizasyonu'),
  P('Tüm tutar × vade kombinasyonları denenir; monotonluk varsayımıyla ikili arama yapılmaz. Destek aralığı: ' + `${num(m.support.loan_min)}-${num(m.support.loan_max)} $ tutar, ${num(m.support.inc_min)}-${num(m.support.inc_max)} $ gelir, kredi/gelir ≤ ${dec(m.support.lti_max,2)}.`),
  P(`Örnek başvuruda %16,67 eşiğiyle önerilen maksimum ${num(ex.opt['0.16666666666666666'].best.loan_amnt)} $, %30 eşiğiyle ${num(ex.opt['0.3'].best.loan_amnt)} $ olmuştur (${ex.opt['0.3'].tried} senaryo). Eşik seçimi öneriyi çok güçlü biçimde değiştirir; bu nedenle ekranda her zaman varsayımlar gösterilir.`),
  ...FIG('diagrams/7_optimizasyon.png', 'Şekil: Optimizasyon algoritması', 560),
  H1('12. Risk Haritası, Risk Puanı ve Monte Carlo'),
  P('Risk sınıfları inceleme eşiğinden bağımsızdır: düşük < %10 (portföy ortalamasının yaklaşık yarısı), orta %10-30, yüksek ≥ %30 (ortalamanın yaklaşık 1,5 katı). Bu sınırlar bir tasarım kararıdır.'),
  P('Puan = 600 + (50 / ln 2) × ln( ((1 − p) / p) / 4 ), 300-850 aralığına kırpılır. Findeks veya banka notu değildir.', { b: true }),
  P('Monte Carlo: EL = PD × LGD × EAD. 1.000 test kredisi, LGD = %45 (varsayım), 10.000 simülasyon, seed 42. Bağımlılık tek faktörlü Gauss kopulasıyla modellenir; ρ kalibre edilmemiştir.'),
  ...T([['Senaryo', 'Beklenen zarar ($)', '%95 ($)', '%99 ($)'], ['Bağımsız (ρ=0)', num(F.mc['rho0.0'].mean), num(F.mc['rho0.0'].p95), num(F.mc['rho0.0'].p99)], ...Object.entries(F.mc_stress).map(([k, v]) => [k + ', ρ=0,10', num(v.mean), num(v.p95), num(v.p99)])]),
  P('Beklenen zarar korelasyondan etkilenmez, kuyruk kayıpları ise belirgin biçimde büyür. Bağımsızlık varsayımı riski olduğundan küçük gösterir.'),
  H1('13. Uygulama ve Test'),
  P('Arayüz Streamlit ile geliştirilmiştir ve dört menüden oluşur: Özet, Başvuru Analizi (solda form, sağda sonuç), Senaryolar (ne olursa, en yüksek tutar, risk haritası, portföy) ve Model ve Rapor. Sonuçta önce temerrüt olasılığı, eşiğe göre durum ve riski artıran üç neden gösterilir; teknik ayrıntılar Teknik detay sekmesindedir. Açık ve koyu tema ile telefon ekranı desteklenir. Gradio hızlı model demosuna uygundur ancak çok sayfalı kurumsal düzen için daha sınırlıdır; React + FastAPI en yüksek tasarım özgürlüğünü verir fakat dört kişilik dönem projesi için iki ayrı kod tabanı gereksiz karmaşıklık getirir.'),
  P('53 otomatik test çalıştırılmış ve tamamı geçmiştir: eksik/geçersiz girdi, sıfır ve negatif gelir, sızıntı, oran güncelleme, eşik, maksimum tutar, uygun tutar yok, kaydet-yükle, SHAP tutarlılığı, Monte Carlo, raporlar, performans ve arayüz testleri (dört menü ve altındaki bölümler). Testler sırasında SHAP açıklamasının erken durdurmadan sonraki ağaçları da kullandığı bir hata bulunmuş ve düzeltilmiştir.'),
  ...['01_dashboard', '03_risk', '04_whatif', '05_optimizasyon', '06_harita'].flatMap(n => [IMG(`screenshots/${n}.png`, 580, 390), P('Ekran görüntüsü: ' + n.slice(3), { i: true, s: 18 })]),
  H1('14. Etik Değerlendirme'),
  ...B(['İnsan denetimi: sistem onay/ret vermez.', 'Veride yaş ve cinsiyet yoktur; bu yüzden adalet denetimi yapılamaz. Bu, modelin adil olduğu anlamına gelmez: konut durumu ve kredi amacı dolaylı vekil olabilir.', 'Adres çıkarılmıştır. Uygulama ad, kimlik numarası gibi bilgi istemez.', 'Açıklamalar müşteriye kesin neden olarak sunulmamalıdır.', 'Türkiye\'de gerçek kullanım için KVKK uyumu, düzenleyici onay, yerel veriyle yeniden eğitim ve izleme gerekir.']),
  H1('15. Sınırlılıklar'),
  ...B(['Veri ABD\'deki LendingClub platformunda onaylanmış kredileri temsil eder. Reddedilen başvurular yoktur (seçim yanlılığı) ve sonuçlar Türkiye\'deki tüm kredi başvurularına genellenemez.', `Ayırma gücü orta düzeydedir (ROC-AUC ${dec(xg.roc_auc,2)}).`, 'Veri üçüncü taraf bir alt kümedir; adres alanındaki yapaylık, veri hazırlığı konusunda dikkat gerektirir.', 'Kalibrasyon ve eşik taraması aynı doğrulama setinde yapılmıştır; test sonuçları ayrıca raporlanmıştır.', 'LGD ve korelasyon varsayımdır. Makroekonomik değişken yoktur.', 'What-If nedensel tahmin değildir: "gelir artsa model ne derdi" sorusunu yanıtlar.']),
  H1('16. Güçlü Yönler'),
  ...B(['Sızıntı açıkça ele alınmış ve etkisi ölçülmüştür.', 'Olasılıklar kalibre edilmiş, eşik maliyetle ilişkilendirilmiştir.', 'Açıklama, simülasyon ve optimizasyon aynı modeli kullanır.', 'Eğitim tek komutla yeniden üretilebilir ve testlidir.']),
  H1('17. Sonuç ve Gelecek Çalışmalar'),
  P('Sistem, orta düzeyde ayırma gücüne sahip bir modeli açıklanabilir ve sorgulanabilir bir karar desteğine dönüştürmektedir. Gelecekte: yerel ve güncel veri, reddedilen başvurular için reject inference, zaman içinde model izleme (PSI), adalet analizi, LGD modeli, faiz etkisini içeren nedensel fiyatlama analizi ve kimlik doğrulamalı çok kullanıcılı sürüm ele alınabilir.'),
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

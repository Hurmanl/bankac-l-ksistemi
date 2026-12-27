// Sunum (PowerPoint). Çalıştırma: node scripts/deck.js [applyTheme.js yolu]
const fs = require('fs'), path = require('path'), pptxgen = require('pptxgenjs');
const ROOT = path.join(__dirname, '..'), R = path.join(ROOT, 'reports');
const F = JSON.parse(fs.readFileSync(path.join(R, 'facts.json')));
const THEME = { name: 'KrediRisk', headFontFace: 'Calibri', bodyFontFace: 'Calibri', colors: { dk1: '0F172A', lt1: 'FFFFFF', dk2: '1E293B', lt2: 'F8FAFC',
  accent1: '2563EB', accent2: '10B981', accent3: 'F59E0B', accent4: 'EF4444', accent5: '64748B', accent6: '93C5FD', hlink: '2563EB', folHlink: '1E293B' } };
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE'; pres.theme = { headFontFace: 'Calibri', bodyFontFace: 'Calibri' };
const C = pres.SchemeColor;
const num = x => Math.round(x).toLocaleString('tr-TR'), pct = (x, n = 1) => '%' + (x * 100).toFixed(n).replace('.', ','), dec = (x, n = 3) => x.toFixed(n).replace('.', ',');
const title = color => ({ placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontSize: 36, bold: true, color, align: 'left', margin: 0 }, text: '' } });
pres.defineSlideMaster({ title: 'KAPAK', background: { color: THEME.colors.dk1 }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: 0.9, y: 2.2, w: 11.5, h: 1.2, fontSize: 54, bold: true, color: C.background1, align: 'left', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: 0.9, y: 3.6, w: 11.5, h: 2.2, fontSize: 20, color: C.accent6, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
pres.defineSlideMaster({ title: 'ICERIK', background: { color: THEME.colors.lt2 }, objects: [title(C.text1)], slideNumber: { x: 12.4, y: 7.0, fontSize: 11, color: THEME.colors.accent5 } });
const who = ['1. kişi', '2. kişi', '3. kişi', '4. kişi'];
let section;
const sec = t => { pres.addSection({ title: t }); section = t; };
const slide = (t, note) => { const s = pres.addSlide({ masterName: 'ICERIK', sectionTitle: section }); s.addText(t, { placeholder: 'title' }); s.addNotes(note); return s; };
const text = (s, items, x, y, w, h, size = 18) => s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 18 }, breakLine: i < items.length - 1 } })), { x, y, w, h, fontSize: size, color: C.text1, valign: 'top', paraSpaceAfter: 12, isTextBox: true, margin: 0 });
const card = (s, x, y, w, h, big, small, color = C.accent1) => {
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: C.background1 }, line: { color: THEME.colors.accent6, width: 0.75 }, rectRadius: 0.1, objectName: 'kart' });
  s.addText(big, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: h * 0.55, fontSize: 32, bold: true, color, align: 'center', isTextBox: true, margin: 0, objectName: 'deger' });
  s.addText(small, { x: x + 0.15, y: y + h * 0.62, w: w - 0.3, h: h * 0.34, fontSize: 14, color: C.text2, align: 'center', valign: 'top', isTextBox: true, margin: 0, objectName: 'aciklama' });
};
const img = (s, rel, x, y, w, h) => { const b = fs.readFileSync(path.join(R, rel)); const W = b.readUInt32BE(16), H = b.readUInt32BE(20), k = Math.min(w / W, h / H);
  s.addImage({ path: path.join(R, rel), x: x + (w - W * k) / 2, y: y + (h - H * k) / 2, w: W * k, h: H * k, altText: rel }); };
const table = (s, rows, y, colW, size = 14, x = 0.6) => s.addTable(rows.map((r, i) => r.map(c => ({ text: String(c), options: i === 0 ? { bold: true, color: C.background1, fill: { color: C.text1 } } : { color: C.text1, fill: { color: C.background1 } } }))),
  { x, y, w: colW.reduce((a, b) => a + b, 0), colW, fontSize: size, border: { pt: 0.5, color: 'CBD5E1' }, rowH: 0.38, valign: 'middle' });
const m = F.meta, A = m.artifacts, ex = F.example, T = Object.fromEntries(F.test.map(r => [r.model, r])), xg = T['XGBoost'];

sec('Giriş');
let k = pres.addSlide({ masterName: 'KAPAK', sectionTitle: section });
k.addText('Kredi Riski Tahminleme', { placeholder: 'title' });
k.addText('Makine öğrenmesi destekli kredi riski, What-If simülasyonu ve kredi optimizasyonu karar destek sistemi\nDokuz Eylül Üniversitesi · Yönetim Bilişim Sistemleri\n[Ekip üyeleri] · [Danışman]', { placeholder: 'body' });
k.addNotes(who[0]);
let s = slide('Sorun: "riskli" demek yetmiyor', who[0]);
[['Ne kadar riskli?', 'Temerrüt olasılığı'], ['Neden?', 'Faktör açıklaması'], ['Ne değişirse?', 'Tutar ve gelir senaryoları'], ['Ne kadar verilebilir?', 'Eşiğe uygun en yüksek tutar']].forEach((c, i) => card(s, 0.6 + i * 3.1, 2.2, 2.8, 2.2, i + 1 + '', c[0] + '\n' + c[1]));
s.addText('Sistem onay veya ret vermez. Nihai kararı banka çalışanı verir.', { x: 0.6, y: 5.3, w: 12.1, h: 0.5, fontSize: 20, italic: true, color: C.text2, isTextBox: true, margin: 0 });
s = slide('Üç aktör, on iki adımlık akış', who[0]);
img(s, 'diagrams/1_is_akisi.png', 7.3, 1.25, 5.4, 6);
text(s, ['Banka çalışanı: girer, inceler, karar verir', 'Karar destek sistemi: doğrular, hesaplar, senaryo üretir', 'ML modeli: temerrüt olasılığını tahmin eder', 'Her senaryoda aynı model, yeni girdiler', 'Model yeniden eğitilmez'], 0.6, 1.6, 6.2, 5);
sec('Veri');
s = slide('Veri: 32 bin kredi kaydı, 12 sütun', who[0]);
card(s, 0.6, 1.6, 3.8, 1.8, num(m.n_clean), 'temizlikten sonra kayıt'); card(s, 4.75, 1.6, 3.8, 1.8, pct(m.base_rate), 'temerrüt', C.accent4); card(s, 8.9, 1.6, 3.8, 1.8, '8', 'başvuruda sorulan bilgi', C.accent2);
text(s, ['Credit Risk Dataset (Kaggle)', `${num(m.n_raw)} ham kayıttan tekrarlar ve hatalı yaş / çalışma süreleri silindi`, 'Ayrım: %70 eğitim, %15 doğrulama, %15 test', 'Vade ve tarih yok; kaynağı ayrıntılı belgelenmemiş'], 0.6, 3.9, 12.1, 3);
s = slide('Neden bu veri seti?', who[0]);
table(s, [['Kriter', 'Credit Risk Dataset', 'LendingClub', 'German Credit'], ['Kayıt', '32.581', '396.030', '1.000'], ['Gelir / yaş', 'Var / Var', 'Var / Yok', 'Yok / Var'], ['Vade', 'Yok', '36 / 60 ay', 'Var'], ['What-If uygunluğu', 'Tutar ve gelir', 'Tutar, gelir, vade', 'Düşük'], ['Temel risk', 'Yapay eşikler', 'Sızıntılı sütunlar', 'Çok küçük, eski']], 1.6, [3, 3.1, 3.1, 2.9], 16);
s.addText('Kısa form ve gelir-tutar senaryolarına uygunluk için seçtik. Zayıf yanını gizlemedik: yapay eşikleri bulduk ve etkisini ölçtük.', { x: 0.6, y: 4.7, w: 12.1, h: 0.9, fontSize: 18, color: C.accent1, bold: true, isTextBox: true, margin: 0 });
s = slide('Veri sızıntısı: başvuru anında ne biliyoruz?', who[0]);
table(s, [['Çıkarılan', 'Gerekçe'], ['Faiz oranı', 'Kredi verenin risk değerlendirmesinden sonra belirlenir'], ['Kredi notu (A-G)', 'Kredi verenin risk notu; cevabın bir kısmını taşır'], ['Hazır kredi/gelir oranı', 'Yuvarlanmış; tutar ve gelirden yeniden hesaplandı']], 1.6, [3.8, 8.3], 16);
s.addText(`Faiz ve not eklenseydi ROC-AUC ${dec(m.ablation['Ana model'])} yerine ${dec(m.ablation['+ faiz ve kredi notu (SIZINTILI, kullanılmadı)'])} görünecekti: sahte başarı.`, { x: 0.6, y: 4.3, w: 12.1, h: 0.6, fontSize: 18, bold: true, color: C.accent4, isTextBox: true, margin: 0 });
s = slide('Gelire göre yük arttıkça risk artıyor', who[0]);
img(s, 'figures/07_kredi_gelir.png', 0.6, 1.4, 8.3, 5.3); text(s, ['Kredi/gelir oranı dilimleri arttıkça temerrüt oranı yükseliyor', 'What-If analizinin temel mekanizması', 'İlişki nedensellik kanıtı değildir'], 9.3, 2, 3.4, 4, 16);
s = slide('Veride yapay eşikler bulduk', who[0]);
img(s, 'figures/08_yapay_esik.png', 0.6, 1.4, 7.6, 4.2);
text(s, A.rules.map(r => `${r.ad}: ${num(r.n)} kayıt, temerrüt ${pct(r.temerrut, 0)}`), 8.6, 1.6, 4.1, 3.9, 16);
s.addText(`Bu gruplar kayıtların ${pct(A.toplam_n / m.n_clean, 0)} kadarı, temerrütlerin ${pct(A.temerrut_payi, 0)} kadarı. Çıkarılınca ROC-AUC ${dec(A.test_hepsi.roc_auc)} yerine ${dec(A.test_haric.roc_auc)}.`, { x: 0.6, y: 5.9, w: 12.1, h: 0.8, fontSize: 18, bold: true, color: C.accent4, isTextBox: true, margin: 0 });
sec('Model');
s = slide('Lojistik regresyon: açıklanabilir temel', who[1]);
s.addText('z = β₀ + β₁x₁ + … + βₙxₙ\nP(temerrüt) = 1 / (1 + e^(−z))', { x: 0.6, y: 1.7, w: 6, h: 1.4, fontSize: 24, color: C.accent1, bold: true, isTextBox: true, margin: 0 });
text(s, ['Gerçek test başvurusu', `β₀ = ${dec(m.lr_intercept, 4)}, z = ${dec(ex.lr_z, 4)}`, `Ham olasılık ${pct(ex.lr_raw, 2)}`, `Kalibre olasılık ${pct(ex.lr_pd, 2)}`], 0.6, 3.5, 6, 3.2);
table(s, [['Özellik', 'β', 'Odds çarpanı'], ...F.lr_coef.slice(0, 6).map(r => [r.feature, dec(r.beta_std, 2), dec(r.odds_ratio_1sd, 2)])], 1.7, [3, 1.2, 1.6], 14, 6.9);
s = slide('XGBoost: etkileşimleri öğrenen ana model', who[1]);
text(s, [`${m.trees} ağaç, derinlik ${m.best_params.max_depth}, öğrenme oranı ${m.best_params.learning_rate}`, '14 hiperparametre denemesi, erken durdurma', `Monotonluk kısıtı: tutar artınca risk azalamaz, gelir artınca artamaz (bedeli ${dec(T['XGBoost (kısıtsız)'].roc_auc - xg.roc_auc, 2)} ROC-AUC)`, 'Platt kalibrasyonu', 'LightGBM üçüncü karşılaştırma modeli'], 0.6, 1.6, 6.2, 5);
img(s, 'diagrams/5_ml_sureci.png', 7.3, 1.25, 5.4, 6);
s = slide('Test sonuçları: skor iyi, bir kısmı yapay', who[1]);
s.addChart(pres.ChartType.bar, ['roc_auc', 'pr_auc'].map(key => ({ name: key === 'roc_auc' ? 'ROC-AUC' : 'PR-AUC', labels: ['Lojistik Reg.', 'XGBoost', 'LightGBM'], values: ['Lojistik Regresyon', 'XGBoost', 'LightGBM'].map(n => +T[n][key].toFixed(3)) })),
  { x: 0.6, y: 1.4, w: 7.6, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent1, THEME.colors.accent2], showValue: true, dataLabelFormatCode: '0.000', dataLabelPosition: 'outEnd', dataLabelFontSize: 12, valAxisMinVal: 0, valAxisMaxVal: 1, showLegend: true, legendPos: 'b', valGridLine: { color: 'E2E8F0', size: 0.5 }, catGridLine: { style: 'none' }, catAxisLabelFontFace: '+mn-lt' });
card(s, 8.7, 1.5, 4, 1.6, dec(A.test_haric.roc_auc), 'ROC-AUC, yapay gruplar hariç', C.accent4); card(s, 8.7, 3.3, 4, 1.6, pct(xg.recall), 'recall (eşik %25)'); card(s, 8.7, 5.1, 4, 1.6, pct(xg.precision), 'precision (eşik %25)', C.accent3);
s = slide('Olasılıklar güvenilir mi?', who[1]);
img(s, 'figures/17_kalibrasyon.png', 0.6, 1.4, 7.8, 5.5); text(s, ['Noktalar köşegene yakın', 'Orta bölgede model riski biraz yüksek tahmin ediyor', 'Eşik ve beklenen zarar hesabı buna dayanır'], 8.8, 2, 3.9, 4);
s = slide('Eşik neden %50 değil, %25?', who[1]);
s.addText('Eşik = C_FP / (C_FP + C_FN) = 1 / 4', { x: 0.6, y: 1.4, w: 12, h: 0.6, fontSize: 24, bold: true, color: C.accent1, isTextBox: true, margin: 0 });
table(s, [['Eşik', 'Senaryo', 'İncelemeye', 'Yakalanan', 'Kaçan', 'Maliyet'], ...F.thresholds.map(t => [pct(t.t, 2), t.label, num(t.flagged), num(t.tp), num(t.fn), num(t.cost)])], 2.2, [1.4, 3.5, 2, 1.8, 1.6, 1.8], 15);
s.addText(`Doğrulamada en düşük maliyet ${pct(F['best_doğrulama'][0], 0)}. Bedeli: başvuruların ${pct(xg.flagged / m.n_test)} kadarı incelemeye gider.`, { x: 0.6, y: 5.7, w: 12.1, h: 0.8, fontSize: 18, color: C.text2, isTextBox: true, margin: 0 });
sec('Karar desteği');
s = slide('Her sonucun nedeni gösteriliyor (SHAP)', who[2]);
img(s, 'figures/22_shap_waterfall.png', 0.6, 1.4, 8.2, 5.4); text(s, ['Kırmızı: riski artırır', 'Mavi: riski azaltır', 'Birim log-odds; yüzde puan değil', 'Nedensellik iddiası yok'], 9.2, 2, 3.5, 4, 16);
s = slide('What-If: aynı model, yeni koşullar', who[2]);
s.addChart(pres.ChartType.bar, [{ name: 'PD (%)', labels: ['Mevcut', 'Tutar -%20', 'Tutar +%20', 'Gelir +%10', 'Gelir +%20'], values: [ex.pd, ex.amount['-20'], ex.amount['20'], ex.income['+%10'], ex.income['+%20']].map(v => +(v * 100).toFixed(1)) }],
  { x: 0.6, y: 1.4, w: 8.2, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent1], showValue: true, dataLabelFormatCode: '0.0', dataLabelPosition: 'outEnd', dataLabelFontSize: 12, showTitle: true, title: 'Temerrüt olasılığı (%)', titleFontSize: 14, valAxisMinVal: 0, showLegend: false, valGridLine: { color: 'E2E8F0', size: 0.5 }, catGridLine: { style: 'none' } });
text(s, [`Başvuru: ${num(ex.app.loan_amnt)} $, gelir ${num(ex.app.annual_inc)} $`, 'Kredi/gelir oranı her senaryoda yeniden hesaplanır', 'Risk basamaklı değişir: küçük artış fark yaratmayabilir', 'Gelir artışı varsayımsaldır, öneri değildir'], 9.2, 2, 3.5, 4, 16);
s = slide('Optimizasyon: eşiğe uygun en yüksek tutar', who[2]);
const o1 = ex.opt['0.25'].best, o3 = ex.opt['0.15'].best;
card(s, 0.6, 1.7, 3.8, 1.9, num(ex.app.loan_amnt) + ' $', 'talep (PD ' + pct(ex.pd) + ')', C.accent3); card(s, 4.75, 1.7, 3.8, 1.9, num(o1.loan_amnt) + ' $', 'öneri, eşik %25', C.accent2); card(s, 8.9, 1.7, 3.8, 1.9, num(o3.loan_amnt) + ' $', 'öneri, eşik %15', C.accent1);
text(s, ['Tüm tutarlar tek tek denenir', 'Destek dışı bölgede öneri üretilmez; uygun tutar yoksa açıkça söylenir', `Taksit ayrıca hesaplanır: ${num(ex.plan.monthly)} $ yerine ${num(ex.offer_plan.monthly)} $ (36 ay, %11 faiz varsayımı)`], 0.6, 4.2, 12.1, 2.6);
s = slide('İki değişkenli risk haritası', who[2]); img(s, 'screenshots/06_harita.png', 0.6, 1.3, 12.1, 5.9);
s = slide('Portföy: korelasyon kuyruk riskini büyütüyor', who[2]);
const a = F.mc['rho0.0'], b = F.mc['rho0.1'];
s.addChart(pres.ChartType.bar, [{ name: 'Bağımsız (ρ=0)', labels: ['Beklenen', '%95', '%99'], values: [a.mean, a.p95, a.p99].map(v => +(v / 1e6).toFixed(2)) }, { name: 'ρ=0,10', labels: ['Beklenen', '%95', '%99'], values: [b.mean, b.p95, b.p99].map(v => +(v / 1e6).toFixed(2)) }],
  { x: 0.6, y: 1.4, w: 8.2, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent5, THEME.colors.accent1], showValue: true, dataLabelFormatCode: '0.00', dataLabelPosition: 'outEnd', dataLabelFontSize: 12, showTitle: true, title: 'Portföy zararı (milyon $)', titleFontSize: 14, showLegend: true, legendPos: 'b', valAxisMinVal: 0, valGridLine: { color: 'E2E8F0', size: 0.5 }, catGridLine: { style: 'none' } });
text(s, ['EL = PD × LGD × EAD', '1.000 test kredisi, 10.000 simülasyon', 'LGD %45 ve ρ varsayımdır'], 9.2, 2, 3.5, 4, 16);
sec('Uygulama ve sonuç');
s = slide('Canlı uygulama', who[3]); img(s, 'screenshots/03_risk.png', 0.6, 1.3, 12.1, 5.9);
s = slide('Mimari ve kalite', who[3]); img(s, 'diagrams/3_mimari.png', 0.6, 1.3, 7.2, 5.6);
text(s, ['Python, scikit-learn, XGBoost, Streamlit, Plotly, SQLite', '64 otomatik test geçti', 'Test, açıklama hatası yakaladı ve düzeltildi', 'PDF ve Excel raporu'], 8.2, 1.8, 4.5, 5);
s = slide('Güçlü ve zayıf yönler', who[3]);
s.addText('Güçlü', { x: 0.6, y: 1.5, w: 5.8, h: 0.5, fontSize: 22, bold: true, color: C.accent2, isTextBox: true, margin: 0 });
s.addText('Zayıf', { x: 6.9, y: 1.5, w: 5.8, h: 0.5, fontSize: 22, bold: true, color: C.accent4, isTextBox: true, margin: 0 });
text(s, ['Sızıntı ve yapay eşiklerin etkisi ölçüldü', 'Kalibre olasılık, maliyet temelli eşik', 'Açıklama, senaryo ve öneri tek modelde', 'Tek komutla yeniden üretilebilir'], 0.6, 2.2, 5.8, 4.5);
text(s, ['Veride yapay eşikler var, kaynağı belgelenmemiş', `Bu gruplar hariç ROC-AUC ${dec(A.test_haric.roc_auc, 2)}`, 'Vade ve tarih yok: zaman testi yapılamadı', 'What-If nedensel tahmin değil'], 6.9, 2.2, 5.8, 4.5);
s = slide('Sonuç ve gelecek çalışmalar', who[3]);
text(s, ['Model karar vermez; karar vereni bilgilendirir', 'Yerel ve güncel veriyle yeniden eğitim', 'Model izleme (PSI) ve adalet analizi', 'LGD modeli ve nedensel fiyatlama analizi', 'KVKK ve düzenleyici uyum'], 0.6, 1.8, 12.1, 4.5, 22);
k = pres.addSlide({ masterName: 'KAPAK', sectionTitle: section }); k.addText('Teşekkürler', { placeholder: 'title' }); k.addText('Sorularınızı bekliyoruz', { placeholder: 'body' }); k.addNotes('Herkes');
(async () => { const out = path.join(ROOT, 'docs', 'Kredi_Riski_Tahminleme_Sunum.pptx'); await pres.writeFile({ fileName: out }); if (process.argv[2]) await require(process.argv[2]).applyTheme(out, THEME); })();

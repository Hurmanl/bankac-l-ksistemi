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
const m = F.meta, A = m.artifacts, N = JSON.parse(fs.readFileSync(path.join(R, 'ana_model.json')));
const xg = N.modeller['XGBoost'].e33, x5 = N.modeller['XGBoost'].e50, D = N.deney, Y = N.yapay, ax = { valGridLine: { color: 'E2E8F0', size: 0.5 }, catGridLine: { style: 'none' }, valAxisMinVal: 0, dataLabelFontSize: 12, catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt' };
const not = (s, t, y, color = C.accent1) => s.addText(t, { x: 0.6, y, w: 12.1, h: 0.8, fontSize: 18, bold: true, color, valign: 'top', isTextBox: true, margin: 0 });

sec('Giriş');
let k = pres.addSlide({ masterName: 'KAPAK', sectionTitle: section });
k.addText('Kredi Riski Tahminleme', { placeholder: 'title' });
k.addText('Makine öğrenmesi destekli kredi riski, What-If simülasyonu ve kredi optimizasyonu karar destek sistemi\nDokuz Eylül Üniversitesi · Yönetim Bilişim Sistemleri\n[Ekip üyeleri] · [Danışman]', { placeholder: 'body' });
k.addNotes(who[0]);
let s = slide('Sorun: "riskli" demek yetmiyor', who[0]);
[['Ne kadar riskli?', 'Temerrüt olasılığı'], ['Neden?', 'Etkili bilgiler'], ['Ne değişirse?', 'Tutar, faiz, vade senaryoları'], ['Ne kadar verilebilir?', 'Eşiğe uygun en yüksek tutar']].forEach((c, i) => card(s, 0.6 + i * 3.1, 2.2, 2.8, 2.2, i + 1 + '', c[0] + '\n' + c[1]));
s.addText('Sistem onay veya ret vermez. Nihai kararı banka çalışanı verir.', { x: 0.6, y: 5.3, w: 12.1, h: 0.5, fontSize: 20, italic: true, color: C.text2, isTextBox: true, margin: 0 });
s = slide('Üç aktör, tek akış', who[0]);
img(s, 'diagrams/1_is_akisi.png', 7.3, 1.25, 5.4, 6);
text(s, ['Banka çalışanı: girer, inceler, karar verir', 'Karar destek sistemi: doğrular, oranı ve taksiti hesaplar', 'ML modeli: temerrüt olasılığını tahmin eder', 'Her senaryoda aynı model, yeni girdiler', 'Model yeniden eğitilmez'], 0.6, 1.6, 6.2, 5);
sec('Veri');
s = slide('Veri: 32 bin kredi kaydı, 12 sütun', who[0]);
card(s, 0.6, 1.6, 3.8, 1.8, num(N.n.toplam), 'temizlikten sonra kayıt'); card(s, 4.75, 1.6, 3.8, 1.8, pct(m.base_rate), 'temerrüt', C.accent4); card(s, 8.9, 1.6, 3.8, 1.8, '9', 'başvuruda sorulan bilgi', C.accent2);
text(s, ['Credit Risk Dataset (Kaggle)', `${num(m.n_raw)} ham kayıttan tekrarlar ve hatalı yaş / çalışma süreleri silindi`, 'Ayrım: %80 eğitim, %20 test', 'Vade ve tarih yok; kaynağı ayrıntılı belgelenmemiş'], 0.6, 3.9, 12.1, 3);
s = slide('Neden bu veri seti?', who[0]);
table(s, [['Kriter', 'Credit Risk Dataset', 'LendingClub', 'German Credit'], ['Kayıt', '32.581', '396.030', '1.000'], ['Gelir / yaş', 'Var / Var', 'Var / Yok', 'Yok / Var'], ['Vade', 'Yok', '36 / 60 ay', 'Var'], ['What-If uygunluğu', 'Tutar ve gelir', 'Tutar, gelir, vade', 'Düşük'], ['Temel risk', 'Yapay eşikler', 'Sızıntılı sütunlar', 'Çok küçük, eski']], 1.6, [3, 3.1, 3.1, 2.9], 16);
s.addText('Kısa form ve gelir-tutar senaryolarına uygunluk için seçtik. Zayıf yanını gizlemedik: yapay eşikleri bulduk ve etkisini ölçtük.', { x: 0.6, y: 4.7, w: 12.1, h: 0.9, fontSize: 18, color: C.accent1, bold: true, isTextBox: true, margin: 0 });
s = slide('Modele hangi bilgiler giriyor?', who[0]);
table(s, [['Bilgi', 'Karar', 'Neden'], ['Faiz oranı', 'Çıkarıldı', 'Kredi verenin değerlendirmesinden sonra belirlenir'], ['Kredi notu (A-G)', 'Kaldı', 'Bankada başvuru anında hazır olduğu varsayıldı'], ['Kredi/gelir oranı', 'Yeniden hesaplandı', 'Tutar değişince güncellenebilsin diye'], ['İsim', 'Gönderilmez', 'Yalnızca ekranda görünür']], 1.6, [3, 2.7, 6.4], 16);
not(s, `Kredi notunun etkisini ölçtük: çıkarılırsa ROC-AUC ${dec(D.ana.roc_auc)} yerine ${dec(D.notsuz.roc_auc)}, recall ${pct(D.ana.recall, 0)} yerine ${pct(D.notsuz.recall, 0)}.`, 4.6, C.accent4);
s = slide('Gelire göre yük arttıkça risk artıyor', who[0]);
img(s, 'figures/07_kredi_gelir.png', 0.6, 1.4, 8.3, 5.3); text(s, ['Kredi/gelir oranı dilimleri arttıkça temerrüt oranı yükseliyor', 'What-If analizinin temel mekanizması', 'İlişki nedensellik kanıtı değildir'], 9.3, 2, 3.4, 4, 16);
s = slide('Veride yapay eşikler bulduk', who[0]);
img(s, 'figures/08_yapay_esik.png', 0.6, 1.4, 7.6, 4.2);
text(s, A.rules.map(r => `${r.ad}: ${num(r.n)} kayıt, temerrüt ${pct(r.temerrut, 0)}`), 8.6, 1.6, 4.1, 3.9, 16);
s.addText(`Bu gruplar kayıtların ${pct(A.toplam_n / m.n_clean, 0)} kadarı, temerrütlerin ${pct(A.temerrut_payi, 0)} kadarı. Testten çıkarılınca ROC-AUC ${dec(Y.hepsi.roc_auc)} yerine ${dec(Y.uc_grup_haric.roc_auc)}, recall ${pct(Y.hepsi.recall, 0)} yerine ${pct(Y.uc_grup_haric.recall, 0)}.`, { x: 0.6, y: 5.9, w: 12.1, h: 0.8, fontSize: 18, bold: true, color: C.accent4, isTextBox: true, margin: 0 });
sec('Model');
s = slide('Lojistik regresyon: açıklanabilir temel', who[1]);
s.addText('z = β₀ + β₁x₁ + … + βₙxₙ\nP(temerrüt) = 1 / (1 + e^(−z))', { x: 0.6, y: 1.7, w: 6, h: 1.4, fontSize: 24, color: C.accent1, bold: true, isTextBox: true, margin: 0 });
text(s, ['Örnek: Ayşe Y., 15.000 $', `β₀ = ${dec(N.lr.b0, 4)}, z = ${dec(N.lr.z, 4)}`, `Olasılık ${pct(N.lr.p, 1)}`, 'Doğrusal: keskin sınırları öğrenemez'], 0.6, 3.5, 6, 3.2);
table(s, [['Özellik', 'β'], ...N.lr.katsayi.slice(0, 7).map(([n, v]) => [n, dec(v, 2)])], 1.7, [4, 1.6], 14, 7.1);
s = slide('XGBoost: ana model', who[1]);
text(s, ['300 ağaç art arda eklenir, her biri öncekilerin hatasını düzeltir', 'Öğrenme oranı 0,05, derinlik 5', 'Satır ve sütunların %80\'i örneklenir: ezberlemeyi azaltır', 'Random Forest ve lojistik regresyonla karşılaştırıldı', `5 katlı çapraz doğrulama: ${dec(N.cv.ortalama)} ± ${dec(N.cv.std)}`], 0.6, 1.6, 6.2, 5);
img(s, 'diagrams/5_ml_sureci.png', 7.3, 1.25, 5.4, 6);
s = slide('XGBoost üç model içinde en iyisi', who[1]);
s.addChart(pres.ChartType.bar, [['ROC-AUC', 'roc_auc'], ['PR-AUC', 'pr_auc']].map(([n, k]) => ({ name: n, labels: Object.keys(N.modeller), values: Object.values(N.modeller).map(r => +r.e33[k].toFixed(3)) })),
  { x: 0.6, y: 1.4, w: 7.6, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent1, THEME.colors.accent2], showValue: true, dataLabelFormatCode: '0.000', dataLabelPosition: 'outEnd', valAxisMaxVal: 1, showLegend: true, legendPos: 'b', ...ax });
card(s, 8.7, 1.5, 4, 1.6, num(xg.tp), 'yakalanan temerrüt (eşik %33)', C.accent2); card(s, 8.7, 3.3, 4, 1.6, num(xg.fn), 'kaçan temerrüt', C.accent4); card(s, 8.7, 5.1, 4, 1.6, num(xg.fp), 'yanlış alarm', C.accent3);
s = slide('Olasılıklar gerçeğe yakın', who[1]);
img(s, 'figures/a03_kalibrasyon.png', 0.6, 1.4, 7.8, 5.5); text(s, ['Noktalar köşegene yakın', '%20 civarında risk biraz yüksek, %70 civarında biraz düşük tahmin ediliyor', 'Eşik ve beklenen zarar bu olasılıklara dayanır'], 8.8, 2, 3.9, 4);
s = slide('Eşik neden %50 değil, %33?', who[1]);
table(s, [['Oran (kaçan : yanlış alarm)', 'Eşik', 'Recall', 'Precision', 'Kaçan', 'Yanlış alarm'], ...N.esik.map(r => [r.oran, pct(r.test_esik, 0), pct(r.recall), pct(r.precision), num(r.fn), num(r.fp)])], 1.6, [3.6, 1.5, 1.7, 1.7, 1.6, 2], 16);
text(s, ['Kaçan temerrüdü yanlış alarmdan 3 kat maliyetli saydık (varsayım)', `%50 yerine %33: ${x5.fn - xg.fn} riskli müşteri daha yakalanıyor`, `Eşik test verisinde tarandı; yalnız eğitim verisiyle %${Math.round(N.esik[1].cv_esik * 100)} çıkıyor, ceza farkı küçük (${num(N.esik[1].cv_esigin_test_maliyeti)} ve ${num(N.esik[1].test_maliyet)})`], 0.6, 3.8, 12.1, 3);
sec('Karar desteği');
s = slide('Tahmini en çok kredi notu ve oran etkiliyor', who[2]);
img(s, 'figures/a06_onem.png', 0.6, 1.4, 8.2, 5.4); text(s, ['TreeSHAP ile hesaplandı', 'Birim log-odds; yüzde puan değil', 'Nedensellik iddiası yok'], 9.2, 2, 3.5, 4, 16);
s = slide('Ayşe Y. neden riskli çıktı?', who[2]);
img(s, 'figures/a07_ornek.png', 0.6, 1.4, 8.2, 5.4); text(s, [`15.000 $ talep, PD ${pct(N.ayse.pd, 1)}`, 'En büyük neden: tutarın gelire oranı %31,25', 'Kiracı ve %31 üstü: verideki yapay kurala denk geliyor', 'Panel bu durumda uyarı gösterir'], 9.2, 2, 3.5, 4.5, 16);
s = slide('What-If: tutar azalınca ne oluyor?', who[2]);
s.addChart(pres.ChartType.bar, [['Ayşe Y. (kira, not B)', N.ayse], ['İpotekli, not D', N.ornek2]].map(([n, o]) => ({ name: n, labels: ['15.000 $', '12.000 $', '9.000 $'], values: o.senaryo.map(r => +(r.pd * 100).toFixed(1)) })),
  { x: 0.6, y: 1.4, w: 8.2, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent1, THEME.colors.accent3], showValue: true, dataLabelFormatCode: '0.0', dataLabelPosition: 'outEnd', showTitle: true, title: 'PD (%)', titleFontSize: 14, valAxisMaxVal: 100, showLegend: true, legendPos: 'b', ...ax });
text(s, ['Aynı model, yeni tutar', 'Kredi/gelir oranı her senaryoda yeniden hesaplanır', `Taksit ${num(N.ayse.senaryo[0].aylik_taksit)} $ yerine ${num(N.ayse.senaryo[1].aylik_taksit)} $ (%36, 24 ay)`, 'Faiz ve vade PD değerini değiştirmez'], 9.2, 2, 3.5, 4.5, 16);
s = slide('En yüksek uygun tutar', who[2]);
img(s, 'figures/a08_tutar.png', 0.6, 1.4, 7.8, 5.2); card(s, 8.8, 1.6, 3.9, 1.7, num(N.ayse.en_yuksek) + ' $', 'Ayşe Y. için en yüksek', C.accent1); card(s, 8.8, 3.5, 3.9, 1.7, num(N.ornek2.en_yuksek) + ' $', 'ipotekli, not D için', C.accent3);
s.addText('Rapor analizi: 100 $ adımla bütün tutarlar denendi', { x: 8.8, y: 5.5, w: 3.9, h: 0.8, fontSize: 14, color: C.text2, isTextBox: true, margin: 0 });
s = slide('Risk haritası: tutar ve gelir birlikte', who[2]); img(s, 'figures/a09_harita.png', 0.6, 1.3, 12.1, 4.9);
s.addText('Koyu çizgi %33 eşiği, yıldız 15.000 $ / 48.000 $ başvurusu. Kiracılarda sınır neredeyse düz: yapay kural.', { x: 0.6, y: 6.35, w: 11.5, h: 0.5, fontSize: 16, color: C.text2, isTextBox: true, margin: 0 });
s = slide('Portföy: korelasyon kuyruk riskini büyütüyor', who[2]);
const a = N.mc['Bağımsız (ρ=0)'], b = N.mc['ρ=0,10'];
s.addChart(pres.ChartType.bar, [['Bağımsız (ρ=0)', a], ['ρ=0,10', b]].map(([n, v]) => ({ name: n, labels: ['Beklenen', '%95', '%99'], values: [v.mean, v.p95, v.p99].map(q => +(q / 1e6).toFixed(2)) })),
  { x: 0.6, y: 1.4, w: 8.2, h: 5.3, barDir: 'col', chartColors: [THEME.colors.accent5, THEME.colors.accent1], showValue: true, dataLabelFormatCode: '0.00', dataLabelPosition: 'outEnd', showTitle: true, title: 'Portföy zararı (milyon $)', titleFontSize: 14, showLegend: true, legendPos: 'b', ...ax });
text(s, ['Beklenen zarar = PD × LGD × EAD', '1.000 test kredisi, 10.000 simülasyon', 'LGD %45 ve ρ varsayımdır'], 9.2, 2, 3.5, 4, 16);
sec('Uygulama ve sonuç');
s = slide('Canlı uygulama', who[3]); img(s, 'screenshots/panel.png', 0.6, 1.25, 12.1, 5.95);
s = slide('Mimari ve kalite', who[3]); img(s, 'diagrams/3_mimari.png', 0.6, 1.3, 7.2, 5.6);
text(s, ['Tek sayfa panel, FastAPI servisi, XGBoost', 'Ekranda sabit yazılmış sonuç yok: hepsi modelden gelir', 'Eşik sabit %33, istekle değiştirilemez', '84 otomatik test geçti', 'İnternet olmadan da çalışır'], 8.2, 1.8, 4.5, 5);
s = slide('Güçlü ve zayıf yönler', who[3]);
s.addText('Güçlü', { x: 0.6, y: 1.5, w: 5.8, h: 0.5, fontSize: 22, bold: true, color: C.accent2, isTextBox: true, margin: 0 });
s.addText('Zayıf', { x: 6.9, y: 1.5, w: 5.8, h: 0.5, fontSize: 22, bold: true, color: C.accent4, isTextBox: true, margin: 0 });
text(s, ['Yapay eşiklerin ve kredi notunun etkisi ölçüldü', 'Eşik maliyet varsayımına bağlı', 'Panel gerçek modele bağlı ve testli', 'Tek komutla aynı sonuç üretilir'], 0.6, 2.2, 5.8, 4.5);
text(s, [`Yapay gruplar hariç recall ${pct(Y.uc_grup_haric.recall, 0)}`, 'Kredi notu başvuru anında olmayabilir', 'Eşik test verisinde seçildi', 'Tutar azalınca risk bazen artabiliyor', 'Vade ve tarih veride yok'], 6.9, 2.2, 5.8, 4.5);
s = slide('Sonuç ve gelecek çalışmalar', who[3]);
text(s, ['Model karar vermez; karar vereni bilgilendirir', 'Yerel ve güncel veri, vade bilgisi', 'Ayrı doğrulama setiyle eşik seçimi', 'Tutar ve gelirde tutarlılık kısıtı', 'Adalet analizi, model izleme, KVKK uyumu'], 0.6, 1.8, 12.1, 4.5, 22);
k = pres.addSlide({ masterName: 'KAPAK', sectionTitle: section }); k.addText('Teşekkürler', { placeholder: 'title' }); k.addText('Sorularınızı bekliyoruz', { placeholder: 'body' }); k.addNotes('Herkes');
(async () => { const out = path.join(ROOT, 'docs', 'Kredi_Riski_Tahminleme_Sunum.pptx'); await pres.writeFile({ fileName: out }); if (process.argv[2]) await require(process.argv[2]).applyTheme(out, THEME); })();

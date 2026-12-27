"""Üç çalıştırılabilir notebook üretir ve çalıştırır.  Çalıştırma: python -m scripts.notebooks"""
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor
from kredi_risk import config as C

SETUP = "import sys, pathlib\nsys.path.insert(0, str(pathlib.Path.cwd().parent))\nimport numpy as np, pandas as pd, matplotlib.pyplot as plt\nfrom kredi_risk import config as C, engine\nfrom kredi_risk.data import load_raw, clean, clean_steps, split, artifact_masks\nfrom kredi_risk.model import load_bundle"
NB = {
 "01_veri_ve_eda": [("m", "# 1. Veri doğrulama ve keşif\nDosyanın boyutunu, eksiklerini, hedefi ve sızıntıyı inceliyoruz."), ("c", SETUP),
   ("c", "raw = load_raw(); print(raw.shape); raw.head()"), ("c", "raw.isna().mean().mul(100).sort_values(ascending=False).head(8)"),
   ("c", "print(raw.duplicated().sum()); print(clean_steps(raw)[1]); raw.loan_status.value_counts(normalize=True)"),
   ("m", "## Yapay eşikler\nGerçek veride bir grubun tamamının temerrüde düşmesi beklenmez. Üç grupta böyle keskin sınırlar var."),
   ("c", "d = clean(raw); pd.DataFrame([{'grup': C.ARTIFACTS[k], 'kayıt': int(m.sum()), 'temerrüt': d.default[m].mean()} for k, m in artifact_masks(d).items()])"),
   ("c", "df = clean(raw); train, valid, test = split(df); print(len(train), len(valid), len(test))\ntrain.groupby('home_ownership').default.mean().plot.bar(title='Konut durumuna göre temerrüt oranı'); plt.show()"),
   ("m", "Tüm 14 grafik ve yorumları `python -m scripts.eda` ile `reports/figures` altına üretilir.")],
 "02_modelleme": [("m", "# 2. Modelleme ve değerlendirme\nEğitim `scripts/train.py` içindedir; aşağıdaki hücre onu baştan çalıştırır (yarım dakikadan kısa)."), ("c", SETUP),
   ("c", "from scripts import train\ntrain.main()"),
   ("c", "res = pd.read_csv(C.REPORT_DIR/'model_sonuclari.csv'); res[(res.set=='test')&(res.esik_turu=='maliyet eşiği')].round(4)"),
   ("m", "## Lojistik regresyon adımları: z, sigmoid, olasılık"),
   ("c", "b = load_bundle(); lr = b['models']['Lojistik Regresyon']; row = b['examples'].iloc[[0]]\nX = lr.builder.transform(row); z = lr.est.intercept_[0] + (lr.est.coef_[0]*lr.scaler.transform(X)[0]).sum()\nprint('z =', z, ' ham P =', 1/(1+np.exp(-z)), ' kalibre P =', lr.predict_pd(row)[0])"),
   ("c", "pd.Series(b['meta']['ablation'])"), ("m", "## Skorun ne kadarı yapay eşiklerden geliyor?"), ("c", "a = b['meta']['artifacts']; pd.DataFrame({k: a[k] for k in ('test_hepsi','test_kural1_haric','test_haric')}).round(3)")],
 "03_karar_destek": [("m", "# 3. What-If, optimizasyon, SHAP, Monte Carlo"), ("c", SETUP + "\nfrom kredi_risk import montecarlo"),
   ("c", "b = load_bundle(); m = b['models']['XGBoost']; s = b['meta']['support']\nrow = b['examples'].iloc[0]\nkeys = C.RAW_NUMERIC + list(C.RAW_CATEGORICAL)\napp = {**{k: row[k] for k in keys}, 'term': 36}; engine.predict_one(m, app)"),
   ("c", "{f'gelir +%{k}': engine.predict_one(m, engine.scenario(app, annual_inc=app['annual_inc']*(1+k/100))) for k in (0,10,20,30)}"),
   ("c", "r = engine.optimize(m, app, s, C.DEFAULT_THRESHOLD); r['best'], r['tried']"),
   ("c", "engine.explain(m, app)[0].head(5)"),
   ("c", "xs, ys, z = engine.heatmap(m, app, s, 'loan_amnt', 'annual_inc')\nplt.pcolormesh(xs, ys, z, cmap='RdYlGn_r'); plt.colorbar(label='PD'); plt.xlabel('Tutar'); plt.ylabel('Gelir'); plt.show()"),
   ("c", "pf = b['portfolio'].sample(1000, random_state=42)\nr = montecarlo.simulate(pf.pd, pf.loan_amnt, 0.45, 10000, 0.1, 42)\nplt.hist(r['losses'], bins=60); plt.title('Portföy zararı'); plt.show(); r['expected_analytic'], r['p95'], r['p99']")],
}
for name, cells in NB.items():
    nb = nbf.v4.new_notebook()
    nb.cells = [nbf.v4.new_markdown_cell(t) if k == "m" else nbf.v4.new_code_cell(t) for k, t in cells]
    ExecutePreprocessor(timeout=900, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(C.ROOT / "notebooks")}})
    nbf.write(nb, C.ROOT / "notebooks" / f"{name}.ipynb")
    print("çalıştı", name)

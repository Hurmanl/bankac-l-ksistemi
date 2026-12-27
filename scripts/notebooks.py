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
 "02_ana_model": [("m", "# 2. Ana model\nPanelin kullandığı XGBoost modeli. Eğitim `web/egit.py`, karşılaştırmalar `scripts/analiz.py` içindedir."), ("c", SETUP + "\nimport json"),
   ("c", "from web import egit\negit.main()"),
   ("c", "from scripts import analiz\nF = analiz.main()\npd.DataFrame({n: r['e33'] for n, r in F['modeller'].items()}).T.round(4)"),
   ("m", "## Eşik: 1:1, 3:1 ve 4:1 maliyet oranları"), ("c", "pd.DataFrame(F['esik']).round(3)"),
   ("m", "## Kredi notu, faiz ve yapay eşiklerin etkisi"),
   ("c", "pd.DataFrame({**F['deney'], **F['yapay']}).T[['roc_auc', 'recall', 'precision']].astype(float).round(3)")],
 "03_what_if": [("m", "# 3. Servis ve What-If\nPanelin gönderdiği isteğin aynısı."), ("c", SETUP + "\nfrom web import api"),
   ("c", "m = dict(yas=27, yillik_gelir=48000, ev_sahipligi='RENT', calisma_suresi=3, kredi_amaci='PERSONAL', kredi_notu='B', gecmis_temerrut='N', kredi_gecmisi_yili=5)\n"
         "sor = lambda t, **k: api.degerlendir(api.Istek(musteri={**m, **k}, kosullar=dict(kredi_tutari=t, yillik_faiz_yuzde=36, vade_ay=24)))\npd.DataFrame([sor(t) for t in (15000, 12000, 9000)])"),
   ("c", "pd.DataFrame([sor(t, ev_sahipligi='MORTGAGE', kredi_notu='D') for t in (15000, 12000, 9000)])"),
   ("c", "from scripts.analiz import tahmin, AYSE\nt = np.arange(500, 35001, 100); p = tahmin(AYSE, t)\nplt.plot(t, p); plt.axhline(.33, color='r', ls='--'); plt.xlabel('Tutar ($)'); plt.ylabel('PD'); plt.show(); t[p < .33].max()")],
}
for name, cells in NB.items():
    nb = nbf.v4.new_notebook()
    nb.cells = [nbf.v4.new_markdown_cell(t) if k == "m" else nbf.v4.new_code_cell(t) for k, t in cells]
    ExecutePreprocessor(timeout=900, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(C.ROOT / "notebooks")}})
    nbf.write(nb, C.ROOT / "notebooks" / f"{name}.ipynb")
    print("çalıştı", name)

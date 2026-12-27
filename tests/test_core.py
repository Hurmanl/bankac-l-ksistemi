"""Zorunlu testler: doğrulama, sızıntı, what-if, optimizasyon, kayıt/yükleme, performans."""
import time
import numpy as np
import pandas as pd
import pytest
from kredi_risk import config as C, engine, montecarlo, reporting, storage
from kredi_risk.data import load_raw, clean, clean_steps, split, sha256, artifact_masks
from kredi_risk.model import save_bundle, load_bundle


def test_eksik_zorunlu_alan(app, support):
    app["annual_inc"] = None
    assert engine.validate(app, support)[0]


def test_eksik_istege_bagli_alan_uyari_verir_ve_tahmin_yapilir(app, support, model):
    app["emp_length"] = None
    errors, warnings = engine.validate(app, support)
    assert not errors and warnings and 0 < engine.predict_one(model, app) < 1


@pytest.mark.parametrize("field,value", [("annual_inc", -5000), ("annual_inc", 0), ("loan_amnt", -1), ("loan_amnt", 0),
                                         ("loan_amnt", 90000), ("term", 40), ("age", 15), ("age", 130), ("emp_length", 25),
                                         ("credit_history_years", -1), ("prior_default", "?"),
                                         ("home_ownership", "XYZ"), ("annual_inc", float("inf"))])
def test_gecersiz_girdiler_reddedilir(app, support, field, value):
    app[field] = value
    assert engine.validate(app, support)[0]


def test_tahmin_tutarli_ve_aralikta(app, model):
    p = engine.predict_many(model, [app] * 3)
    assert np.allclose(p, p[0]) and 0 < p[0] < 1
    assert engine.predict_one(model, dict(app)) == pytest.approx(float(p[0]))


def test_sizinti_yasak_sutun_yok(bundle):
    used = {c.split("=")[0] for c in bundle["builder"].columns}
    assert not used & set(C.EXCLUDED), used & set(C.EXCLUDED)


def test_sizinti_yasak_sutun_degisse_de_tahmin_degismez(app, model):
    extra = dict(app, int_rate=30.0, grade="G", loan_percent_income=0.83, default=1)
    assert engine.predict_one(model, extra) == engine.predict_one(model, app)


def test_veri_dosyasi_ve_ayrim():
    assert sha256(C.RAW_FILE) == C.RAW_SHA256
    df = clean(load_raw())
    tr, va, te = split(df)
    assert not (set(tr.index) & set(te.index)) and not (set(tr.index) & set(va.index)) and not (set(va.index) & set(te.index))
    assert len(tr) + len(va) + len(te) == len(df)
    assert abs(tr.default.mean() - te.default.mean()) < .001


def test_donusum_istatistikleri_yalniz_egitimden(bundle):
    tr = split(clean(load_raw()))[0]
    assert bundle["builder"].medians["annual_inc"] == pytest.approx(tr.annual_inc.median())


def test_temizlik_adimlari():
    df, steps = clean_steps(load_raw())
    assert [n for _, n in steps] == [32581, 32416, 32411, 32409] and len(df) == 32409
    assert not df.duplicated().any() and df.age.max() < 100


def test_yapay_esikler_veride_var():
    """Raporda yazdığımız yapay kurallar gerçekten veride mi?"""
    df = clean(load_raw())
    m = artifact_masks(df)
    assert df.default[m["kiraci_oran"]].mean() == 1.0 and m["kiraci_oran"].sum() == 2247
    assert df.default[m["kiraci_tadilat"]].mean() == 1.0 and df.default[m["dusuk_gelir"]].mean() > .8


def test_yapay_bolge_uyarisi(app, support):
    assert not engine.support_warnings(app, support)
    app.update(home_ownership="RENT", loan_amnt=20000.0)
    assert any("Yapay veri kalıbı" in w for w in engine.support_warnings(app, support))


def test_oran_guncellenir(app):
    new = engine.scenario(app, loan_amnt=30000, annual_inc=75000)
    assert engine.ratios(new)["Kredi/gelir oranı"] == pytest.approx(0.4)
    assert app["loan_amnt"] == 8000          # asıl başvuru değişmez


def test_vade_riski_degistirmez(app, model):
    assert engine.predict_one(model, engine.scenario(app, term=60)) == engine.predict_one(model, app)


@pytest.mark.parametrize("home", ["OWN", "MORTGAGE", "RENT"])
def test_whatif_monoton(app, model, home):
    app["home_ownership"] = home
    amounts = [engine.predict_one(model, engine.scenario(app, loan_amnt=a)) for a in range(1000, 35001, 1000)]
    incomes = [engine.predict_one(model, engine.scenario(app, annual_inc=i)) for i in range(15000, 200001, 5000)]
    assert np.all(np.diff(amounts) >= -1e-6) and np.all(np.diff(incomes) <= 1e-6)
    assert engine.predict_one(model, {**app, "prior_default": "Y"}) >= engine.predict_one(model, app)


def test_esik_degisince_sonuc_degisir(app, model, support):
    low = engine.optimize(model, app, support, 0.12)["best"]
    high = engine.optimize(model, app, support, 0.30)["best"]
    assert high and (low is None or high["loan_amnt"] >= low["loan_amnt"])


def test_maksimum_tutar_dogrulama(app, model, support):
    r = engine.optimize(model, app, support, 0.20, step=500)
    assert r["best"] and r["best"]["pd"] <= 0.20 and r["tried"] == len(r["grid"])
    bigger = r["grid"][(r["grid"].loan_amnt > r["best"]["loan_amnt"])]
    assert not bigger.uygun.any()
    check = engine.scenario(app, loan_amnt=r["best"]["loan_amnt"])
    assert engine.predict_one(model, check) == pytest.approx(r["best"]["pd"], abs=1e-6)


def test_uygun_tutar_yok(app, model, support):
    assert engine.optimize(model, app, support, 0.001)["best"] is None


def test_gecersiz_arama_parametresi(app, model, support):
    with pytest.raises(ValueError):
        engine.optimize(model, app, support, 0.2, amount_min=5000, amount_max=1000)


def test_destek_disi_oneri_uretilmez(app, model, support):
    app["annual_inc"] = 20000.0
    r = engine.optimize(model, app, support, 0.999)
    assert r["best"]["loan_amnt"] / 20000 <= support["lti_max"]


def test_model_kaydet_yukle(tmp_path, bundle, app):
    save_bundle(bundle, tmp_path / "b.joblib")
    again = load_bundle(tmp_path / "b.joblib")
    for name, m in bundle["models"].items():
        assert engine.predict_one(again["models"][name], app) == pytest.approx(engine.predict_one(m, app))


def test_shap_toplami_tahmini_verir(app, bundle):
    for m in bundle["models"].values():
        expl, base = engine.explain(m, app)
        assert 1 / (1 + np.exp(-(base + expl.katki.sum()))) == pytest.approx(engine.predict_one(m, app), abs=1e-4)


def test_puan_ters_iliskili():
    s = engine.score(np.linspace(.01, .9, 50))
    assert np.all(np.diff(s) <= 0) and engine.score(0.2) == 600


def test_monte_carlo():
    pd_, ead = np.full(500, .2), np.full(500, 1000.0)
    a = montecarlo.simulate(pd_, ead, 0.5, 10000, 0.0, 42)
    b = montecarlo.simulate(pd_, ead, 0.5, 10000, 0.2, 42)
    assert a["expected_analytic"] == pytest.approx(50000)
    assert a["mean"] == pytest.approx(50000, rel=.01) and b["mean"] == pytest.approx(50000, rel=.03)
    assert b["p99"] > a["p99"] > a["p95"] > a["mean"]
    assert np.array_equal(a["losses"], montecarlo.simulate(pd_, ead, 0.5, 10000, 0.0, 42)["losses"])


def test_raporlar_uretilir(app, model):
    expl, _ = engine.explain(model, app)
    table = pd.DataFrame([{"Senaryo": "Mevcut", "PD (%)": 10.0}])
    assert reporting.customer_pdf("=1+1 <b>", app, .1, .1667, expl, table).startswith(b"%PDF")
    assert reporting.excel("=1+1", app, .1, .1667, expl, table).startswith(b"PK")


def test_veritabani(tmp_path, app):
    db = tmp_path / "x.db"
    storage.save("a", app, .1, .17, path=db)
    assert len(storage.load(path=db)) == 1
    storage.clear("analiz", path=db)
    assert storage.load(path=db).empty


def test_performans(app, model, support):
    engine.predict_one(model, app)
    t = time.perf_counter()
    for _ in range(20):
        engine.predict_one(model, app)
    assert (time.perf_counter() - t) / 20 < 0.25          # tek tahmin
    t = time.perf_counter()
    engine.optimize(model, app, support, 0.2)
    engine.heatmap(model, app, support, "loan_amnt", "annual_inc")
    assert time.perf_counter() - t < 3


def test_puan_ve_taksit():
    assert engine.points(0.313) == pytest.approx(68.7)
    assert engine.installment(12000, 12, 0) == pytest.approx(1000)
    assert engine.installment(15000, 36, 11) == pytest.approx(491.08, abs=.01)
    plan = engine.payment_plan(15000, 36, 11)
    assert plan["total"] == pytest.approx(36 * plan["monthly"]) and plan["interest"] == pytest.approx(plan["total"] - 15000)

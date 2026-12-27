"""Rapor ve sunumda kullanılan tüm sayıları gerçek çıktılardan tek dosyada toplar."""
import json, sys
import pandas as pd
from kredi_risk import config as C, engine, montecarlo
from kredi_risk.model import load_bundle

b = load_bundle(); m = b["models"][b["primary"]]; s = b["meta"]["support"]
res = pd.read_csv(C.REPORT_DIR / "model_sonuclari.csv")
sw = pd.read_csv(C.REPORT_DIR / "esik_taramasi.csv"); sw = sw[sw.model == "XGBoost"]
F = dict(meta=b["meta"])
F["test"] = res[(res.set == "test") & (res.esik_turu == "maliyet eşiği")].to_dict("records")
F["test05"] = res[(res.set == "test") & (res.esik_turu == "0,50")].to_dict("records")
F["thresholds"] = []
for n in ("test", "doğrulama"):
    x = sw[sw.set == n]
    best = x.loc[x.cost.idxmin()]
    F[f"best_{n}"] = [float(best.threshold), float(best.cost)]
x = sw[sw.set == "doğrulama"]; F["cost_default_valid"] = float(x.iloc[(x.threshold - C.DEFAULT_THRESHOLD).abs().argmin()].cost)
for t, label in C.SCENARIO_THRESHOLDS.items():
    x = sw[sw.set == "test"]; r = x.iloc[(x.threshold - t).abs().argmin()]
    F["thresholds"].append(dict(t=t, label=label, flagged=int(r.flagged), tp=int(r.tp), fn=int(r.fn), fp=int(r.fp), cost=int(r.cost)))
# Gerçek test kaydı üzerinde işlenmiş örnek
sys.path.insert(0, str(C.ROOT / "app"))
row = b["examples"].iloc[0]
app = {k: (row[k] if isinstance(row[k], str) else (None if pd.isna(row[k]) else float(row[k]))) for k in C.RAW_NUMERIC + list(C.RAW_CATEGORICAL)}
app["term"] = C.DEFAULT_TERM
p = engine.predict_one(m, app)
lr = b["models"]["Lojistik Regresyon"]
X = lr.builder.transform(pd.DataFrame([app])); z = float(lr.est.intercept_[0] + (lr.est.coef_[0] * lr.scaler.transform(X)[0]).sum())
expl, base = engine.explain(m, app)
opts = {str(t): engine.optimize(m, app, s, t) for t in (C.DEFAULT_THRESHOLD, 0.15)}
F["example"] = dict(app=app, pd=p, score=int(engine.score(p)), cls=engine.risk_class(p), lr_z=z, lr_raw=float(1/(1+2.718281828459045**-z)),
                    lr_pd=engine.predict_one(lr, app), a=lr.a, b=lr.b, factors=engine.sentences(expl),
                    opt={k: dict(best=v["best"], tried=v["tried"]) for k, v in opts.items()},
                    income={f"+%{k}": engine.predict_one(m, engine.scenario(app, annual_inc=app["annual_inc"]*(1+k/100))) for k in (10, 20, 30)},
                    amount={k: engine.predict_one(m, engine.scenario(app, loan_amnt=app["loan_amnt"]*(1+k/100))) for k in (-20, 20)},
                    outcome=int(row["default"]), plan=engine.payment_plan(app["loan_amnt"], app["term"], 11.0),
                    offer_plan=engine.payment_plan(opts[str(C.DEFAULT_THRESHOLD)]["best"]["loan_amnt"], app["term"], 11.0))
pf = b["portfolio"].sample(1000, random_state=C.SEED)
F["mc"] = {f"rho{r}": {k: v for k, v in montecarlo.simulate(pf.pd, pf.loan_amnt, 0.45, 10000, r, C.SEED).items() if k != "losses"} for r in (0.0, 0.1)}
F["mc_stress"] = {n: {k: v for k, v in montecarlo.simulate(pf.pd, pf.loan_amnt, 0.45, 10000, 0.1, C.SEED, **kw).items() if k != "losses"} for n, kw in montecarlo.STRESS.items()}
F["importance"] = [C.LABELS[i] for i in b["importance"].index[:6]]
F["lr_coef"] = pd.read_csv(C.REPORT_DIR / "lr_katsayilari.csv").sort_values("beta_std", key=abs, ascending=False).head(10).to_dict("records")
(C.REPORT_DIR / "facts.json").write_text(json.dumps(F, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

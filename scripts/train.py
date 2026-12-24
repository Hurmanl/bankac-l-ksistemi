"""Uçtan uca eğitim: ayrım, ayarlama, kalibrasyon, değerlendirme, kayıt.
Çalıştırma:  python -m scripts.train"""
import json, time
import numpy as np
import pandas as pd
import xgboost as xgb
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, ParameterSampler
from sklearn import metrics as M
from sklearn.calibration import calibration_curve
from kredi_risk import config as C
from kredi_risk.data import load_raw, clean, split, sha256
from kredi_risk.features import FeatureBuilder
from kredi_risk.model import RiskModel, save_bundle, logit

N_THREADS = 2


def evaluate(y, p, thr):
    pred = (p >= thr).astype(int)
    tn, fp, fn, tp = M.confusion_matrix(y, pred).ravel()
    return dict(threshold=thr, accuracy=M.accuracy_score(y, pred), precision=M.precision_score(y, pred, zero_division=0),
                recall=M.recall_score(y, pred), f1=M.f1_score(y, pred), roc_auc=M.roc_auc_score(y, p),
                pr_auc=M.average_precision_score(y, p), brier=M.brier_score_loss(y, p), log_loss=M.log_loss(y, p),
                tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp), flagged=int(pred.sum()),
                cost=float(fn * C.COST_FN + fp * C.COST_FP))


def fit_xgb(Xtr, ytr, Xes, yes, params, monotone, cols):
    mono = tuple(C.MONOTONE.get(c, 0) for c in cols) if monotone else None
    m = xgb.XGBClassifier(n_estimators=1500, early_stopping_rounds=40, eval_metric="logloss", tree_method="hist",
                          random_state=C.SEED, n_jobs=N_THREADS, monotone_constraints=mono, **params)
    m.fit(Xtr, ytr, eval_set=[(Xes, yes)], verbose=False)
    return m


def calibrate(model, valid):
    lr = LogisticRegression(C=1e6).fit(logit(model.raw_proba(valid)).reshape(-1, 1), valid["default"])
    model.a, model.b = float(lr.coef_[0, 0]), float(lr.intercept_[0])


def main():
    t0 = time.time()
    checksum = sha256(C.RAW_FILE)
    assert checksum == C.RAW_SHA256, "Veri dosyası beklenen sürüm değil (SHA-256 farklı)."
    raw = load_raw()
    df = clean(raw)
    train, valid, test = split(df)
    # Erken durdurma ve hiperparametre seçimi için eğitimin içinden ayrı dilim
    fit_part, es_part = train_test_split(train, test_size=0.12, random_state=C.SEED, stratify=train["default"])
    fb = FeatureBuilder().fit(train)
    cols = fb.columns
    Xfit, Xes, Xtr = fb.transform(fit_part), fb.transform(es_part), fb.transform(train)
    yfit, yes, ytr = fit_part["default"], es_part["default"], train["default"]
    print("boyutlar", len(train), len(valid), len(test), "özellik", len(cols), flush=True)

    models = {}
    scaler = StandardScaler().fit(Xtr)
    lr = LogisticRegression(max_iter=3000, C=1.0)
    lr.fit(pd.DataFrame(scaler.transform(Xtr), columns=cols), ytr)
    models["Lojistik Regresyon"] = RiskModel("Lojistik Regresyon", "lr", lr, fb, scaler)

    space = dict(max_depth=[3, 4, 5, 6], learning_rate=[0.03, 0.05, 0.1], min_child_weight=[5, 20, 50],
                 subsample=[0.7, 0.85, 1.0], colsample_bytree=[0.6, 0.8, 1.0], reg_lambda=[1, 5, 10])
    trials = []
    for params in ParameterSampler(space, n_iter=14, random_state=C.SEED):
        m = fit_xgb(Xfit, yfit, Xes, yes, params, True, cols)
        p = m.predict_proba(Xes)[:, 1]
        trials.append({**params, "trees": m.best_iteration + 1, "log_loss": M.log_loss(yes, p),
                       "roc_auc": M.roc_auc_score(yes, p)})
        print("xgb", trials[-1], flush=True)
    trials = pd.DataFrame(trials).sort_values("log_loss")
    trials.to_csv(C.REPORT_DIR / "hiperparametre_denemeleri.csv", index=False)
    best = {k: (int(v) if k in ("max_depth", "min_child_weight") else float(v))
            for k, v in trials.iloc[0][list(space)].items()}
    xm = fit_xgb(Xfit, yfit, Xes, yes, best, True, cols)
    models["XGBoost"] = RiskModel("XGBoost", "xgb", xm, fb)
    xu = fit_xgb(Xfit, yfit, Xes, yes, best, False, cols)
    free = RiskModel("XGBoost (kısıtsız)", "xgb", xu, fb)

    lm = lgb.LGBMClassifier(n_estimators=1500, learning_rate=0.03, num_leaves=31, min_child_samples=100,
                            subsample=0.85, subsample_freq=1, colsample_bytree=0.8, random_state=C.SEED,
                            n_jobs=N_THREADS, verbose=-1,
                            monotone_constraints=[C.MONOTONE.get(c, 0) for c in cols])
    Xf2, Xe2 = Xfit.copy(), Xes.copy()
    lm.fit(Xf2, yfit, eval_set=[(Xe2, yes)], callbacks=[lgb.early_stopping(40, verbose=False)])
    models["LightGBM"] = RiskModel("LightGBM", "lgb", lm, fb)

    rows, curves, sweeps = [], {}, []
    for name, m in {**models, free.name: free}.items():
        calibrate(m, valid)
        for set_name, part in (("doğrulama", valid), ("test", test)):
            y, p = part["default"].to_numpy(), m.predict_pd(part)
            for thr_name, thr in (("maliyet eşiği", C.DEFAULT_THRESHOLD), ("0,50", 0.5)):
                rows.append(dict(model=name, set=set_name, esik_turu=thr_name, **evaluate(y, p, thr)))
            for thr in sorted(set(np.round(np.arange(0.05, 0.61, 0.01), 2)) | set(C.SCENARIO_THRESHOLDS)):
                sweeps.append(dict(model=name, set=set_name, **evaluate(y, p, float(thr))))
        y, p = test["default"].to_numpy(), m.predict_pd(test)
        fpr, tpr, _ = M.roc_curve(y, p); prec, rec, _ = M.precision_recall_curve(y, p)
        obs, pred = calibration_curve(y, p, n_bins=10, strategy="quantile")
        obs_r, pred_r = calibration_curve(y, m.raw_proba(test), n_bins=10, strategy="quantile")
        thin = lambda a: a[np.linspace(0, len(a) - 1, min(300, len(a))).astype(int)].tolist()
        curves[name] = dict(fpr=thin(fpr), tpr=thin(tpr), prec=thin(prec), rec=thin(rec), cal_obs=obs.tolist(),
                            cal_pred=pred.tolist(), raw_obs=obs_r.tolist(), raw_pred=pred_r.tolist(), a=m.a, b=m.b)
    res = pd.DataFrame(rows); res.to_csv(C.REPORT_DIR / "model_sonuclari.csv", index=False)
    sweep = pd.DataFrame(sweeps); sweep.to_csv(C.REPORT_DIR / "esik_taramasi.csv", index=False)

    # Ek deneyler: zaman bazlı test, verification_status etkisi, sızıntılı değişkenlerin etkisi
    def quick(tr, te, extra=()):
        b = FeatureBuilder().fit(tr)
        A, B = b.transform(tr), b.transform(te)
        for e in extra:
            if e == "int_rate":
                A[e], B[e] = tr[e], te[e]
            else:
                for v in sorted(tr[e].unique()):
                    A[f"{e}={v}"], B[f"{e}={v}"] = (tr[e] == v).astype(float), (te[e] == v).astype(float)
        a1, a2, b1, b2 = train_test_split(A, tr["default"], test_size=0.12, random_state=C.SEED, stratify=tr["default"])
        m = fit_xgb(a1, b1, a2, b2, best, not extra, list(A.columns))
        return M.roc_auc_score(te["default"], m.predict_proba(B)[:, 1])
    ablation = {
        "Ana model (rastgele ayrım)": quick(train, test),
        "Zaman bazlı: 2007-2013 eğitim, 2014 test": quick(df[df.issue_year <= 2013], df[df.issue_year == 2014]),
        "Zaman bazlı: 2007-2014 eğitim, 2015 test": quick(df[df.issue_year <= 2014], df[df.issue_year == 2015]),
        "+ verification_status": quick(train, test, ("verification_status",)),
        "+ int_rate ve sub_grade (SIZINTILI, kullanılmadı)": quick(train, test, ("int_rate", "sub_grade")),
    }

    primary = models["XGBoost"]
    support = {
        "loan_min": float(train.loan_amnt.min()), "loan_max": float(train.loan_amnt.max()),
        "inc_min": float(train.annual_inc.quantile(0.005)), "inc_max": float(train.annual_inc.quantile(0.995)),
        "lti_max": float((train.loan_amnt / train.annual_inc).quantile(0.995)),
    }
    imp = primary.grouped_contributions(valid.sample(5000, random_state=C.SEED))[0].abs().mean().sort_values(ascending=False)
    coef = pd.DataFrame({"feature": cols, "beta_std": lr.coef_[0], "mean": scaler.mean_, "std": scaler.scale_})
    coef["odds_ratio_1sd"] = np.exp(coef.beta_std)
    coef.to_csv(C.REPORT_DIR / "lr_katsayilari.csv", index=False)
    portfolio = test[["loan_amnt", "term", "annual_inc", "default"]].copy()
    portfolio["pd"] = primary.predict_pd(test)
    meta = dict(n_raw=len(raw), n_clean=len(df), n_train=len(train), n_valid=len(valid), n_test=len(test),
                n_features=len(cols), base_rate=float(df.default.mean()), sha256=checksum, best_params=best,
                trees=int(xm.best_iteration + 1), ablation=ablation, support=support,
                lr_intercept=float(lr.intercept_[0]), seconds=round(time.time() - t0))
    save_bundle(dict(models=models, primary="XGBoost", builder=fb, meta=meta, curves=curves,
                     importance=imp, portfolio=portfolio.reset_index(drop=True),
                     examples=test[C.RAW_NUMERIC + list(C.RAW_CATEGORICAL) + ["default"]].sample(200, random_state=C.SEED).reset_index(drop=True)))
    (C.REPORT_DIR / "ozet.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(res[res.esik_turu == "maliyet eşiği"][["model", "set", "roc_auc", "pr_auc", "brier", "recall", "precision", "cost"]].to_string())
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

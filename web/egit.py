"""Ekibin çalışma defterindeki XGBoost modelini aynı adımlarla eğitir ve kaydeder.
Çalıştırma:  python -m web.egit   (data/raw/credit_risk_dataset.csv gerekir)
Çıktı: models/kredi_modeli.joblib ve models/model_meta.json"""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, brier_score_loss, confusion_matrix, log_loss, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

KOK = Path(__file__).resolve().parents[1]
SABIT_ESIK = 0.33
SUTUNLAR = {"person_age": "yas", "person_income": "yillik_gelir", "person_home_ownership": "ev_sahipligi",
            "person_emp_length": "calisma_suresi", "loan_intent": "kredi_amaci", "loan_grade": "kredi_notu",
            "loan_amnt": "kredi_tutari", "loan_int_rate": "faiz_orani", "loan_status": "temerrut",
            "loan_percent_income": "kredi_gelir_orani", "cb_person_default_on_file": "gecmis_temerrut",
            "cb_person_cred_hist_length": "kredi_gecmisi_yili"}


def veri_hazirla(yol=KOK / "data" / "raw" / "credit_risk_dataset.csv"):
    df = pd.read_csv(yol).rename(columns=SUTUNLAR).drop_duplicates()
    df = df[df["yas"] < 100]
    sure = df["calisma_suresi"]
    df = df[sure.isna() | ((sure < 60) & (sure <= df["yas"] - 14))].reset_index(drop=True)
    df["kredi_gelir_orani"] = (df["kredi_tutari"] / df["yillik_gelir"]).round(4)
    y = df["temerrut"]
    X = df.drop(columns=["temerrut", "faiz_orani"])          # faiz oranı modele girmez
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)


def model_kur(X):
    sayisal = X.select_dtypes(include=[np.number]).columns.tolist()
    kategorik = [c for c in X.columns if c not in sayisal]
    on_isleme = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), sayisal),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), kategorik)])
    return Pipeline([("prep", on_isleme), ("model", XGBClassifier(
        n_estimators=300, learning_rate=0.05, max_depth=5, subsample=0.8, colsample_bytree=0.8,
        eval_metric="logloss", random_state=42))])


def main():
    X_train, X_test, y_train, y_test = veri_hazirla()
    model = model_kur(X_train).fit(X_train, y_train)
    p = model.predict_proba(X_test)[:, 1]
    tn, fp, fn, tp = map(int, confusion_matrix(y_test, p >= SABIT_ESIK).ravel())
    meta = dict(model_adi="XGBoost", karar_esigi=SABIT_ESIK, ozellik_sutunlari=list(X_train.columns),
                kategoriler={c: sorted(X_train[c].unique().tolist()) for c in X_train.columns if X_train[c].dtype.kind not in "if"},
                egitim_araligi={c: [float(X_train[c].min()), float(X_train[c].max())] for c in ("yas", "yillik_gelir", "kredi_tutari", "kredi_gelir_orani")},
                egitim_satiri=len(X_train), test_satiri=len(X_test),
                test=dict(roc_auc=round(float(roc_auc_score(y_test, p)), 4), pr_auc=round(float(average_precision_score(y_test, p)), 4),
                          log_loss=round(float(log_loss(y_test, p)), 4), brier=round(float(brier_score_loss(y_test, p)), 4),
                          tn=tn, fp=fp, fn=fn, tp=tp))
    joblib.dump(model, KOK / "models" / "kredi_modeli.joblib", compress=3)
    (KOK / "models" / "model_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

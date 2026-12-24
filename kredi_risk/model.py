"""Kaydedilen model paketi: özellik üretimi + model + Platt kalibrasyonu + açıklama."""
import numpy as np
import pandas as pd
import joblib
import xgboost as xgb
from . import config as C
from .features import base_name


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


class RiskModel:
    """predict_pd ham başvuru tablosu alır, kalibre temerrüt olasılığı döndürür."""

    def __init__(self, name, kind, estimator, builder, scaler=None):
        self.name, self.kind, self.est, self.builder, self.scaler = name, kind, estimator, builder, scaler
        self.a, self.b = 1.0, 0.0       # kalibrasyon: p = sigmoid(a * logit(p_ham) + b)

    def raw_proba(self, df):
        X = self.builder.transform(df)
        if self.scaler is not None:
            X = pd.DataFrame(self.scaler.transform(X), columns=X.columns, index=X.index)
        return self.est.predict_proba(X)[:, 1]

    def predict_pd(self, df):
        return sigmoid(self.a * logit(self.raw_proba(df)) + self.b)

    def contributions(self, df):
        """Her satır için log-odds katkıları (XGBoost: TreeSHAP; LR: katsayı x standart değer).
        Kalibrasyon katsayısı a ile ölçeklenir; toplam + taban = kalibre logit."""
        X = self.builder.transform(df)
        if self.kind == "xgb":
            # Açıklama, tahminle aynı ağaç sayısını kullanmalı (erken durdurma)
            trees = (0, self.est.best_iteration + 1)
            raw = self.est.get_booster().predict(xgb.DMatrix(X), pred_contribs=True, iteration_range=trees)
            phi, base = raw[:, :-1], raw[:, -1]
        elif self.kind == "lr":
            phi = self.scaler.transform(X) * self.est.coef_[0]
            base = np.full(len(X), self.est.intercept_[0])
        else:
            raw = self.est.booster_.predict(X, pred_contrib=True)
            phi, base = raw[:, :-1], raw[:, -1]
        return pd.DataFrame(phi * self.a, columns=X.columns, index=X.index), base * self.a + self.b

    def grouped_contributions(self, df):
        phi, base = self.contributions(df)
        return phi.T.groupby(base_name).sum().T, base


def save_bundle(bundle, path=C.BUNDLE_FILE):
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path, compress=3)


def load_bundle(path=C.BUNDLE_FILE):
    if not path.exists():
        raise FileNotFoundError("Model bulunamadı. Önce: python -m scripts.train")
    return joblib.load(path)

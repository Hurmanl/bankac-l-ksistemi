"""Özellik mühendisliği. Tüm istatistikler (kırpma sınırı, medyan) yalnızca eğitimden öğrenilir."""
import pandas as pd
from . import config as C


class FeatureBuilder:
    CLIP = ["annual_inc", "emp_length", "credit_history_years"]

    def fit(self, df):
        self.clip_hi = {c: float(df[c].quantile(0.995)) for c in self.CLIP}
        self.medians = {c: float(df[c].median()) for c in C.RAW_NUMERIC}
        self.columns = list(self._build(df).columns)
        return self

    def _build(self, df):
        X = pd.DataFrame(index=df.index)
        for c in C.RAW_NUMERIC:
            s = pd.to_numeric(df[c], errors="coerce").fillna(self.medians[c]).astype(float)
            # Gelir, what-if tutarlılığı için oranda ham, modelde kırpılmış kullanılır
            X[c] = s.clip(upper=self.clip_hi[c]) if c in self.clip_hi else s
        income = pd.to_numeric(df["annual_inc"], errors="coerce").fillna(self.medians["annual_inc"]).astype(float)
        X["loan_to_income"] = X["loan_amnt"] / income
        for col, values in C.RAW_CATEGORICAL.items():
            for v in values[1:]:                      # ilk kategori referans (dummy tuzağı yok)
                X[f"{col}={v}"] = (df[col] == v).astype(float)
        return X

    def transform(self, df):
        return self._build(df)[self.columns]


def base_name(feature):
    """'purpose=MEDICAL' -> 'purpose' (SHAP katkılarını gruplayabilmek için)."""
    return feature.split("=")[0]

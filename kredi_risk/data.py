"""Veri okuma, doğrulama, temizleme ve eğitim/doğrulama/test ayrımı."""
import hashlib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from . import config as C


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_raw(path=C.RAW_FILE):
    if not path.exists():
        raise FileNotFoundError(f"Veri seti yok: {path}. README'deki indirme adımını uygulayın.")
    return pd.read_csv(path)


def emp_to_years(s):
    m = {"< 1 year": 0, "1 year": 1, "10+ years": 10, **{f"{i} years": i for i in range(2, 10)}}
    return s.map(m).astype(float)


def clean(df):
    """Satır bazlı, veriden istatistik ÖĞRENMEYEN dönüşümler (sızıntı yaratmaz)."""
    out = df.copy()
    out = out[out["loan_status"].isin(["Fully Paid", "Charged Off"])]
    out["default"] = (out["loan_status"] == "Charged Off").astype(int)
    out["term"] = out["term"].str.extract(r"(\d+)").astype(int)
    out["emp_length"] = emp_to_years(out["emp_length"])
    issue = pd.to_datetime(out["issue_d"], format="%b-%Y")
    first = pd.to_datetime(out["earliest_cr_line"], format="%b-%Y")
    out["issue_year"] = issue.dt.year
    out["credit_history_years"] = (issue - first).dt.days / 365.25
    out["home_ownership"] = out["home_ownership"].replace({"NONE": "OTHER", "ANY": "OTHER"})
    # Mantıksız değerler eksik sayılır; dolgu değeri daha sonra yalnızca eğitimden öğrenilir
    out.loc[(out["dti"] < 0) | (out["dti"] > 100), "dti"] = np.nan
    out.loc[out["revol_util"] > 150, "revol_util"] = np.nan
    out.loc[out["annual_inc"] <= 0, "annual_inc"] = np.nan
    out = out[out["annual_inc"].notna()]
    return out.reset_index(drop=True)


def split(df, seed=C.SEED):
    """Tabakalı %70 eğitim, %15 doğrulama, %15 test."""
    train, rest = train_test_split(df, test_size=0.30, random_state=seed, stratify=df["default"])
    valid, test = train_test_split(rest, test_size=0.50, random_state=seed, stratify=rest["default"])
    return train, valid, test

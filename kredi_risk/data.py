"""Veri okuma, doğrulama, temizleme ve eğitim/doğrulama/test ayrımı."""
import hashlib
import pandas as pd
from sklearn.model_selection import train_test_split
from . import config as C


def sha256(path):
    """Satır sonu biçiminden (CRLF/LF) bağımsız dosya özeti."""
    text = path.read_bytes().replace(b"\r\n", b"\n").rstrip() + b"\n"
    return hashlib.sha256(text).hexdigest()


def load_raw(path=C.RAW_FILE):
    if not path.exists():
        raise FileNotFoundError(f"Veri seti yok: {path}. README'deki veri dosyası adımını uygulayın.")
    return pd.read_csv(path)


def clean_steps(raw):
    """Temizlik adımları ve her adımdan sonra kalan satır sayısı. Kurallar sabittir, veriden istatistik ÖĞRENMEZ."""
    out = raw.rename(columns=C.RENAME)
    steps = [("Ham veri", len(out))]
    out = out.drop_duplicates()
    steps.append(("Tekrarlanan satırlar silindi", len(out)))
    out = out[out["age"] < 100]
    steps.append(("100 yaş ve üstü (hatalı) silindi", len(out)))
    out = out[out["emp_length"].isna() | (out["emp_length"] <= out["age"] - 14)]
    steps.append(("Yaşla çelişen çalışma süresi silindi", len(out)))
    return out.reset_index(drop=True), steps


def clean(raw):
    return clean_steps(raw)[0]


def artifact_masks(df):
    """Yapay eşik bölgeleri (config.ARTIFACTS). Tablo veya tek başvuru (dict) kabul eder."""
    rent = df["home_ownership"] == "RENT"
    return {"kiraci_oran": rent & (df["loan_amnt"] / df["annual_inc"] >= 0.31),
            "kiraci_tadilat": rent & (df["purpose"] == "HOMEIMPROVEMENT") & (df["annual_inc"] < 48000),
            "dusuk_gelir": df["annual_inc"] < 20000}


def split(df, seed=C.SEED):
    """Tabakalı %70 eğitim, %15 doğrulama, %15 test."""
    train, rest = train_test_split(df, test_size=0.30, random_state=seed, stratify=df["default"])
    valid, test = train_test_split(rest, test_size=0.50, random_state=seed, stratify=rest["default"])
    return train, valid, test

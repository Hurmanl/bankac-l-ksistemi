"""Proje genelindeki sabitler: yollar, değişken listeleri, varsayımlar."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "credit_risk_dataset.csv"
RAW_SHA256 = "b32fa6878cc21181e78cd91ceafeaaa0e48a830fab2acd8ba56fc8879124ab1b"      # satır sonu farkları (Windows/Linux) giderildikten sonraki özet
MODEL_DIR = ROOT / "models"
BUNDLE_FILE = MODEL_DIR / "kredi_risk_bundle.joblib"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"
DB_FILE = ROOT / "data" / "analizler.db"
SEED = 42

# Ham sütun -> projede kullanılan ad
RENAME = {"person_age": "age", "person_income": "annual_inc", "person_home_ownership": "home_ownership",
          "person_emp_length": "emp_length", "loan_intent": "purpose", "loan_grade": "grade", "loan_int_rate": "int_rate",
          "loan_status": "default", "cb_person_default_on_file": "prior_default", "cb_person_cred_hist_length": "credit_history_years"}

# Banka çalışanının girdiği, modele giren alanlar (başvuru anında bilinebilir)
RAW_NUMERIC = ["loan_amnt", "annual_inc", "age", "emp_length", "credit_history_years"]
RAW_CATEGORICAL = {
    "home_ownership": ["MORTGAGE", "RENT", "OWN", "OTHER"],
    "purpose": ["EDUCATION", "MEDICAL", "VENTURE", "PERSONAL", "DEBTCONSOLIDATION", "HOMEIMPROVEMENT"],
    "prior_default": ["N", "Y"],
}
ENGINEERED = ["loan_to_income"]
# Vade veri setinde yoktur: modele girmez, yalnızca taksit hesabında kullanılır
TERMS = [12, 24, 36, 48, 60]
DEFAULT_TERM = 36

# Ekonomik mantık kısıtı: +1 => özellik artarken risk azalamaz, -1 => artarken risk artamaz
MONOTONE = {"loan_amnt": 1, "loan_to_income": 1, "annual_inc": -1, "prior_default=Y": 1}

# Modele ALINMAYAN sütunlar ve gerekçeleri
EXCLUDED = {
    "int_rate": "Faiz, kredi verenin risk değerlendirmesinden sonra belirlenir (sızıntı).",
    "grade": "Kredi verenin risk notu; hedefi dolaylı olarak taşır (sızıntı).",
    "loan_percent_income": "Ham sütun iki basamağa yuvarlanmış; oran tutar ve gelirden yeniden hesaplanır.",
}

# Veri setindeki yapay eşikler: gerçek hayatta beklenmeyecek keskinlikte sınırlar (ölçümler reports/ozet.json içinde)
ARTIFACTS = {
    "kiraci_oran": "Kiracı ve kredi/gelir oranı %31 ve üstü",
    "kiraci_tadilat": "Kiracı, amaç ev tadilatı ve yıllık gelir 48.000 $ altı",
    "dusuk_gelir": "Yıllık gelir 20.000 $ altı",
}

LABELS = {
    "loan_amnt": "Kredi tutarı", "term": "Vade (ay)", "annual_inc": "Yıllık gelir", "age": "Yaş",
    "emp_length": "Çalışma süresi (yıl)", "credit_history_years": "Kredi geçmişi (yıl)",
    "home_ownership": "Konut durumu", "purpose": "Kredi amacı", "prior_default": "Geçmişte ödememe",
    "loan_to_income": "Kredi/gelir oranı",
}
TR_VALUES = {
    "MORTGAGE": "Konut kredili", "RENT": "Kiracı", "OWN": "Ev sahibi", "OTHER": "Diğer",
    "PERSONAL": "İhtiyaç", "EDUCATION": "Eğitim", "MEDICAL": "Sağlık", "VENTURE": "Girişim",
    "HOMEIMPROVEMENT": "Ev tadilatı", "DEBTCONSOLIDATION": "Borç birleştirme", "N": "Yok", "Y": "Var",
}

COST_FN, COST_FP = 3.0, 1.0
DEFAULT_THRESHOLD = COST_FP / (COST_FP + COST_FN)
SCENARIO_THRESHOLDS = {0.10: "Çok temkinli", 1 / 6: "5:1 maliyet varsayımı", 0.20: "4:1 maliyet varsayımı",
                       DEFAULT_THRESHOLD: "3:1 maliyet varsayımı (ana eşik)", 0.30: "En az 70 puan",
                       0.33: "Çalışma defterindeki eşik", 0.40: "Yüksek risk toleransı"}
# Risk sınıfları (inceleme eşiğinden bağımsız): genel temerrüt oranı ~%21,9'un yaklaşık yarısı ve 1,4 katı
RISK_LOW, RISK_HIGH = 0.10, 0.30
SCORE_BASE, SCORE_ODDS, SCORE_PDO, SCORE_MIN, SCORE_MAX = 600, 4.0, 50, 300, 850

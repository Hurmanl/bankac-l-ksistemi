"""Proje genelindeki sabitler: yollar, değişken listeleri, varsayımlar."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "lending_club_loan_two.csv.gz"
RAW_SHA256 = "ab721e30dab1f0dc2c42eed8e5889d0bfa50cbfc77ee5734ba13afffd7c92623"
MODEL_DIR = ROOT / "models"
BUNDLE_FILE = MODEL_DIR / "kredi_risk_bundle.joblib"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"
DB_FILE = ROOT / "data" / "analyses.db"
SEED = 42

# Banka çalışanının girdiği ham alanlar (başvuru anında bilinebilir)
RAW_NUMERIC = ["loan_amnt", "term", "annual_inc", "dti", "emp_length", "credit_history_years",
               "open_acc", "pub_rec", "revol_bal", "revol_util", "total_acc", "mort_acc",
               "pub_rec_bankruptcies"]
RAW_CATEGORICAL = {
    "home_ownership": ["MORTGAGE", "RENT", "OWN", "OTHER"],
    "purpose": ["debt_consolidation", "credit_card", "home_improvement", "other", "major_purchase",
                "small_business", "car", "medical", "moving", "vacation", "house", "wedding",
                "renewable_energy", "educational"],
    "application_type": ["INDIVIDUAL", "JOINT", "DIRECT_PAY"],
}
ENGINEERED = ["loan_to_income", "annual_burden", "revol_to_income", "open_acc_ratio"]

# Ekonomik mantık kısıtı: +1 => özellik artarken risk azalamaz, -1 => artarken risk artamaz
MONOTONE = {"loan_amnt": 1, "loan_to_income": 1, "annual_burden": 1, "dti": 1,
            "revol_to_income": 1, "annual_inc": -1}

# Modele ALINMAYAN sütunlar ve gerekçeleri
EXCLUDED = {
    "int_rate": "Faiz, LendingClub'ın kendi risk değerlendirmesinden sonra belirlenir (sızıntı).",
    "grade": "LendingClub'ın risk notu; hedefi dolaylı olarak taşır (sızıntı).",
    "sub_grade": "Risk notunun alt kırılımı (sızıntı).",
    "installment": "Faizden hesaplanır; faiz bilgisini dolaylı taşır (sızıntı).",
    "loan_status": "Yalnızca hedef değişken olarak kullanılır.",
    "issue_d": "Kredi fonlanınca oluşur; yalnızca zaman bazlı test ve geçmiş uzunluğu hesabı için.",
    "title": "'purpose' ile tekrarlı serbest metin.",
    "emp_title": "Çok yüksek kardinaliteli serbest metin; ayrımcılık vekili olabilir.",
    "address": "Gizlilik/ayrımcılık riski ve posta kodunda yapay sızıntı (bazı kodlar %100 temerrüt).",
    "verification_status": "Gelir doğrulaması kredi verenin iç sürecine bağlıdır; etkisi ayrıca ölçüldü.",
    "initial_list_status": "Platformun listeleme kararı; başvuru bilgisi değildir.",
}

LABELS = {
    "loan_amnt": "Kredi tutarı", "term": "Vade (ay)", "annual_inc": "Yıllık gelir",
    "dti": "Borç/gelir oranı (%)", "emp_length": "Çalışma süresi (yıl)",
    "credit_history_years": "Kredi geçmişi (yıl)", "open_acc": "Açık kredi hesabı",
    "pub_rec": "Olumsuz kamu kaydı", "revol_bal": "Döner kredi bakiyesi",
    "revol_util": "Kredi kullanım oranı (%)", "total_acc": "Toplam kredi hesabı",
    "mort_acc": "Konut kredisi hesabı", "pub_rec_bankruptcies": "İflas kaydı",
    "home_ownership": "Konut durumu", "purpose": "Kredi amacı", "application_type": "Başvuru türü",
    "loan_to_income": "Kredi/gelir oranı", "annual_burden": "Yıllık anapara yükü / gelir",
    "revol_to_income": "Döner bakiye / gelir", "open_acc_ratio": "Açık hesap oranı",
}
TR_VALUES = {
    "MORTGAGE": "Konut kredili", "RENT": "Kiracı", "OWN": "Ev sahibi", "OTHER": "Diğer",
    "debt_consolidation": "Borç birleştirme", "credit_card": "Kredi kartı borcu",
    "home_improvement": "Ev tadilatı", "other": "Diğer", "major_purchase": "Büyük alışveriş",
    "small_business": "Küçük işletme", "car": "Araç", "medical": "Sağlık", "moving": "Taşınma",
    "vacation": "Tatil", "house": "Ev", "wedding": "Düğün",
    "renewable_energy": "Yenilenebilir enerji", "educational": "Eğitim",
    "INDIVIDUAL": "Bireysel", "JOINT": "Ortak", "DIRECT_PAY": "Doğrudan ödeme",
}

COST_FN, COST_FP = 5.0, 1.0
DEFAULT_THRESHOLD = COST_FP / (COST_FP + COST_FN)
SCENARIO_THRESHOLDS = {0.10: "Çok temkinli", DEFAULT_THRESHOLD: "5:1 maliyet varsayımı",
                       0.20: "Temkinli", 0.25: "Alternatif politika",
                       0.30: "İlk PDF'deki örnek", 0.40: "Yüksek risk toleransı"}
# Risk sınıfları (inceleme eşiğinden bağımsız): portföy ortalaması ~%19,6'nın yarısı ve 1,5 katı
RISK_LOW, RISK_HIGH = 0.10, 0.30
SCORE_BASE, SCORE_ODDS, SCORE_PDO, SCORE_MIN, SCORE_MAX = 600, 4.0, 50, 300, 850

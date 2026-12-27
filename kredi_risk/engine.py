"""Karar destek motoru: doğrulama, analiz, what-if, optimizasyon, risk haritası, puan.
Sistem ONAY/RET vermez; yalnızca olasılık, açıklama ve seçenek üretir."""
import numpy as np
import pandas as pd
from . import config as C

REQUIRED = ["loan_amnt", "term", "annual_inc", "dti", "credit_history_years", "open_acc",
            "total_acc", "revol_bal", "pub_rec"]
OPTIONAL = ["emp_length", "revol_util", "mort_acc", "pub_rec_bankruptcies"]
RANGES = {"dti": (0, 100), "emp_length": (0, 10), "credit_history_years": (0, 70), "open_acc": (0, 100),
          "total_acc": (0, 200), "revol_bal": (0, 5_000_000), "revol_util": (0, 150), "pub_rec": (0, 100),
          "mort_acc": (0, 50), "pub_rec_bankruptcies": (0, 20)}


def _missing(v):
    return v is None or (isinstance(v, float) and np.isnan(v))


def validate(app, support):
    """(hatalar, uyarılar) döndürür. Hata varsa tahmin yapılmaz."""
    errors, warnings = [], []
    for f in REQUIRED:
        if _missing(app.get(f)):
            errors.append(f"{C.LABELS[f]} zorunludur.")
    for f in OPTIONAL:
        if _missing(app.get(f)):
            warnings.append(f"{C.LABELS[f]} boş; eğitim verisinin medyanı kullanılacak.")
    for f, values in C.RAW_CATEGORICAL.items():
        if app.get(f) not in values:
            errors.append(f"{C.LABELS[f]} geçersiz veya boş.")
    for f, v in app.items():
        if f in ("loan_amnt", "term", "annual_inc") + tuple(RANGES) and not _missing(v) and not np.isfinite(v):
            errors.append(f"{C.LABELS[f]} sonlu bir sayı olmalıdır.")
    if errors:
        return errors, warnings
    if app["term"] not in (36, 60):
        errors.append("Vade yalnızca 36 veya 60 ay olabilir.")
    if not support["loan_min"] <= app["loan_amnt"] <= support["loan_max"]:
        errors.append(f"Kredi tutarı {support['loan_min']:,.0f} - {support['loan_max']:,.0f} USD aralığında olmalıdır.")
    if app["annual_inc"] <= 0:
        errors.append("Yıllık gelir sıfırdan büyük olmalıdır.")
    for f, (lo, hi) in RANGES.items():
        if not _missing(app.get(f)) and not lo <= app[f] <= hi:
            errors.append(f"{C.LABELS[f]} {lo} ile {hi} arasında olmalıdır.")
    if not errors and app["open_acc"] > app["total_acc"]:
        errors.append("Açık kredi hesabı sayısı toplam hesap sayısından büyük olamaz.")
    if not errors:
        warnings += support_warnings(app, support)
    return errors, warnings


def support_warnings(app, s):
    w = []
    if not s["inc_min"] <= app["annual_inc"] <= s["inc_max"]:
        w.append("Gelir, eğitim verisinin güvenilir aralığı dışında; tahmin ihtiyatla yorumlanmalıdır.")
    if app["loan_amnt"] / app["annual_inc"] > s["lti_max"]:
        w.append("Kredi/gelir oranı eğitim verisinde neredeyse hiç görülmemiş düzeyde; tahmin güvenilir değildir.")
    return w


def supported(df, s):
    return (df["loan_amnt"].between(s["loan_min"], s["loan_max"])
            & df["annual_inc"].between(s["inc_min"], s["inc_max"])
            & (df["loan_amnt"] / df["annual_inc"] <= s["lti_max"]))


def scenario(app, loan_amnt=None, term=None, annual_inc=None):
    """Yeni senaryo üretir ve bağımlı değişkenleri tutarlı günceller.
    DTI mevcut borçlardan hesaplanır: borç sabit kalır, gelir değişince oran ters orantılı değişir."""
    new = dict(app)
    if loan_amnt is not None:
        new["loan_amnt"] = float(loan_amnt)
    if term is not None:
        new["term"] = int(term)
    if annual_inc is not None:
        if annual_inc <= 0:
            raise ValueError("Yıllık gelir sıfırdan büyük olmalıdır.")
        new["annual_inc"] = float(annual_inc)
        new["dti"] = min(100.0, app["dti"] * app["annual_inc"] / annual_inc)
    return new


def points(p):
    """Anlaşılır puan: 100 - ödememe ihtimali (%). Yüksek puan düşük risk."""
    return 100 * (1 - p)


def installment(amount, months, yearly_rate):
    """Eşit taksitli (anüite) aylık ödeme. Faiz yalnızca bu hesapta kullanılır, modele girmez."""
    r = yearly_rate / 100 / 12
    return amount / months if r == 0 else amount * r / (1 - (1 + r) ** -months)


def what_would_help(model, app, typical, min_gain=5.0):
    """Her bilgiyi tek tek daha olağan bir değerle değiştirir; puanı en az min_gain artıranları döndürür.
    typical: gerçek kayıtlardan alınan tipik değerler. Modelin davranışıdır, tavsiye veya nedensellik değildir."""
    tries = []
    amount = typical["loan_to_income"] * app["annual_inc"]
    if app["loan_amnt"] > amount:
        tries.append(("Tutar tipik tutar/gelir oranına inseydi", {"loan_amnt": float(round(amount, -2))}))
    if app["term"] != 36:
        tries.append(("Vade 36 ay olsaydı", {"term": 36}))
    for key, text in (("home_ownership", "Konut durumu en yaygın durum olsaydı"), ("purpose", "Kredi amacı en yaygın amaç olsaydı")):
        if app[key] != typical[key]:
            tries.append((text, {key: typical[key]}))
    if app.get("pub_rec", 0) or app.get("pub_rec_bankruptcies", 0):
        tries.append(("Olumsuz kamu kaydı olmasaydı", {"pub_rec": 0, "pub_rec_bankruptcies": 0}))
    if app.get("emp_length") is not None and app["emp_length"] == app["emp_length"] and app["emp_length"] < typical["emp_length"]:
        tries.append(("Çalışma süresi tipik süre kadar olsaydı", {"emp_length": typical["emp_length"]}))
    if not tries:
        return []
    probs = predict_many(model, [app] + [{**app, **ch} for _, ch in tries])
    now = points(float(probs[0]))
    out = [(text, points(float(p)), points(float(p)) - now) for (text, _), p in zip(tries, probs[1:])]
    return sorted([r for r in out if r[2] >= min_gain], key=lambda r: -r[2])[:3]


def ratios(app):
    inc = app["annual_inc"]
    return {"Kredi/gelir oranı": app["loan_amnt"] / inc,
            "Yıllık anapara yükü / gelir": app["loan_amnt"] * 12 / app["term"] / inc,
            "Borç/gelir oranı": app["dti"] / 100,
            "Döner bakiye / gelir": app["revol_bal"] / inc}


def predict_many(model, apps):
    return model.predict_pd(pd.DataFrame(apps))


def predict_one(model, app):
    return float(predict_many(model, [app])[0])


def risk_class(p):
    return "Düşük" if p < C.RISK_LOW else ("Orta" if p < C.RISK_HIGH else "Yüksek")


def score(p):
    """Puan = 600 + PDO/ln2 * ln(oran/4); oran = (1-p)/p. Odds iki katına çıkınca +50 puan."""
    p = np.clip(p, 1e-6, 1 - 1e-6)
    s = C.SCORE_BASE + C.SCORE_PDO / np.log(2) * np.log((1 - p) / p / C.SCORE_ODDS)
    return np.clip(np.round(s), C.SCORE_MIN, C.SCORE_MAX).astype(int)


def explain(model, app):
    """Özellik bazında log-odds katkıları (pozitif: riski artırır)."""
    phi, base = model.grouped_contributions(pd.DataFrame([app]))
    row = phi.iloc[0]
    out = pd.DataFrame({"feature": row.index, "katki": row.values})
    out["ad"] = out.feature.map(C.LABELS)
    values = dict(app, **{k: v for k, v in zip(
        ["loan_to_income", "annual_burden", "revol_to_income"],
        [ratios(app)["Kredi/gelir oranı"], ratios(app)["Yıllık anapara yükü / gelir"], ratios(app)["Döner bakiye / gelir"]])})
    values["open_acc_ratio"] = app["open_acc"] / max(app["total_acc"], 1)

    def fmt(f):
        v = values.get(f)
        if isinstance(v, str):
            return C.TR_VALUES.get(v, v)
        if _missing(v):
            return "boş"
        # Türkçe biçim: 4.948 $, %44,0, 14,8
        tr = lambda text: text.replace(",", "_").replace(".", ",").replace("_", ".")
        if f in ("loan_to_income", "annual_burden", "revol_to_income", "open_acc_ratio"):
            return tr(f"%{v*100:.1f}")
        if f in ("loan_amnt", "annual_inc", "revol_bal"):
            return tr(f"{v:,.0f} $")
        if f in ("dti", "revol_util"):
            return tr(f"%{v:.1f}")
        return tr(f"{v:g}" if float(v).is_integer() else f"{v:.1f}")
    out["deger"] = out.feature.map(fmt)
    order = out.katki.abs().sort_values(ascending=False).index
    return out.loc[order].reset_index(drop=True), float(base[0])


def sentences(expl, n=5):
    return [f"{r.ad} ({r.deger}), model tahmininde riski {'artıran' if r.katki > 0 else 'azaltan'} yönde etkili "
            f"(log-odds {r.katki:+.2f})." for r in expl.head(n).itertuples()]


def optimize(model, app, support, threshold, amount_min=None, amount_max=None, step=500, terms=(36, 60)):
    """Tüm tutar x vade kombinasyonlarını dener (monotonluk varsaymaz)."""
    amount_min = support["loan_min"] if amount_min is None else amount_min
    amount_max = support["loan_max"] if amount_max is None else amount_max
    if step <= 0 or amount_min <= 0 or amount_min > amount_max or not terms:
        raise ValueError("Arama parametreleri geçersiz: tutar aralığı, adım ve vade seçimini kontrol edin.")
    amounts = np.arange(amount_min, amount_max + 1e-9, step)
    if amounts[-1] < amount_max:
        amounts = np.append(amounts, amount_max)
    apps = [scenario(app, loan_amnt=a, term=t) for t in terms for a in amounts]
    grid = pd.DataFrame(apps)
    grid["pd"] = model.predict_pd(grid)
    grid["destekli"] = supported(grid, support)
    grid["uygun"] = grid.destekli & (grid.pd <= threshold)
    ok = grid[grid.uygun]
    best = None
    by_term = {}
    for t in terms:
        sub = ok[ok.term == t]
        by_term[t] = None if sub.empty else sub.loc[sub.loan_amnt.idxmax(), ["loan_amnt", "pd"]].to_dict()
    if not ok.empty:
        top = ok[ok.loan_amnt == ok.loan_amnt.max()]
        best = top.loc[top.pd.idxmin(), ["loan_amnt", "term", "pd"]].to_dict()
    current = predict_one(model, app)
    return dict(best=best, by_term=by_term, grid=grid[["loan_amnt", "term", "pd", "destekli", "uygun"]],
                tried=len(grid), current_pd=current, requested=app["loan_amnt"], threshold=threshold,
                assumptions=[
                    f"Risk eşiği %{threshold*100:.2f}".replace(".", ",") + "; olasılık kalibre edilmiş modelden gelir.",
                    "Gelir, mevcut borçlar ve kredi geçmişi değişmeden kalır.",
                    "Faiz oranı modele dahil değildir; fiyatlamanın riske etkisi hesaplanmaz.",
                    "Yalnızca eğitim verisinin desteklediği tutar, gelir ve kredi/gelir aralıkları değerlendirilir.",
                    f"Tutar {step:,.0f} USD adımlarla arandı; ara değerler denenmedi.",
                    "Öneri karar desteğidir; nihai karar banka çalışanınındır."])


def heatmap(model, app, support, x, y, nx=30, ny=30):
    """İki değişkenli risk ızgarası. x, y: 'loan_amnt' | 'annual_inc' | 'term'."""
    def axis(name, n):
        if name == "term":
            return np.array([36, 60])
        if name == "loan_amnt":
            return np.linspace(1000, support["loan_max"], n).round(-2)
        lo = max(support["inc_min"], app["annual_inc"] * 0.5)
        hi = min(support["inc_max"], app["annual_inc"] * 2.0)
        if lo >= hi:
            lo, hi = support["inc_min"], support["inc_max"]
        return np.linspace(lo, hi, n).round(-2)
    xs, ys = axis(x, nx), axis(y, ny)
    apps = [scenario(app, **{x: a, y: b}) for b in ys for a in xs]
    grid = pd.DataFrame(apps)
    z = model.predict_pd(grid)
    z = np.where(supported(grid, support), z, np.nan).reshape(len(ys), len(xs))
    return xs, ys, z

"""Karar destek motoru: doğrulama, analiz, what-if, optimizasyon, risk haritası, puan.
Sistem ONAY/RET vermez; yalnızca olasılık, açıklama ve seçenek üretir."""
import numpy as np
import pandas as pd
from . import config as C
from .data import artifact_masks

REQUIRED = ["loan_amnt", "annual_inc", "age", "credit_history_years"]
OPTIONAL = ["emp_length"]
RANGES = {"age": (20, 99), "emp_length": (0, 60), "credit_history_years": (0, 60)}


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
        if f in ("loan_amnt", "annual_inc") + tuple(RANGES) and not _missing(v) and not np.isfinite(v):
            errors.append(f"{C.LABELS[f]} sonlu bir sayı olmalıdır.")
    if errors:
        return errors, warnings
    if app.get("term") not in C.TERMS:
        errors.append("Vade " + ", ".join(map(str, C.TERMS)) + " aydan biri olmalıdır.")
    if not support["loan_min"] <= app["loan_amnt"] <= support["loan_max"]:
        errors.append(f"Kredi tutarı {support['loan_min']:,.0f} - {support['loan_max']:,.0f} $ aralığında olmalıdır.".replace(",", "."))
    if app["annual_inc"] <= 0:
        errors.append("Yıllık gelir sıfırdan büyük olmalıdır.")
    for f, (lo, hi) in RANGES.items():
        if not _missing(app.get(f)) and not lo <= app[f] <= hi:
            errors.append(f"{C.LABELS[f]} {lo} ile {hi} arasında olmalıdır.")
    if not errors and not _missing(app.get("emp_length")) and app["emp_length"] > app["age"] - 14:
        errors.append("Çalışma süresi yaşla uyuşmuyor (en fazla yaş - 14 olabilir).")
    if not errors and app["credit_history_years"] > app["age"]:
        errors.append("Kredi geçmişi yaştan uzun olamaz.")
    if not errors:
        warnings += support_warnings(app, support)
    return errors, warnings


def support_warnings(app, s):
    w = []
    if not s["inc_min"] <= app["annual_inc"] <= s["inc_max"]:
        w.append("Gelir, eğitim verisinin güvenilir aralığı dışında; tahmin ihtiyatla yorumlanmalıdır.")
    if app["loan_amnt"] / app["annual_inc"] > s["lti_max"]:
        w.append("Kredi/gelir oranı eğitim verisinde neredeyse hiç görülmemiş düzeyde; tahmin güvenilir değildir.")
    hit = [C.ARTIFACTS[k] for k, v in artifact_masks(app).items() if v]
    if hit:
        w.append(f"Yapay veri kalıbı: {'; '.join(hit)}. Veri setinde bu gruptaki kayıtların neredeyse tamamı temerrütte görünüyor. "
                 "Buradaki yüksek risk tahmini abartılı olabilir.")
    return w


def supported(df, s):
    return (df["loan_amnt"].between(s["loan_min"], s["loan_max"])
            & df["annual_inc"].between(s["inc_min"], s["inc_max"])
            & (df["loan_amnt"] / df["annual_inc"] <= s["lti_max"]))


def scenario(app, loan_amnt=None, annual_inc=None, term=None, home_ownership=None):
    """Yeni senaryo üretir. Kredi/gelir oranı her tahminde tutar ve gelirden yeniden hesaplanır.
    Vade modele girmez; yalnızca taksit hesabını etkiler."""
    new = dict(app)
    if loan_amnt is not None:
        new["loan_amnt"] = float(loan_amnt)
    if term is not None:
        new["term"] = int(term)
    if home_ownership is not None:
        new["home_ownership"] = home_ownership
    if annual_inc is not None:
        if annual_inc <= 0:
            raise ValueError("Yıllık gelir sıfırdan büyük olmalıdır.")
        new["annual_inc"] = float(annual_inc)
    return new


def points(p):
    """Anlaşılır puan: 100 - ödememe ihtimali (%). Yüksek puan düşük risk."""
    return 100 * (1 - p)


def installment(amount, months, yearly_rate):
    """Eşit taksitli (anüite) aylık ödeme. Faiz yalnızca bu hesapta kullanılır, modele girmez."""
    r = yearly_rate / 100 / 12
    return amount / months if r == 0 else amount * r / (1 - (1 + r) ** -months)


def payment_plan(amount, months, yearly_rate):
    """Taksit, toplam geri ödeme ve toplam faiz. Vergi, sigorta ve dosya masrafı dahil değildir."""
    monthly = installment(amount, months, yearly_rate)
    return dict(monthly=monthly, total=monthly * months, interest=monthly * months - amount)


def what_would_help(model, app, typical, min_gain=5.0):
    """Her bilgiyi tek tek daha olağan bir değerle değiştirir; puanı en az min_gain artıranları döndürür.
    typical: gerçek kayıtlardan alınan tipik değerler. Modelin davranışıdır, tavsiye veya nedensellik değildir."""
    tries = []
    amount = typical["loan_to_income"] * app["annual_inc"]
    if app["loan_amnt"] > amount:
        tries.append(("Tutar tipik tutar/gelir oranına inseydi", {"loan_amnt": float(round(amount, -2))}))
    if app["home_ownership"] not in ("OWN", "MORTGAGE"):
        tries.append(("Ev sahibi olsaydı", {"home_ownership": "OWN"}))
    if app["prior_default"] == "Y":
        tries.append(("Geçmişte ödememe olmasaydı", {"prior_default": "N"}))
    if not _missing(app.get("emp_length")) and app["emp_length"] < typical["emp_length"]:
        tries.append(("Çalışma süresi tipik süre kadar olsaydı", {"emp_length": typical["emp_length"]}))
    if not tries:
        return []
    probs = predict_many(model, [app] + [{**app, **ch} for _, ch in tries])
    now = points(float(probs[0]))
    out = [(text, points(float(p)), points(float(p)) - now) for (text, _), p in zip(tries, probs[1:])]
    return sorted([r for r in out if r[2] >= min_gain], key=lambda r: -r[2])[:3]


def ratios(app):
    return {"Kredi/gelir oranı": app["loan_amnt"] / app["annual_inc"]}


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
    values = dict(app, loan_to_income=app["loan_amnt"] / app["annual_inc"])

    def fmt(f):
        v = values.get(f)
        if isinstance(v, str):
            return C.TR_VALUES.get(v, v)
        if _missing(v):
            return "boş"
        # Türkçe biçim: 4.948 $, %44,0, 14,8
        tr = lambda text: text.replace(",", "_").replace(".", ",").replace("_", ".")
        if f == "loan_to_income":
            return tr(f"%{v*100:.1f}")
        if f in ("loan_amnt", "annual_inc"):
            return tr(f"{v:,.0f} $")
        return tr(f"{v:g}" if float(v).is_integer() else f"{v:.1f}")
    out["deger"] = out.feature.map(fmt)
    order = out.katki.abs().sort_values(ascending=False).index
    return out.loc[order].reset_index(drop=True), float(base[0])


def sentences(expl, n=5):
    return [f"{r.ad} ({r.deger}), model tahmininde riski {'artıran' if r.katki > 0 else 'azaltan'} yönde etkili "
            f"(log-odds {r.katki:+.2f}).".replace(f"{r.katki:+.2f}", f"{r.katki:+.2f}".replace(".", ",")) for r in expl.head(n).itertuples()]


def optimize(model, app, support, threshold, amount_min=None, amount_max=None, step=500):
    """Tüm tutarları tek tek dener (monotonluk varsaymaz) ve eşiği aşmayan en yükseğini bulur."""
    amount_min = support["loan_min"] if amount_min is None else amount_min
    amount_max = support["loan_max"] if amount_max is None else amount_max
    if step <= 0 or amount_min <= 0 or amount_min > amount_max:
        raise ValueError("Arama parametreleri geçersiz: tutar aralığını ve adımı kontrol edin.")
    amounts = np.arange(amount_min, amount_max + 1e-9, step)
    if amounts[-1] < amount_max:
        amounts = np.append(amounts, amount_max)
    grid = pd.DataFrame([scenario(app, loan_amnt=a) for a in amounts])
    grid["pd"] = model.predict_pd(grid)
    grid["destekli"] = supported(grid, support)
    grid["uygun"] = grid.destekli & (grid.pd <= threshold)
    ok = grid[grid.uygun]
    best = None if ok.empty else ok.loc[ok.loan_amnt.idxmax(), ["loan_amnt", "pd"]].to_dict()
    return dict(best=best, grid=grid[["loan_amnt", "pd", "destekli", "uygun"]], tried=len(grid),
                current_pd=predict_one(model, app), requested=app["loan_amnt"], threshold=threshold,
                assumptions=[
                    f"Risk eşiği %{threshold*100:.2f}".replace(".", ",") + "; olasılık kalibre edilmiş modelden gelir.",
                    "Gelir, konut durumu ve kredi geçmişi değişmeden kalır.",
                    "Vade ve faiz veri setinden gelmez; riski etkilemez, yalnızca taksit hesabında kullanılır.",
                    "Yalnızca eğitim verisinin desteklediği tutar, gelir ve kredi/gelir aralıkları değerlendirilir.",
                    f"Tutar {step:,.0f} $ adımlarla arandı; ara değerler denenmedi.".replace(",", "."),
                    "Öneri karar desteğidir; nihai karar banka çalışanınındır."])


def heatmap(model, app, support, x, y, nx=30, ny=30):
    """İki değişkenli risk ızgarası. x, y: 'loan_amnt' | 'annual_inc' | 'home_ownership'."""
    def axis(name, n):
        if name == "home_ownership":
            return np.array(["OWN", "MORTGAGE", "RENT"])      # 'Diğer' grubu çok küçük (107 kayıt)
        if name == "loan_amnt":
            return np.linspace(1000, support["loan_max"], n).round(-2)
        lo = max(support["inc_min"], app["annual_inc"] * 0.5)
        hi = min(support["inc_max"], app["annual_inc"] * 2.0)
        if lo >= hi:
            lo, hi = support["inc_min"], support["inc_max"]
        return np.linspace(lo, hi, n).round(-2)
    xs, ys = axis(x, nx), axis(y, ny)
    grid = pd.DataFrame([scenario(app, **{x: a, y: b}) for b in ys for a in xs])
    z = model.predict_pd(grid)
    z = np.where(supported(grid, support), z, np.nan).reshape(len(ys), len(xs))
    return xs, ys, z

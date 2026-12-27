"""Ana modelin (web arayüzündeki XGBoost) rapor ve sunumda kullanılan bütün sayı ve grafikleri.
Çalıştırma: python -m scripts.analiz   ->  reports/ana_model.json, reports/figures/a*.png"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xgboost as xgb
from matplotlib.colors import ListedColormap
from sklearn import metrics as M
from sklearn.calibration import calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import Pipeline
from kredi_risk import config as C, montecarlo
from web import api
from web.egit import KOK, SABIT_ESIK, SUTUNLAR, model_kur, veri_hazirla

NAVY, BLUE, GREEN, ORANGE, RED = "#0F1F3D", "#2563EB", "#059669", "#EA580C", "#DC2626"
RENK = {"Lojistik Regresyon": ORANGE, "Random Forest": GREEN, "XGBoost": BLUE}
AD = {"yas": "Yaş", "yillik_gelir": "Yıllık gelir", "ev_sahipligi": "Ev sahipliği", "calisma_suresi": "Çalışma süresi", "kredi_amaci": "Kredi amacı",
      "kredi_notu": "Kredi notu", "kredi_tutari": "Kredi tutarı", "kredi_gelir_orani": "Kredi/gelir oranı", "gecmis_temerrut": "Geçmiş temerrüt",
      "kredi_gecmisi_yili": "Kredi geçmişi"}
AYSE = dict(yas=27, yillik_gelir=48000, ev_sahipligi="RENT", calisma_suresi=3, kredi_amaci="PERSONAL", kredi_notu="B", gecmis_temerrut="N", kredi_gecmisi_yili=5)
ORNEK2 = {**AYSE, "ev_sahipligi": "MORTGAGE", "kredi_notu": "D"}
T = np.round(np.linspace(.10, .90, 81), 2)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.grid": True, "grid.color": "#E2E8F0", "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})


def kaydet(ad, baslik=None):
    if baslik:
        plt.title(baslik, fontweight="bold", color=NAVY)
    plt.tight_layout(); plt.savefig(C.FIG_DIR / f"{ad}.png", dpi=150); plt.close("all")


def olc(y, p, t):
    tn, fp, fn, tp = map(int, M.confusion_matrix(y, p >= t, labels=[0, 1]).ravel())
    return dict(esik=float(t), tn=tn, fp=fp, fn=fn, tp=tp, precision=tp / max(tp + fp, 1), recall=tp / (tp + fn), f1=2 * tp / (2 * tp + fp + fn),
                accuracy=(tp + tn) / len(y), roc_auc=float(M.roc_auc_score(y, p)), pr_auc=float(M.average_precision_score(y, p)),
                brier=float(M.brier_score_loss(y, p)), log_loss=float(M.log_loss(y, p)), maliyet=3 * fn + fp, isaretlenen=(tp + fp) / len(y))


def maliyet(y, p, c):
    return np.array([((p < t) & (y == 1)).sum() * c + ((p >= t) & (y == 0)).sum() for t in T])


def tahmin(musteri, tutarlar):
    tutarlar = np.atleast_1d(np.asarray(tutarlar, float))
    d = pd.DataFrame([{**musteri, "kredi_tutari": t, "kredi_gelir_orani": round(t / musteri["yillik_gelir"], 4)} for t in tutarlar])
    return api.MODEL.predict_proba(d[api.SUTUNLAR])[:, 1]


def katkilar(X):
    """TreeSHAP katkıları (log-odds), özgün özellik bazında toplanmış."""
    prep, est = api.MODEL.named_steps["prep"], api.MODEL.named_steps["model"]
    Z = prep.transform(X); Z = Z.toarray() if hasattr(Z, "toarray") else Z
    raw = est.get_booster().predict(xgb.DMatrix(Z), pred_contribs=True)
    ozgun = [next(a for a in sorted(AD, key=len, reverse=True) if n.split("__")[1].startswith(a)) for n in prep.get_feature_names_out()]
    return pd.DataFrame(raw[:, :-1], columns=ozgun).T.groupby(level=0).sum().T, raw[:, -1]


def main():
    Xtr, Xte, ytr, yte = veri_hazirla(); y = yte.to_numpy(); F = {}
    prep = lambda: model_kur(Xtr).named_steps["prep"]
    lr = Pipeline([("prep", prep()), ("model", LogisticRegression(max_iter=1000, random_state=42))]).fit(Xtr, ytr)
    rf = Pipeline([("prep", prep()), ("model", RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=42))]).fit(Xtr, ytr)
    P = {"Lojistik Regresyon": lr.predict_proba(Xte)[:, 1], "Random Forest": rf.predict_proba(Xte)[:, 1], "XGBoost": api.MODEL.predict_proba(Xte)[:, 1]}
    p = P["XGBoost"]
    F["n"] = dict(egitim=len(Xtr), test=len(Xte), toplam=len(Xtr) + len(Xte), temerrut=float(pd.concat([ytr, yte]).mean()))
    F["modeller"] = {n: dict(e33=olc(y, q, .33), e50=olc(y, q, .5)) for n, q in P.items()}

    # Eşik: defterdeki seçim (test) ve yalnız eğitim verisiyle (5 katlı çapraz doğrulama) kontrolü
    kf = StratifiedKFold(5, shuffle=True, random_state=42)
    oof = cross_val_predict(model_kur(Xtr), Xtr, ytr, cv=kf, method="predict_proba")[:, 1]
    cv = [float(M.roc_auc_score(ytr.iloc[b], oof[b])) for _, b in kf.split(Xtr, ytr)]
    F["cv"] = dict(ortalama=float(np.mean(cv)), std=float(np.std(cv, ddof=1)))
    F["esik"] = []
    for c in (1, 3, 4):
        a, b = maliyet(y, p, c), maliyet(ytr.to_numpy(), oof, c); i, j = int(a.argmin()), int(b.argmin())
        F["esik"].append(dict(oran=f"{c}:1", test_esik=float(T[i]), test_maliyet=int(a[i]), cv_esik=float(T[j]), cv_esigin_test_maliyeti=int(a[j]), **{k: v for k, v in olc(y, p, T[i]).items() if k in ("recall", "precision", "fn", "fp")}))
    F["esik_tablo"] = [olc(y, p, t) for t in (.10, .20, .25, .33, .40, .50)]
    plt.figure(figsize=(9, 4.5)); plt.plot(T, maliyet(y, p, 3), color=BLUE, label="Test verisi"); plt.axvline(.33, color=RED, ls="--", label="Seçilen eşik %33")
    plt.plot(T, maliyet(ytr.to_numpy(), oof, 3) * len(yte) / len(ytr), color=ORANGE, ls=":", label="Eğitim verisi (5 katlı, ölçeklenmiş)")
    plt.xlabel("Karar eşiği"); plt.ylabel("Ceza puanı (3 × kaçan + yanlış alarm)"); plt.legend(); kaydet("a05_esik", "Eşik ve maliyet (3:1)")

    # Deneyler: kredi notu ve faiz oranı
    def dene(ekle=None, cikar=()):
        A, B = Xtr.drop(columns=list(cikar)), Xte.drop(columns=list(cikar))
        if ekle is not None:
            A, B = A.assign(faiz_orani=ekle.loc[A.index]), B.assign(faiz_orani=ekle.loc[B.index])
        return olc(y, model_kur(A).fit(A, ytr).predict_proba(B)[:, 1], .33)
    raw = pd.read_csv(C.RAW_FILE).rename(columns=SUTUNLAR).drop_duplicates(); raw = raw[raw.yas < 100]
    raw = raw[raw.calisma_suresi.isna() | ((raw.calisma_suresi < 60) & (raw.calisma_suresi <= raw.yas - 14))].reset_index(drop=True)
    F["deney"] = {"ana": olc(y, p, .33), "notsuz": dene(cikar=("kredi_notu",)), "faizli": dene(raw.faiz_orani), "yassiz": dene(cikar=("yas",))}
    F["not_temerrut"] = raw.groupby("kredi_notu").temerrut.mean().to_dict()

    # Yapay eşikler
    kira = Xte.ev_sahipligi.eq("RENT"); k1 = (kira & (Xte.kredi_tutari / Xte.yillik_gelir >= .31)).to_numpy()
    k3 = k1 | (kira & Xte.kredi_amaci.eq("HOMEIMPROVEMENT") & (Xte.yillik_gelir < 48000)).to_numpy() | (Xte.yillik_gelir < 20000).to_numpy()
    F["yapay"] = {n: dict(n=int(g.sum()), temerrut=float(y[g].mean()), **olc(y[g], p[g], .33)) for n, g in (("hepsi", np.ones(len(y), bool)), ("kural1_haric", ~k1), ("uc_grup_haric", ~k3))}
    F["yas_gruplari"] = []
    for n, lo, hi in (("20-25", 20, 25), ("26-35", 26, 35), ("36 ve üstü", 36, 99)):
        g = Xte.yas.between(lo, hi).to_numpy(); o = olc(y[g], p[g], .33)
        F["yas_gruplari"].append(dict(grup=n, n=int(g.sum()), temerrut=float(y[g].mean()), ort_pd=float(p[g].mean()), yanlis_alarm=o["fp"] / (o["fp"] + o["tn"]), recall=o["recall"]))

    # Model grafikleri
    plt.figure(figsize=(7, 5.3))
    for n, q in P.items():
        a, b, _ = M.roc_curve(y, q); plt.plot(a, b, color=RENK[n], label=f"{n} ({M.roc_auc_score(y, q):.3f})".replace("0.", "0,"))
    plt.plot([0, 1], [0, 1], "k--", lw=1); plt.xlabel("Yanlış pozitif oranı"); plt.ylabel("Doğru pozitif oranı"); plt.legend(title="ROC-AUC"); kaydet("a01_roc", "ROC eğrisi (test)")
    plt.figure(figsize=(7, 5.3))
    for n, q in P.items():
        a, b, _ = M.precision_recall_curve(y, q); plt.plot(b, a, color=RENK[n], label=f"{n} ({M.average_precision_score(y, q):.3f})".replace("0.", "0,"))
    plt.axhline(y.mean(), color="k", ls="--", lw=1); plt.xlabel("Recall"); plt.ylabel("Precision"); plt.legend(title="PR-AUC"); kaydet("a02_pr", "Precision-Recall eğrisi (test)")
    plt.figure(figsize=(7, 5.3))
    for n, q in P.items():
        o, t = calibration_curve(y, q, n_bins=10, strategy="quantile"); plt.plot(t, o, marker="o", color=RENK[n], label=n)
        if n == "XGBoost": F["kalibrasyon"] = [[float(a), float(b)] for a, b in zip(t, o)]
    plt.plot([0, 1], [0, 1], "k--", lw=1); plt.xlabel("Tahmin edilen olasılık"); plt.ylabel("Gözlenen temerrüt oranı"); plt.legend(); kaydet("a03_kalibrasyon", "Kalibrasyon (test)")
    fig, ax = plt.subplots(1, 3, figsize=(12, 4))
    for a, (n, m_) in zip(ax, F["modeller"].items()):
        e = m_["e33"]; mat = np.array([[e["tn"], e["fp"]], [e["fn"], e["tp"]]]); a.imshow(mat, cmap="Blues"); a.grid(False); a.set_title(n, fontweight="bold", color=NAVY)
        for i in range(2):
            for j in range(2): a.text(j, i, f"{mat[i, j]:,}".replace(",", "."), ha="center", va="center", fontsize=15, color="white" if mat[i, j] > mat.max() / 2 else NAVY)
        a.set_xticks([0, 1], ["UYGUN", "RİSKLİ"]); a.set_yticks([0, 1], ["Ödedi", "Temerrüt"])
    kaydet("a04_karisiklik")

    # Açıklama
    phi, taban = katkilar(Xte); onem = phi.abs().mean().sort_values()
    F["onem"] = [[AD[i], float(v)] for i, v in onem[::-1].items()]
    plt.figure(figsize=(9, 4.6)); plt.barh([AD[i] for i in onem.index], onem.values, color=BLUE); plt.xlabel("Ortalama |SHAP| (log-odds)"); kaydet("a06_onem", "Hangi bilgi tahmini ne kadar etkiliyor?")
    for no, (ad, m_) in enumerate((("ayse", AYSE), ("ornek2", ORNEK2))):
        d = pd.DataFrame([{**m_, "kredi_tutari": 15000.0, "kredi_gelir_orani": round(15000 / m_["yillik_gelir"], 4)}])[api.SUTUNLAR]
        ph, t0 = katkilar(d); s = ph.iloc[0].sort_values(key=abs, ascending=False)
        deger = {**{k: str(v) for k, v in m_.items()}, "yillik_gelir": "48.000 $", "kredi_tutari": "15.000 $", "kredi_gelir_orani": "%31,25", "ev_sahipligi": {"RENT": "Kira", "MORTGAGE": "İpotekli"}[m_["ev_sahipligi"]],
                 "kredi_amaci": "İhtiyaç", "gecmis_temerrut": "Yok", "calisma_suresi": "3 yıl", "kredi_gecmisi_yili": "5 yıl"}
        tutar = np.arange(500, 35001, 100); q = tahmin(m_, tutar); uygun = tutar[q < SABIT_ESIK]
        F[ad] = dict(taban=float(t0[0]), toplam=float(t0[0] + s.sum()), pd=float(tahmin(m_, 15000)[0]), katki=[[AD[k], deger[k], float(v)] for k, v in s.items()],
                     senaryo=[dict(tutar=t, pd=float(tahmin(m_, t)[0]), **api.taksit_hesapla(t, 36, 24)) for t in (15000, 12000, 9000)],
                     en_yuksek=int(uygun.max()), en_yuksek_pd=float(q[tutar == uygun.max()][0]), denenen=len(tutar))
        if no == 0:
            z = s[::-1]; plt.figure(figsize=(9, 4.8)); plt.barh([f"{AD[k]} = {deger[k]}" for k in z.index], z.values, color=[RED if v > 0 else GREEN for v in z.values]); plt.axvline(0, color=NAVY, lw=1)
            plt.xlabel("Katkı (log-odds): sağ riski artırır, sol azaltır"); kaydet("a07_ornek", "Ayşe Y. örneği: 15.000 $ talebin nedenleri")
    X1 = lr.named_steps["prep"].transform(pd.DataFrame([{**AYSE, "kredi_tutari": 15000.0, "kredi_gelir_orani": .3125}])[api.SUTUNLAR]); b = lr.named_steps["model"]
    X1 = X1.toarray() if hasattr(X1, "toarray") else X1; z = float(b.intercept_[0] + (X1 @ b.coef_[0])[0])
    isim = [n.split("__")[1] for n in lr.named_steps["prep"].get_feature_names_out()]
    F["lr"] = dict(b0=float(b.intercept_[0]), z=z, p=float(1 / (1 + np.exp(-z))), katsayi=sorted([[n, float(v)] for n, v in zip(isim, b.coef_[0])], key=lambda r: -abs(r[1]))[:8])
    plt.figure(figsize=(9, 4.6)); tutar = np.arange(500, 35001, 100)
    for ad, m_, c in (("Kira, not B (Ayşe Y.)", AYSE, BLUE), ("İpotekli, not D", ORNEK2, ORANGE)): plt.plot(tutar, tahmin(m_, tutar) * 100, color=c, label=ad)
    plt.axhline(33, color=RED, ls="--", label="Eşik %33"); plt.xlabel("Kredi tutarı ($)"); plt.ylabel("PD (%)"); plt.legend(); kaydet("a08_tutar", "Tutar değişirse risk (yıllık gelir 48.000 $)")
    # Risk haritası
    ta, ge = np.linspace(1000, 35000, 60), np.linspace(20000, 100000, 60); fig, ax = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for a, (ad, m_) in zip(ax, (("Kira, not B", AYSE), ("İpotekli, not D", ORNEK2))):
        d = pd.DataFrame([{**m_, "yillik_gelir": g, "kredi_tutari": t, "kredi_gelir_orani": round(t / g, 4)} for g in ge for t in ta]); q = api.MODEL.predict_proba(d[api.SUTUNLAR])[:, 1]
        q = np.where(d.kredi_gelir_orani > .83, np.nan, q).reshape(60, 60); im = a.pcolormesh(ta / 1000, ge / 1000, q * 100, cmap="RdYlGn_r", vmin=0, vmax=100, shading="nearest")
        a.contour(ta / 1000, ge / 1000, np.nan_to_num(q, nan=1), levels=[.33], colors=NAVY, linewidths=2); a.plot(15, 48, "*", ms=16, color="white", mec=NAVY); a.set_title(ad, fontweight="bold", color=NAVY); a.set_xlabel("Kredi tutarı (bin $)"); a.grid(False)
    ax[0].set_ylabel("Yıllık gelir (bin $)"); fig.colorbar(im, ax=ax, label="PD (%)"); plt.savefig(C.FIG_DIR / "a09_harita.png", dpi=150, bbox_inches="tight"); plt.close()
    # Tutarlılık ve portföy
    Z = Xte.copy(); Z["kredi_tutari"] = (Z.kredi_tutari * .8).round(); Z["kredi_gelir_orani"] = (Z.kredi_tutari / Z.yillik_gelir).round(4); q = api.MODEL.predict_proba(Z)[:, 1]
    F["tutarsiz"] = dict(oran=float((q - p > .01).mean()), donen=int(((p < .33) & (q >= .33)).sum()))
    s = pd.DataFrame(dict(pd=p, t=Xte.kredi_tutari.to_numpy())).sample(1000, random_state=42)
    mc = lambda r, k=1.0: {a: v for a, v in montecarlo.simulate(s.pd, s.t, .45, 10000, r, 42, k).items() if a != "losses"}
    F["mc"] = {"Bağımsız (ρ=0)": mc(0), "ρ=0,10": mc(.1), "PD ×1,5, ρ=0,10": mc(.1, 1.5), "PD ×2, ρ=0,10": mc(.1, 2.0)}
    (KOK / "reports" / "ana_model.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf-8")
    return F


if __name__ == "__main__":
    F = main(); print(json.dumps({k: v for k, v in F.items() if k not in ("kalibrasyon",)}, ensure_ascii=False, default=lambda v: float(v))[:9500])

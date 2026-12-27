"""14 keşifsel grafik + model grafikleri. Yorumlardaki sayılar doğrudan veriden hesaplanır.
Çalıştırma:  python -m scripts.eda"""
import json
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.model_selection import train_test_split
import shap
from kredi_risk import config as C
from kredi_risk.data import load_raw, clean, split, artifact_masks
from kredi_risk.model import load_bundle

NAVY, BLUE, GREEN, ORANGE, RED = "#0F172A", "#2563EB", "#10B981", "#F59E0B", "#EF4444"
sns.set_theme(style="whitegrid", font="DejaVu Sans")
notes = []


def tr_numbers(t):
    """55,000 USD -> 55.000 $ ve 0.32 -> 0,32"""
    t = re.sub(r"\d{1,3}(?:,\d{3})+", lambda m: m[0].replace(",", "\0"), t)
    t = re.sub(r"(?<=\d)\.(?=\d{2}\b(?!\d))", ",", t)
    return t.replace("\0", ".").replace(" USD", " $")


def save(name, title, comment):
    plt.title(title, fontweight="bold", color=NAVY) if len(plt.gcf().axes) == 1 else plt.suptitle(title, fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(C.FIG_DIR / f"{name}.png", dpi=150)
    plt.close("all")
    notes.append(dict(file=f"{name}.png", title=title, comment=tr_numbers(comment)))


def pct(x):
    return f"%{x*100:.1f}".replace(".", ",")


def dec3(x):
    return f"{x:.3f}".replace(".", ",")


def rate_plot(series, y, name, title, xlabel, comment_fn, labels=None, order=None, rot=0):
    g = y.groupby(series, observed=True).agg(["mean", "size"])
    if order is not None:
        g = g.reindex(order)
    plt.figure(figsize=(9, 4.8))
    x = [str(labels.get(i, i)) if labels else str(i) for i in g.index]
    bars = plt.bar(x, g["mean"] * 100, color=BLUE)
    plt.axhline(y.mean() * 100, color=RED, ls="--", label=f"Genel ortalama {pct(y.mean())}")
    for b, v in zip(bars, g["mean"]):
        plt.text(b.get_x() + b.get_width() / 2, v * 100 + .3, pct(v), ha="center", fontsize=8)
    plt.xticks(rotation=rot, ha="right" if rot else "center")
    plt.ylabel("Temerrüt oranı (%)"); plt.xlabel(xlabel); plt.legend()
    hi, lo = g["mean"].idxmax(), g["mean"].idxmin()
    L = (lambda i: labels.get(i, i)) if labels else (lambda i: i)
    save(name, title, comment_fn(str(L(hi)), pct(g["mean"][hi]), str(L(lo)), pct(g["mean"][lo])))


def quintiles(s):
    q = pd.qcut(s, 5)
    cats = q.cat.categories
    fmt = lambda v: f"{v:,.0f}" if abs(v) >= 100 else f"{v:.2f}"
    return q.cat.rename_categories([f"{fmt(c.left)}-{fmt(c.right)}" for c in cats])


def main():
    C.FIG_DIR.mkdir(parents=True, exist_ok=True)
    raw = load_raw()
    df = clean(raw)
    train = train_test_split(df, test_size=.2, random_state=42, stratify=df.default)[0]          # ilişki analizleri test setine bakmadan, eğitim verisinde yapılır
    y = train["default"]

    plt.figure(figsize=(7, 4.5))
    v = df.default.value_counts().sort_index()
    plt.bar(["Ödedi (0)", "Temerrüt (1)"], v.values, color=[GREEN, RED])
    for i, n in enumerate(v.values):
        plt.text(i, n, f"{n:,} ({pct(n/len(df))})", ha="center", va="bottom")
    save("01_temerrut_dagilimi", "Temerrüt dağılımı",
         f"Veri dengesizdir: kredilerin {pct(df.default.mean())} kadarı temerrüde düşmüştür. 'Herkes öder' diyen boş bir model "
         f"{pct(1-df.default.mean())} doğruluk alır; bu yüzden accuracy tek başına kullanılmamalıdır.")

    plt.figure(figsize=(9, 4.5))
    cap = df.annual_inc.quantile(.99)
    plt.hist(df.annual_inc.clip(upper=cap), bins=60, color=BLUE); plt.xlabel("Yıllık gelir (USD, %99'da kırpılmış)")
    save("02_gelir_dagilimi", "Gelir dağılımı",
         f"Gelir sağa çarpıktır: medyan {df.annual_inc.median():,.0f} USD, ortalama {df.annual_inc.mean():,.0f} USD, "
         f"en yüksek {df.annual_inc.max():,.0f} USD. Uç değerlerin etkisi eğitimden öğrenilen kırpma ile sınırlanır.")

    plt.figure(figsize=(9, 4.5)); plt.hist(df.loan_amnt, bins=40, color=BLUE); plt.xlabel("Kredi tutarı (USD)")
    save("03_kredi_tutari", "Kredi tutarı dağılımı",
         f"Tutarlar {df.loan_amnt.min():,.0f}-{df.loan_amnt.max():,.0f} USD arasındadır, medyan {df.loan_amnt.median():,.0f} USD. "
         "Yuvarlak tutarlarda yığılma vardır. Sistem bu aralığın dışında öneri üretmez.")

    rate_plot(train.prior_default, y, "04_gecmis_odememe", "Geçmişte ödememe ve temerrüt ilişkisi", "Geçmişte ödememe kaydı",
              lambda h, hv, l, lv: f"Kaydı olanlarda temerrüt {hv}, olmayanlarda {lv}. Başvuru anında bilinen en güçlü geçmiş bilgisidir.", labels=C.TR_VALUES)
    rate_plot(quintiles(train.annual_inc), y, "05_gelir_temerrut", "Gelir ve temerrüt ilişkisi", "Gelir dilimi (USD)",
              lambda h, hv, l, lv: f"En yüksek temerrüt {h} diliminde ({hv}), en düşük {l} diliminde ({lv}). Gelir arttıkça risk azalma eğilimindedir.")
    rate_plot(quintiles(train.loan_amnt), y, "06_tutar_temerrut", "Kredi tutarı ve temerrüt ilişkisi", "Tutar dilimi (USD)",
              lambda h, hv, l, lv: f"Temerrüt oranı {l} diliminde {lv}, {h} diliminde {hv}. Büyük tutarlar daha riskli görünür; bu tek değişkenli ilişki nedensellik kanıtı değildir.")
    lti = train.loan_amnt / train.annual_inc
    rate_plot(quintiles(lti), y, "07_kredi_gelir", "Kredi/gelir oranı ve temerrüt ilişkisi", "Kredi/gelir dilimi",
              lambda h, hv, l, lv: f"Kredi/gelir oranı yükseldikçe temerrüt belirgin artar ({l}: {lv}; {h}: {hv}). What-if analizinin temel mekanizmasıdır.")
    m = artifact_masks(df)
    lt = (df.loan_amnt / df.annual_inc)
    bins = pd.cut(lt, np.arange(0, .62, .02))
    plt.figure(figsize=(9, 4.8))
    for home, col in (("RENT", RED), ("MORTGAGE", BLUE), ("OWN", GREEN)):
        g = df[df.home_ownership == home].groupby(bins, observed=True).default.agg(["mean", "size"])
        g = g[g["size"] >= 15]
        plt.plot([i.mid for i in g.index], g["mean"] * 100, marker="o", ms=4, color=col, label=C.TR_VALUES[home])
    plt.axvline(.31, color=NAVY, ls="--", lw=1, label="%31 sınırı"); plt.xlabel("Kredi/gelir oranı"); plt.ylabel("Temerrüt oranı (%)"); plt.legend()
    save("08_yapay_esik", "Kiracılarda yapay kredi/gelir eşiği",
         f"Kredi/gelir oranı %31 ve üstü olan {int(m['kiraci_oran'].sum()):,} kiracının tamamı temerrüttür; bu sınırın altında oran "
         f"{pct(df.default[(df.home_ownership == 'RENT') & (lt < .31)].mean())}. ".replace(",", ".", 1) +
         "Gerçek davranış böyle keskin bir basamak oluşturmaz; bu, verinin üretiminden veya işlenmesinden gelen yapay bir kurala işaret eder.")
    rate_plot(pd.cut(train.emp_length.fillna(-1), [-2, -.5, 0, 2, 5, 10, 60], labels=["Boş", "0", "1-2", "3-5", "6-10", "10+"]), y, "09_calisma_suresi", "Çalışma süresi ve temerrüt ilişkisi", "Çalışma süresi (yıl)",
              lambda h, hv, l, lv: f"En yüksek oran '{h}' grubunda ({hv}), en düşük '{l}' grubunda ({lv}). Çalışma süresi arttıkça risk azalma eğilimindedir; bilginin boş olması da risk işaretidir.")
    hr = y.groupby(train.home_ownership).mean()
    rate_plot(train.home_ownership, y, "10_konut", "Konut sahipliği ve temerrüt ilişkisi", "Konut durumu",
              lambda h, hv, l, lv: f"Kiracılarda temerrüt {pct(hr['RENT'])}, ev sahiplerinde {pct(hr['OWN'])}, konut kredililerde {pct(hr['MORTGAGE'])}. "
                                   "'Diğer' grubu çok küçük olduğundan yorumlanmamalıdır.", labels=C.TR_VALUES)
    rate_plot(train.purpose, y, "11_kredi_amaci", "Kredi kullanım amacı analizi", "Amaç",
              lambda h, hv, l, lv: f"En riskli amaç '{h}' ({hv}), en az riskli '{l}' ({lv}).", labels=C.TR_VALUES, rot=20)

    num = train[C.RAW_NUMERIC + ["default"]].assign(loan_to_income=train.loan_amnt / train.annual_inc)
    corr = num.rename(columns={**C.LABELS, "default": "Temerrüt"}).corr(method="spearman")
    plt.figure(figsize=(8.5, 7))
    sns.heatmap(corr, cmap="RdBu_r", vmin=-1, vmax=1, annot=True, fmt=".2f", annot_kws={"size": 9})
    pairs = corr.where(np.triu(np.ones(corr.shape, bool), 1)).stack().sort_values(key=abs, ascending=False).head(3)
    save("12_korelasyon", "Korelasyon ısı haritası (Spearman)",
         "En güçlü ilişkiler: " + "; ".join(f"{a} - {b} ({v:.2f})" for (a, b), v in pairs.items()) +
         f". Temerrütle en güçlü ilişki kredi/gelir oranındadır ({corr.loc[C.LABELS['loan_to_income'], 'Temerrüt']:.2f}).")

    miss = raw.isna().mean().mul(100).sort_values(ascending=False)
    miss = miss[miss > 0]
    plt.figure(figsize=(9, 4.5)); plt.barh(miss.index[::-1], miss.values[::-1], color=ORANGE); plt.xlabel("Eksik oranı (%)")
    save("13_eksik_veri", "Eksik veri grafiği",
         f"Yalnızca iki sütunda eksik vardır: faiz oranı ({pct(miss['loan_int_rate']/100)}, zaten modele girmez) ve çalışma süresi "
         f"({pct(miss['person_emp_length']/100)}). Çalışma süresi eksikleri yalnızca eğitim verisinden öğrenilen medyanla doldurulur.")

    cols = ["annual_inc", "loan_amnt", "age", "emp_length", "credit_history_years"]
    fig, ax = plt.subplots(2, 3, figsize=(11, 6))
    for a, c in zip(ax.ravel(), cols):
        a.boxplot(df[c].dropna(), vert=True, flierprops={"markersize": 2}); a.set_title(C.LABELS[c], fontsize=10); a.set_xticks([])
    ax.ravel()[-1].axis("off")
    save("14_aykiri_degerler", "Aykırı değer grafikleri",
         f"Ham veride 100 yaş ve üstü {int((raw.person_age >= 100).sum())} kayıt ve yaşla çelişen çalışma süreleri (ör. 22 yaşında 123 yıl) vardı; "
         "bu hatalı kayıtlar silinmiştir. Grafikler temizlikten sonraki durumu gösterir. Kalan uç değerler eğitimden öğrenilen %99,5 sınırında kırpılır.")

    # ---- model grafikleri ----
    b = load_bundle(); curves = b["curves"]
    colors = {"Lojistik Regresyon": ORANGE, "XGBoost": BLUE, "LightGBM": GREEN, "XGBoost (kısıtsız)": "#94A3B8"}
    for key, xk, yk, name, title, xl, yl in (("roc", "fpr", "tpr", "15_roc", "ROC eğrisi (test)", "Yanlış pozitif oranı", "Doğru pozitif oranı"),
                                             ("pr", "rec", "prec", "16_pr", "Precision-Recall eğrisi (test)", "Recall", "Precision"),
                                             ("cal", "cal_pred", "cal_obs", "17_kalibrasyon", "Kalibrasyon eğrisi (test)", "Tahmin edilen olasılık", "Gözlenen temerrüt oranı")):
        plt.figure(figsize=(7, 5.5))
        for n, c in curves.items():
            plt.plot(c[xk], c[yk], label=n, color=colors[n], marker="o" if key == "cal" else None)
        if key != "pr":
            plt.plot([0, 1], [0, 1], "k--", lw=1)
        if key == "cal":
            plt.xlim(0, 1); plt.ylim(0, 1)
        plt.xlabel(xl); plt.ylabel(yl); plt.legend()
        save(name, title, {"roc": "Eğri köşeye yaklaştıkça ayırma gücü artar. XGBoost ve LightGBM, lojistik regresyonun belirgin üzerindedir. Skorun bir kısmı yapay eşiklerden gelir.",
                           "pr": f"Taban çizgisi temerrüt oranıdır ({pct(b['meta']['base_rate'])}). Dengesiz sınıflarda PR eğrisi ROC'tan daha bilgilendiricidir.",
                           "cal": "Noktalar köşegene yakınsa '%20 risk' diyen grubun yaklaşık %20'si gerçekten temerrüde düşmüştür."}[key])
    res = pd.read_csv(C.REPORT_DIR / "model_sonuclari.csv")
    res = res[(res.set == "test") & (res.esik_turu == "maliyet eşiği")]
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
    for a, n in zip(ax, ["Lojistik Regresyon", "XGBoost", "LightGBM"]):
        r = res[res.model == n].iloc[0]
        sns.heatmap([[r.tn, r.fp], [r.fn, r.tp]], annot=True, fmt="d", cmap="Blues", cbar=False, ax=a,
                    xticklabels=["Eşik altı", "Eşik üstü"], yticklabels=["Ödedi", "Temerrüt"])
        a.set_title(n)
    save("18_karisiklik", "Karışıklık matrisleri (test, eşik %25)", "Sol alt hücre (kaçırılan temerrüt) 3 kat maliyetlidir; düşük eşik bu hücreyi küçültürken yanlış alarmı artırır.")
    sw = pd.read_csv(C.REPORT_DIR / "esik_taramasi.csv")
    sw = sw[(sw.model == "XGBoost") & (sw.set == "doğrulama")]
    best = sw.loc[sw.cost.idxmin()]
    plt.figure(figsize=(9, 4.5)); plt.plot(sw.threshold, sw.cost, color=BLUE)
    plt.axvline(C.DEFAULT_THRESHOLD, color=RED, ls="--", label="Teorik %25")
    plt.axvline(best.threshold, color=GREEN, ls=":", label=f"Doğrulamada en düşük {pct(best.threshold)}")
    plt.xlabel("Eşik"); plt.ylabel("Toplam varsayımsal maliyet"); plt.legend()
    save("19_esik_maliyet", "Eşik - maliyet ilişkisi (XGBoost, doğrulama)",
         f"Ampirik en düşük maliyet {pct(best.threshold)} eşiğinde, teorik değer %25. Maliyet eğrisi bu aralıkta oldukça düzdür; bu yüzden kuramsal eşik kullanılmıştır.")
    imp = b["importance"].head(12)[::-1]
    plt.figure(figsize=(9, 5)); plt.barh([C.LABELS[i] for i in imp.index], imp.values, color=BLUE); plt.xlabel("Ortalama |SHAP| (log-odds)")
    save("20_onem", "Global özellik önemi", f"En etkili değişkenler: {', '.join(C.LABELS[i] for i in b['importance'].index[:5])}.")
    m = b["models"]["XGBoost"]
    sample = b["examples"]
    phi, base = m.contributions(sample)
    X = m.builder.transform(sample)
    names = [C.LABELS.get(c.split("=")[0], c) + (f": {C.TR_VALUES.get(c.split('=')[1], c.split('=')[1])}" if "=" in c else "") for c in X.columns]
    plt.figure()
    shap.summary_plot(phi.to_numpy(), X, feature_names=names, show=False, max_display=15)
    save("21_shap_summary", "SHAP özet grafiği (200 test kaydı)", "Her nokta bir başvurudur. Sağa düşen noktalar riski artırır; renk özelliğin değerini gösterir.")
    i = 0          # uygulamanın açılışta gösterdiği örnek başvuru
    ex = shap.Explanation(values=phi.iloc[i].to_numpy(), base_values=base[i], data=X.iloc[i].to_numpy(), feature_names=names)
    plt.figure(); shap.plots.waterfall(ex, max_display=10, show=False)
    plt.gcf().set_size_inches(10, 6)
    plt.savefig(C.FIG_DIR / "22_shap_waterfall.png", dpi=150, bbox_inches="tight"); plt.close("all")
    notes.append(dict(file="22_shap_waterfall.png", title="SHAP waterfall (örnek başvuru)",
                      comment="Taban log-odds değerinden başlanır, her değişkenin katkısı eklenir; son değer sigmoid ile olasılığa çevrilir."))
    (C.REPORT_DIR / "grafik_yorumlari.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")

    ana = json.loads((C.REPORT_DIR / "ana_model.json").read_text(encoding="utf-8"))["yapay"]
    cmp_rows = [["Kayıt sayısı", "32.581", "396.030", "1.000"], ["Değişken sayısı", "12 (hedef dahil)", "27 (hedef dahil)", "20 + hedef (UCI)"],
                ["Temerrüt / kötü oranı", "%21,82", "%19,61", "%30 (UCI)"], ["Yaş bilgisi", "Var", "Yok", "Var"],
                ["Gelir bilgisi", "Var (yıllık)", "Var (yıllık)", "Yok"], ["Kredi tutarı", "Var", "Var", "Var"], ["Vade", "Yok", "36 / 60 ay", "Var (ay)"],
                ["Güvenilirlik", "Kaynağı belgelenmemiş; yapay eşikler var", "Gerçek platform; üçüncü taraf alt küme", "Akademik klasik (1994)"],
                ["What-If uygunluğu", "Tutar ve gelir için uygun; vade yok", "Tutar, gelir ve vade", "Düşük (gelir yok)"],
                ["Sızıntı riski", "Faiz (çıkarıldı), kredi notu (kullanıldı, etkisi ölçüldü)", "Faiz, not, adres", "Düşük"],
                ["Denemedeki ROC-AUC (XGBoost, test)", dec3(ana["hepsi"]["roc_auc"]) + " (yapay eşikler hariç " + dec3(ana["uc_grup_haric"]["roc_auc"]) + ")", "0,701", "Denenmedi"],
                ["Lisans / erişim", "Kaggle'da CC0 beyanı", "Özgün platform indirmeye kapalı; lisans net değil", "UCI, CC BY 4.0"]]
    pd.DataFrame(cmp_rows, columns=["Kriter", "Credit Risk Dataset (seçilen)", "LendingClub alt kümesi", "German Credit"]).to_csv(
        C.REPORT_DIR / "veri_seti_karsilastirma.csv", index=False)
    dd = [("person_age", "Yaş", "Başvuranın yaşı", "Girdi"), ("person_income", "Yıllık gelir", "Beyan edilen yıllık gelir", "Girdi"),
          ("person_home_ownership", "Konut durumu", "Kiracı / konut kredili / ev sahibi / diğer", "Girdi"),
          ("person_emp_length", "Çalışma süresi", "Yıl", "Girdi"), ("loan_intent", "Kredi amacı", "6 kategori", "Girdi"),
          ("loan_grade", "Kredi notu", "A-G, kredi verenin notu", "Girdi (etkisi ayrıca ölçüldü)"), ("loan_amnt", "Kredi tutarı", "Talep edilen tutar", "Girdi"),
          ("loan_int_rate", "Faiz oranı", "Uygulanan faiz (%)", "Çıkarıldı"), ("loan_status", "Kredi durumu", "0: ödedi, 1: temerrüt", "Hedef"),
          ("loan_percent_income", "Kredi/gelir oranı", "Tutar / gelir", "Girdi (yeniden hesaplandı)"),
          ("cb_person_default_on_file", "Geçmişte ödememe", "Y / N", "Girdi"), ("cb_person_cred_hist_length", "Kredi geçmişi", "Yıl", "Girdi")]
    why = {"loan_grade": C.EXCLUDED["grade"], "loan_int_rate": C.EXCLUDED["int_rate"], "loan_percent_income": C.EXCLUDED["loan_percent_income"]}
    pd.DataFrame([dict(sutun=a, turkce=b_, anlam=c, veri_tipi="metin" if raw[a].dtype.kind not in "if" else ("tam sayı" if raw[a].dtype.kind == "i" else "ondalık sayı"),
                       eksik_yuzde=round(raw[a].isna().mean()*100, 3), kullanim=d, gerekce=why.get(a, "Başvuru anında bilinebilir."))
                  for a, b_, c, d in dd]).to_csv(C.REPORT_DIR / "veri_sozlugu.csv", index=False)
    print("tekrar", raw.duplicated().sum(), "grafik", len(notes))


if __name__ == "__main__":
    main()

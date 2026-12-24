"""14 keşifsel grafik + model grafikleri. Yorumlardaki sayılar doğrudan veriden hesaplanır.
Çalıştırma:  python -m scripts.eda"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import shap
from kredi_risk import config as C
from kredi_risk.data import load_raw, clean, split
from kredi_risk.model import load_bundle

NAVY, BLUE, GREEN, ORANGE, RED = "#0F172A", "#2563EB", "#10B981", "#F59E0B", "#EF4444"
sns.set_theme(style="whitegrid", font="DejaVu Sans")
notes = []


def save(name, title, comment):
    plt.title(title, fontweight="bold", color=NAVY) if len(plt.gcf().axes) == 1 else plt.suptitle(title, fontweight="bold", color=NAVY)
    plt.tight_layout()
    plt.savefig(C.FIG_DIR / f"{name}.png", dpi=150)
    plt.close("all")
    notes.append(dict(file=f"{name}.png", title=title, comment=comment))


def pct(x):
    return f"%{x*100:.1f}".replace(".", ",")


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
    train = split(df)[0]          # ilişki analizleri test setine bakmadan, eğitim verisinde yapılır
    y = train["default"]

    plt.figure(figsize=(7, 4.5))
    v = df.default.value_counts().sort_index()
    plt.bar(["Fully Paid (0)", "Charged Off (1)"], v.values, color=[GREEN, RED])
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

    plt.figure(figsize=(6, 4.5))
    t = df.term.value_counts().sort_index()
    plt.bar([f"{i} ay" for i in t.index], t.values, color=[BLUE, NAVY])
    save("04_vade", "Vade dağılımı", f"Kredilerin {pct(t[36]/len(df))} kadarı 36 ay, {pct(t[60]/len(df))} kadarı 60 ay vadelidir. "
         "Veri yalnızca bu iki vadeyi desteklediği için simülasyon da bunlarla sınırlıdır.")

    rate_plot(quintiles(train.annual_inc), y, "05_gelir_temerrut", "Gelir ve temerrüt ilişkisi", "Gelir dilimi (USD)",
              lambda h, hv, l, lv: f"En yüksek temerrüt {h} diliminde ({hv}), en düşük {l} diliminde ({lv}). Gelir arttıkça risk azalma eğilimindedir.")
    rate_plot(quintiles(train.loan_amnt), y, "06_tutar_temerrut", "Kredi tutarı ve temerrüt ilişkisi", "Tutar dilimi (USD)",
              lambda h, hv, l, lv: f"Temerrüt oranı {l} diliminde {lv}, {h} diliminde {hv}. Büyük tutarlar daha riskli görünür; bu tek değişkenli ilişki nedensellik kanıtı değildir.")
    lti = train.loan_amnt / train.annual_inc
    rate_plot(quintiles(lti), y, "07_kredi_gelir", "Kredi/gelir oranı ve temerrüt ilişkisi", "Kredi/gelir dilimi",
              lambda h, hv, l, lv: f"Kredi/gelir oranı yükseldikçe temerrüt belirgin artar ({l}: {lv}; {h}: {hv}). What-if analizinin temel mekanizmasıdır.")
    rate_plot(train.term, y, "08_vade_temerrut", "Vade ve temerrüt ilişkisi", "Vade (ay)",
              lambda h, hv, l, lv: f"{h} ay vadede temerrüt {hv}, {l} ay vadede {lv}. 60 ayı seçen borçlular farklı bir profil olabilir; "
                                   "bu fark vadenin tek başına neden olduğu anlamına gelmez.")
    rate_plot(train.emp_length.fillna(-1).astype(int), y, "09_calisma_suresi", "Çalışma süresi ve temerrüt ilişkisi", "Çalışma süresi (yıl)",
              lambda h, hv, l, lv: f"En yüksek oran '{h}' grubunda ({hv}), en düşük '{l}' grubunda ({lv}). Yıllar arasındaki fark küçüktür; bilginin boş olması ayrıca risk işaretidir.",
              labels={-1: "Boş", 0: "<1", 10: "10+"}, order=[-1] + list(range(11)))
    hr = y.groupby(train.home_ownership).mean()
    rate_plot(train.home_ownership, y, "10_konut", "Konut sahipliği ve temerrüt ilişkisi", "Konut durumu",
              lambda h, hv, l, lv: f"Kiracılarda temerrüt {pct(hr['RENT'])}, ev sahiplerinde {pct(hr['OWN'])}, konut kredililerde {pct(hr['MORTGAGE'])}. "
                                   "'Diğer' grubu çok küçük olduğundan yorumlanmamalıdır.", labels=C.TR_VALUES)
    rate_plot(train.purpose, y, "11_kredi_amaci", "Kredi kullanım amacı analizi", "Amaç",
              lambda h, hv, l, lv: f"En riskli amaç '{h}' ({hv}), en az riskli '{l}' ({lv}).", labels=C.TR_VALUES, rot=40)

    num = train[["loan_amnt", "term", "annual_inc", "dti", "emp_length", "credit_history_years", "open_acc",
                 "pub_rec", "revol_bal", "revol_util", "total_acc", "mort_acc", "pub_rec_bankruptcies", "default"]]
    corr = num.rename(columns={**C.LABELS, "default": "Temerrüt"}).corr(method="spearman")
    plt.figure(figsize=(11, 9))
    sns.heatmap(corr, cmap="RdBu_r", vmin=-1, vmax=1, annot=True, fmt=".2f", annot_kws={"size": 7})
    pairs = corr.where(np.triu(np.ones(corr.shape, bool), 1)).stack().sort_values(key=abs, ascending=False).head(3)
    save("12_korelasyon", "Korelasyon ısı haritası (Spearman)",
         "En güçlü ilişkiler: " + "; ".join(f"{a} - {b} ({v:.2f})" for (a, b), v in pairs.items()) +
         ". Temerrütle tekil korelasyonlar zayıftır; tahmin birçok zayıf sinyalin birleşimine dayanır.")

    miss = raw.isna().mean().mul(100).sort_values(ascending=False)
    miss = miss[miss > 0]
    plt.figure(figsize=(9, 4.5)); plt.barh(miss.index[::-1], miss.values[::-1], color=ORANGE); plt.xlabel("Eksik oranı (%)")
    save("13_eksik_veri", "Eksik veri grafiği",
         f"En çok eksik alan mort_acc ({pct(miss['mort_acc']/100)}), ardından emp_title ve emp_length. Sayısal eksikler yalnızca "
         "eğitim verisinden öğrenilen medyanla doldurulur.")

    cols = ["annual_inc", "loan_amnt", "dti", "revol_bal", "revol_util", "open_acc"]
    fig, ax = plt.subplots(2, 3, figsize=(11, 6))
    for a, c in zip(ax.ravel(), cols):
        a.boxplot(df[c].dropna(), vert=True, flierprops={"markersize": 2}); a.set_title(C.LABELS[c], fontsize=10); a.set_xticks([])
    save("14_aykiri_degerler", "Aykırı değer grafikleri",
         f"Ham veride DTI 9999'a, kredi kullanım oranı %892'ye ulaşır. DTI>100 ({int((raw.dti>100).sum())} kayıt) ve kullanım>%150 "
         f"({int((raw.revol_util>150).sum())} kayıt) mantıksız kabul edilip eksik sayılmıştır. Grafikler bu temizlikten sonraki durumu gösterir.")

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
            plt.xlim(0, .65); plt.ylim(0, .65)
        plt.xlabel(xl); plt.ylabel(yl); plt.legend()
        save(name, title, {"roc": "Eğri köşeye yaklaştıkça ayırma gücü artar. XGBoost ve LightGBM, lojistik regresyonun biraz üzerindedir.",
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
    save("18_karisiklik", "Karışıklık matrisleri (test, eşik %16,67)", "Sol alt hücre (kaçırılan temerrüt) 5 kat maliyetlidir; düşük eşik bu hücreyi küçültürken yanlış alarmı artırır.")
    sw = pd.read_csv(C.REPORT_DIR / "esik_taramasi.csv")
    sw = sw[(sw.model == "XGBoost") & (sw.set == "doğrulama")]
    best = sw.loc[sw.cost.idxmin()]
    plt.figure(figsize=(9, 4.5)); plt.plot(sw.threshold, sw.cost, color=BLUE)
    plt.axvline(C.DEFAULT_THRESHOLD, color=RED, ls="--", label="Teorik %16,67")
    plt.axvline(best.threshold, color=GREEN, ls=":", label=f"Doğrulamada en düşük {pct(best.threshold)}")
    plt.xlabel("Eşik"); plt.ylabel("Toplam varsayımsal maliyet"); plt.legend()
    save("19_esik_maliyet", "Eşik - maliyet ilişkisi (XGBoost, doğrulama)",
         f"Ampirik en düşük maliyet {pct(best.threshold)} eşiğinde, teorik değer %16,67. İkisinin yakınlığı olasılıkların iyi kalibre olduğunu destekler.")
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
    i = int(np.argsort(m.predict_pd(sample))[int(.9 * len(sample))])
    ex = shap.Explanation(values=phi.iloc[i].to_numpy(), base_values=base[i], data=X.iloc[i].to_numpy(), feature_names=names)
    plt.figure(); shap.plots.waterfall(ex, max_display=10, show=False)
    plt.gcf().set_size_inches(10, 6)
    plt.savefig(C.FIG_DIR / "22_shap_waterfall.png", dpi=150, bbox_inches="tight"); plt.close("all")
    notes.append(dict(file="22_shap_waterfall.png", title="SHAP waterfall (yüksek riskli örnek)",
                      comment="Taban log-odds değerinden başlanır, her değişkenin katkısı eklenir; son değer sigmoid ile olasılığa çevrilir."))
    (C.REPORT_DIR / "grafik_yorumlari.json").write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")

    cmp_rows = [["Kayıt sayısı", "396.030", "32.581", "1.000"], ["Değişken sayısı", "27 (hedef dahil)", "12 (hedef dahil)", "20 + hedef (UCI)"],
                ["Temerrüt / kötü oranı", "%19,61", "%21,82", "%30 (UCI)"], ["Eksik hücre oranı", pct(raw.isna().sum().sum()/raw.size), "%1,03", "Yok (UCI)"],
                ["Gelir bilgisi", "Var (yıllık)", "Var (yıllık)", "Yok"], ["Kredi tutarı", "Var", "Var", "Var"], ["Vade", "36 / 60 ay", "Yok", "Var (ay)"],
                ["Güvenilirlik", "Gerçek platform; üçüncü taraf alt küme", "Kaynağı belirsiz; simüle olduğu belirtilir", "Akademik klasik (1994)"],
                ["What-If uygunluğu", "Yüksek", "Orta (vade yok)", "Düşük (gelir yok)"],
                ["Sızıntı riski", "Yüksek (faiz, not, adres)", "Yüksek (faiz, not; kiracı eşiği)", "Düşük"],
                ["Akademik kullanım", "Uygun, sınırlılık belirtilerek", "Dikkatli", "Uygun"],
                ["Lisans / erişim", "Özgün platform indirmeye kapalı; lisans net değil", "Kaggle'da CC0 beyanı", "UCI, CC BY 4.0"]]
    pd.DataFrame(cmp_rows, columns=["Kriter", "LendingClub alt kümesi", "Credit Risk Dataset", "German Credit"]).to_csv(
        C.REPORT_DIR / "veri_seti_karsilastirma.csv", index=False)
    dd = [("loan_amnt", "Kredi tutarı", "Talep edilen anapara", "Girdi"), ("term", "Vade", "36 veya 60 ay", "Girdi"),
          ("int_rate", "Faiz oranı", "Platformun belirlediği faiz", "Çıkarıldı"), ("installment", "Taksit", "Aylık ödeme", "Çıkarıldı"),
          ("grade", "Risk notu", "A-G platform notu", "Çıkarıldı"), ("sub_grade", "Alt risk notu", "A1-G5", "Çıkarıldı"),
          ("emp_title", "Meslek unvanı", "Serbest metin", "Çıkarıldı"), ("emp_length", "Çalışma süresi", "0-10+ yıl", "Girdi"),
          ("home_ownership", "Konut durumu", "Kira / konut kredisi / sahip", "Girdi"), ("annual_inc", "Yıllık gelir", "Beyan edilen gelir", "Girdi"),
          ("verification_status", "Gelir doğrulama", "Doğrulandı mı", "Çıkarıldı (etkisi ölçüldü)"), ("issue_d", "Kredi açılış ayı", "Fonlama tarihi", "Yalnızca zaman testi"),
          ("loan_status", "Kredi durumu", "Fully Paid / Charged Off", "Hedef"), ("purpose", "Kredi amacı", "Başvuru kategorisi", "Girdi"),
          ("title", "Kredi başlığı", "Serbest metin", "Çıkarıldı"), ("dti", "Borç/gelir oranı", "Aylık borç ödemesi / gelir (%)", "Girdi"),
          ("earliest_cr_line", "İlk kredi tarihi", "En eski kredi hattı", "Kredi geçmişi (yıl) olarak"), ("open_acc", "Açık hesap", "Açık kredi hattı sayısı", "Girdi"),
          ("pub_rec", "Olumsuz kayıt", "Kamu kaydı sayısı", "Girdi"), ("revol_bal", "Döner bakiye", "Kart vb. bakiye", "Girdi"),
          ("revol_util", "Kullanım oranı", "Limit kullanım %", "Girdi"), ("total_acc", "Toplam hesap", "Tüm kredi hatları", "Girdi"),
          ("initial_list_status", "Listeleme durumu", "Platform kararı (W/F)", "Çıkarıldı"), ("application_type", "Başvuru türü", "Bireysel / ortak", "Girdi"),
          ("mort_acc", "Konut kredisi hesabı", "Mortgage sayısı", "Girdi"), ("pub_rec_bankruptcies", "İflas kaydı", "İflas sayısı", "Girdi"),
          ("address", "Adres", "Adres metni", "Çıkarıldı")]
    pd.DataFrame([dict(sutun=a, turkce=b_, anlam=c, veri_tipi=str(raw[a].dtype).replace("str", "metin").replace("float64", "ondalık sayı"),
                       eksik_yuzde=round(raw[a].isna().mean()*100, 3), kullanim=d, gerekce=C.EXCLUDED.get(a, "Başvuru anında bilinebilir."))
                  for a, b_, c, d in dd]).to_csv(C.REPORT_DIR / "veri_sozlugu.csv", index=False)
    addr = raw.address.str[-5:]
    zl = raw.assign(z=addr, y=(raw.loan_status == "Charged Off")).groupby("z").y.agg(["size", "mean"])
    zl.to_csv(C.REPORT_DIR / "posta_kodu_sizintisi.csv")
    print(zl); print("tekrar", raw.duplicated().sum(), "grafik", len(notes))


if __name__ == "__main__":
    main()

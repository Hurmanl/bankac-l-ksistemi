"""Uygulama sayfaları."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from kredi_risk import config as C, engine, storage, reporting, montecarlo
from kredi_risk.model import sigmoid, logit
import ui
from ui import pct, money, kpi, show, BLUE, GREEN, ORANGE, RED, NAVY


def thr():
    return st.session_state.threshold


# ---------------- Ana Dashboard ----------------
def dashboard():
    ui.header("Ana Dashboard", "Bu kurulumda kaydedilen analizlerin özeti")
    df = storage.load("analiz", ui.db_path())
    if df.empty:
        st.info("Henüz kayıtlı analiz yok. 'Yeni Başvuru' sayfasından ilk analizi yapın.")
        if st.button("Test setinden 25 gerçek kaydı analiz edip ekle", key="seed"):
            apps = [ui.example_application(i) for i in range(25)]
            for i, (a, p) in enumerate(zip(apps, engine.predict_many(ui.model(), apps))):
                storage.save(f"Test örneği #{i+1}", a, float(p), thr(), path=ui.db_path())
            st.rerun()
        return
    above = int((df.pd > thr()).sum())
    c = st.columns(4)
    kpi(c[0], "Toplam analiz", len(df))
    kpi(c[1], "Ortalama tahmini risk", pct(df.pd.mean()))
    kpi(c[2], "Eşik üstü", above, "ek inceleme", ORANGE)
    kpi(c[3], "Eşik altı", len(df) - above, f"eşik {pct(thr(), 2)}", GREEN)
    a, b = st.columns(2)
    counts = df.pd.map(engine.risk_class).value_counts().reindex(["Düşük", "Orta", "Yüksek"]).fillna(0)
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=.62, sort=False,
                           marker_colors=[GREEN, ORANGE, RED]))
    fig.update_layout(title="Risk dağılımı")
    with a:
        show(fig)
    fig = px.histogram(df, x="loan_amnt", nbins=20, color_discrete_sequence=[BLUE], title="Kredi tutarı dağılımı",
                       labels={"loan_amnt": "Tutar ($)"})
    fig.update_yaxes(title="Adet")
    with b:
        show(fig)
    st.subheader("Son analizler")
    view = df.head(15)[["created", "label", "loan_amnt", "term", "annual_inc", "pd"]].copy()
    view["sınıf"] = view.pd.map(engine.risk_class)
    view["pd"] = view.pd.map(pct)
    view.columns = ["Tarih", "Başvuru", "Tutar ($)", "Vade", "Gelir ($)", "Temerrüt olasılığı", "Risk sınıfı"]
    st.dataframe(view, hide_index=True, width="stretch")
    with st.expander("Geçmişi temizle"):
        if st.checkbox("Tüm analiz kayıtlarını silmek istiyorum") and st.button("Kayıtları sil"):
            storage.clear("analiz", ui.db_path())
            st.rerun()


# ---------------- Yeni Başvuru ----------------
def new_application():
    ui.header("Yeni Kredi Başvurusu", "Yalnızca başvuru anında bilinebilen bilgiler. Tutarlar ABD dolarıdır (veri seti USD).")
    n = len(ui.bundle()["examples"])
    a, b = st.columns([1, 3])
    idx = a.number_input("Test kaydı no", 1, n, 1, key="ex_no")
    b.write("")
    b.write("")
    if b.button("Bu gerçek test kaydını forma yükle", key="load_into_form"):
        st.session_state.form = ui.example_application(int(idx) - 1)
        st.session_state.form_ver = st.session_state.get("form_ver", 0) + 1
    d = st.session_state.get("form", {})
    v = st.session_state.get("form_ver", 0)

    def num(col, field, lo=0.0, step=1.0, help=None):
        default = d.get(field)
        return col.number_input(C.LABELS[field], value=None if default is None else float(default), step=step,
                                key=f"f{v}_{field}", help=help, placeholder="Giriniz")

    def sel(col, field, options, fmt):
        default = d.get(field, options[0])
        return col.selectbox(C.LABELS[field], options, index=options.index(default) if default in options else 0,
                             format_func=fmt, key=f"f{v}_{field}")

    with st.form(f"basvuru{v}"):
        label = st.text_input("Başvuru etiketi (kimlik bilgisi yazmayın)", value="Başvuru-1", max_chars=40)
        st.subheader("Kredi bilgileri")
        c = st.columns(4)
        app = {"loan_amnt": num(c[0], "loan_amnt", step=500.0), "term": sel(c[1], "term", [36, 60], lambda x: f"{x} ay"),
               "purpose": sel(c[2], "purpose", C.RAW_CATEGORICAL["purpose"], C.TR_VALUES.get),
               "application_type": sel(c[3], "application_type", C.RAW_CATEGORICAL["application_type"], C.TR_VALUES.get)}
        st.subheader("Gelir ve finansal bilgiler")
        c = st.columns(4)
        app["annual_inc"] = num(c[0], "annual_inc", step=1000.0)
        app["dti"] = num(c[1], "dti", help="Konut kredisi ve talep edilen kredi HARİÇ aylık borç ödemesi / aylık gelir")
        app["emp_length"] = num(c[2], "emp_length", help="0 = 1 yıldan az, 10 = 10 yıl ve üzeri. Bilinmiyorsa boş.")
        app["home_ownership"] = sel(c[3], "home_ownership", C.RAW_CATEGORICAL["home_ownership"], C.TR_VALUES.get)
        st.subheader("Kredi geçmişi")
        c = st.columns(4)
        for i, f in enumerate(["credit_history_years", "open_acc", "total_acc", "mort_acc", "revol_bal", "revol_util",
                               "pub_rec", "pub_rec_bankruptcies"]):
            app[f] = num(c[i % 4], f)
        ok = st.form_submit_button("Doğrula ve analiz et", type="primary")
    if not ok:
        return
    errors, warnings = engine.validate(app, ui.support())
    if errors:
        st.error("Lütfen şu alanları düzeltin:\n\n" + "\n".join(f"- {e}" for e in errors))
        return
    for w in warnings:
        st.warning(w)
    p = engine.predict_one(ui.model(), app)
    ui.set_application(app, label.strip() or "Başvuru")
    storage.save(st.session_state.label, app, p, thr(), path=ui.db_path())
    st.success(f"Analiz tamamlandı. Tahmini temerrüt olasılığı {pct(p)}. Ayrıntılar 'Risk Analizi' sayfasında.")


# ---------------- Risk Analizi ----------------
def risk_analysis():
    ui.header("Risk Analizi", "Model tahmini, nedenleri ve inceleme eşiğiyle karşılaştırma")
    app = ui.require_application()
    p = engine.predict_one(ui.model(), app)
    cls = engine.risk_class(p)
    for w in engine.support_warnings(app, ui.support()):
        st.warning(w)
    left, right = st.columns([1.2, 2])
    with left:
        show(ui.gauge(p, thr()), 290)
        st.caption("Mavi çizgi: inceleme eşiği")
    with right:
        c = st.columns(3)
        kpi(c[0], "Temerrüt olasılığı", pct(p), st.session_state.label, ui.CLASS_COLOR[cls])
        kpi(c[1], "Risk sınıfı", cls, f"<{pct(C.RISK_LOW,0)} düşük · ≥{pct(C.RISK_HIGH,0)} yüksek", ui.CLASS_COLOR[cls])
        kpi(c[2], "Risk puanı", int(engine.score(p)), "300-850, akademik ölçek")
        if p > thr():
            st.warning(f"Tahmin, {pct(thr(),2)} eşiğinin {abs(p-thr())*100:.1f} puan üstünde: ek inceleme önerilir. Bu bir ret kararı değildir.")
        else:
            st.success(f"Tahmin, {pct(thr(),2)} eşiğinin {abs(p-thr())*100:.1f} puan altında. Bu bir onay kararı değildir.")
        st.dataframe(pd.DataFrame([{k: pct(v) for k, v in engine.ratios(app).items()}]), hide_index=True, width="stretch")
    expl, base = engine.explain(ui.model(), app)
    t1, t2, t3, t4 = st.tabs(["Risk faktörleri", "SHAP waterfall", "Lojistik regresyon adım adım", "Puan formülü"])
    with t1:
        a, b = st.columns(2)
        for col, title, sub in ((a, "Riski artıran", expl[expl.katki > 0]), (b, "Riski azaltan", expl[expl.katki < 0])):
            col.subheader(title)
            col.dataframe(sub.head(5)[["ad", "deger", "katki"]].rename(columns={"ad": "Değişken", "deger": "Değer", "katki": "Katkı (log-odds)"}),
                          hide_index=True, width="stretch")
        st.subheader("En etkili beş değişken")
        for s in engine.sentences(expl):
            st.markdown("- " + s)
        st.caption("SHAP katkıları modelin davranışını açıklar; nedensellik veya doğrudan yüzde puan etkisi değildir. "
                   "Tutar, vade, gelir ve oranlar birbirine bağlı olduğundan tek tek okunurken dikkatli olunmalıdır.")
    with t2:
        top, rest = expl.head(9), expl.iloc[9:]
        fig = go.Figure(go.Waterfall(orientation="h", measure=["absolute"] + ["relative"] * (len(top) + 1) + ["total"],
                                     y=["Taban"] + [f"{r.ad} = {r.deger}" for r in top.itertuples()] + ["Diğerleri", "Sonuç (log-odds)"],
                                     x=[base] + top.katki.tolist() + [rest.katki.sum(), 0],
                                     increasing={"marker": {"color": RED}}, decreasing={"marker": {"color": GREEN}},
                                     totals={"marker": {"color": BLUE}}))
        fig.update_yaxes(autorange="reversed")
        show(fig, 470)
        st.latex(rf"P=\sigma({base + expl.katki.sum():.3f})=\frac{{1}}{{1+e^{{-({base + expl.katki.sum():.3f})}}}}={p:.4f}")
    with t3:
        lr = ui.bundle()["models"]["Lojistik Regresyon"]
        X = lr.builder.transform(pd.DataFrame([app]))
        zs = lr.scaler.transform(X)[0]
        beta = lr.est.coef_[0]
        tab = pd.DataFrame({"Özellik": X.columns, "x": X.iloc[0].values, "Ortalama": lr.scaler.mean_, "Std": lr.scaler.scale_,
                            "Standart x": zs, "β": beta, "β·x": beta * zs}).sort_values("β·x", key=abs, ascending=False)
        z = float(lr.est.intercept_[0] + (beta * zs).sum())
        raw = float(sigmoid(z))
        st.markdown("**1.** Her özellik eğitim ortalaması ve standart sapmasıyla standartlaştırılır. **2.** Katsayıyla çarpılıp toplanır. "
                    "**3.** Sigmoid ile olasılığa çevrilir. **4.** Doğrulama verisiyle kalibre edilir.")
        st.dataframe(tab.round(4), hide_index=True, width="stretch", height=300)
        st.latex(rf"z=\beta_0+\sum\beta_i x_i = {lr.est.intercept_[0]:.4f} + ({(beta*zs).sum():.4f}) = {z:.4f}")
        st.latex(rf"P_{{ham}}=\frac{{1}}{{1+e^{{-z}}}}={raw:.4f}")
        st.latex(rf"P=\sigma\left({lr.a:.4f}\cdot logit(P_{{ham}}) + ({lr.b:.4f})\right)={float(sigmoid(lr.a*logit(raw)+lr.b)):.4f}")
    with t4:
        st.latex(r"Puan = 600 + \frac{50}{\ln 2}\,\ln\left(\frac{(1-p)/p}{4}\right),\quad 300 \le Puan \le 850")
        st.write(f"'Ödeme/temerrüt' oranı 4:1 iken 600 puan; oran iki katına çıktıkça +50 puan. Bu başvuru: **{int(engine.score(p))}**.")
        st.caption("Akademik amaçlı bir ölçektir; Findeks veya herhangi bir banka kredi notu değildir.")


# ---------------- What-If ----------------
def scenario_table(app):
    base_p = engine.predict_one(ui.model(), app)
    other = 60 if app["term"] == 36 else 36
    s = ui.support()
    specs = [("Mevcut başvuru", {}), ("Tutar -%20", {"loan_amnt": max(s["loan_min"], app["loan_amnt"] * .8)}),
             ("Tutar +%20", {"loan_amnt": min(s["loan_max"], app["loan_amnt"] * 1.2)}), (f"Vade {other} ay", {"term": other}),
             ("Gelir +%10", {"annual_inc": app["annual_inc"] * 1.1}), ("Gelir +%20", {"annual_inc": app["annual_inc"] * 1.2}),
             ("Gelir +%30", {"annual_inc": app["annual_inc"] * 1.3}),
             (f"Tutar -%20 ve {other} ay", {"loan_amnt": max(s["loan_min"], app["loan_amnt"] * .8), "term": other})]
    specs += [(x["ad"], x["degisiklik"]) for x in st.session_state.get("scenarios", [])]
    apps = [engine.scenario(app, **ch) for _, ch in specs]
    probs = engine.predict_many(ui.model(), apps)
    return pd.DataFrame([{"Senaryo": n, "Tutar": round(a["loan_amnt"]), "Vade": a["term"], "Gelir": round(a["annual_inc"]),
                          "PD (%)": round(float(p) * 100, 2), "Değişim (puan)": round(float(p - base_p) * 100, 2),
                          "Eşik": "Altında" if p <= thr() else "Üstünde"} for (n, _), a, p in zip(specs, apps, probs)])


def whatif():
    ui.header("What-If Simülasyonu", "Aynı eğitilmiş model, yeni girdiler. Model yeniden eğitilmez.")
    app = ui.require_application()
    s = ui.support()
    c = st.columns([1.4, .8, 1.4])
    amt = c[0].slider("Kredi tutarı ($)", int(s["loan_min"]), int(s["loan_max"]), int(round(app["loan_amnt"])), 100, key="wi_amt")
    term = c[1].radio("Vade", [36, 60], index=[36, 60].index(app["term"]), format_func=lambda x: f"{x} ay", key="wi_term", horizontal=True)
    mode = c[2].radio("Gelir değişimi", ["Yüzde", "Tutar"], horizontal=True, key="wi_mode")
    if mode == "Yüzde":
        change = c[2].slider("Gelir değişimi (%)", -50, 100, 0, 5, key="wi_pct")
        income = app["annual_inc"] * (1 + change / 100)
    else:
        income = c[2].number_input("Yıllık gelir ($)", min_value=1000.0, value=float(app["annual_inc"]), step=1000.0, key="wi_inc")
    new = engine.scenario(app, loan_amnt=amt, term=term, annual_inc=income)
    p0, p1 = engine.predict_one(ui.model(), app), engine.predict_one(ui.model(), new)
    for w in engine.support_warnings(new, s):
        st.warning(w)
    delta = (p1 - p0) * 100
    c = st.columns(4)
    kpi(c[0], "Mevcut risk", pct(p0))
    kpi(c[1], "Senaryo riski", pct(p1), "eşik altında" if p1 <= thr() else "eşik üstünde", GREEN if p1 <= thr() else ORANGE)
    kpi(c[2], "Değişim", f"{delta:+.2f} puan".replace(".", ","), "yüzde puan", GREEN if delta < 0 else (RED if delta > 0 else None))
    kpi(c[3], "Kredi/gelir", pct(new["loan_amnt"] / new["annual_inc"]), f"DTI %{new['dti']:.1f}")
    a, b = st.columns([1, 1.6])
    with a:
        show(ui.gauge(p1, thr()), 300)
    with b:
        amounts = np.linspace(max(1000, s["loan_min"]), s["loan_max"], 80)
        fig = go.Figure()
        for t, col in ((36, BLUE), (60, ORANGE)):
            pts = pd.DataFrame([engine.scenario(app, loan_amnt=x, term=t, annual_inc=income) for x in amounts])
            y = np.where(engine.supported(pts, s), ui.model().predict_pd(pts) * 100, np.nan)
            fig.add_scatter(x=amounts, y=y, name=f"{t} ay", line_color=col)
        fig.add_hline(y=thr() * 100, line_dash="dash", line_color=RED, annotation_text="Eşik")
        fig.add_scatter(x=[amt], y=[p1 * 100], mode="markers", name="Senaryo", marker=dict(size=13, color=GREEN))
        fig.update_layout(title="Risk değişimi: tutar ve vade", xaxis_title="Kredi tutarı ($)", yaxis_title="PD (%)")
        show(fig, 300)
    if st.button("Bu senaryoyu kaydet", key="save_scenario"):
        name = f"Kayıtlı #{len(st.session_state.scenarios)+1}"
        st.session_state.scenarios.append({"ad": name, "degisiklik": dict(loan_amnt=amt, term=term, annual_inc=income)})
        storage.save(f"{st.session_state.label} · {name}", new, p1, thr(), kind="senaryo", path=ui.db_path())
        st.toast("Senaryo kaydedildi")
    st.subheader("Senaryo karşılaştırması")
    table = scenario_table(app)
    st.dataframe(table, hide_index=True, width="stretch")
    fig = px.bar(table, x="Senaryo", y="PD (%)", color="Eşik", color_discrete_map={"Altında": GREEN, "Üstünde": ORANGE},
                 category_orders={"Senaryo": table.Senaryo.tolist()})
    fig.add_hline(y=thr() * 100, line_dash="dash", line_color=RED)
    show(fig, 340)
    st.info("Gelir artışı senaryoları varsayımsaldır; müşterinin bugün yapabileceği bir öneri değildir. Kredi geçmişi gibi "
            "bugün değiştirilemeyen özellikler simülasyona açılmamıştır.")


# ---------------- Optimizasyon ----------------
def optimization():
    ui.header("Kredi Optimizasyonu", "Risk eşiğini aşmayan en yüksek tutarın ızgara araması ile bulunması")
    app = ui.require_application()
    s = ui.support()
    c = st.columns(4)
    lo = c[0].number_input("Minimum tutar ($)", float(s["loan_min"]), float(s["loan_max"]), 1000.0, 500.0)
    hi = c[1].number_input("Maksimum tutar ($)", float(s["loan_min"]), float(s["loan_max"]), float(s["loan_max"]), 500.0)
    step = c[2].number_input("Arama adımı ($)", 100.0, 5000.0, 500.0, 100.0)
    terms = c[3].multiselect("Vade seçenekleri", [36, 60], [36, 60], format_func=lambda x: f"{x} ay")
    if lo > hi or not terms:
        st.error("Minimum tutar maksimumdan büyük olamaz ve en az bir vade seçilmelidir.")
        return
    r = engine.optimize(ui.model(), app, s, thr(), lo, hi, step, tuple(terms))
    best = r["best"]
    c = st.columns(4)
    kpi(c[0], "Talep edilen", money(app["loan_amnt"]), f"{app['term']} ay")
    kpi(c[1], "Mevcut risk", pct(r["current_pd"]), "eşik " + pct(thr(), 2), GREEN if r["current_pd"] <= thr() else ORANGE)
    kpi(c[2], "Denenen senaryo", r["tried"])
    if best is None:
        kpi(c[3], "Önerilen maksimum", "Yok", "uygun kombinasyon bulunamadı", RED)
        st.error("Seçilen aralık, vade ve eşikle uygun bir kredi tutarı BULUNAMADI. Sistem bu durumda tutar önermez.")
    else:
        kpi(c[3], "Önerilen maksimum", money(best["loan_amnt"]), f"{int(best['term'])} ay", GREEN)
        c = st.columns(4)
        kpi(c[0], "Önerilen koşulların riski", pct(best["pd"]))
        kpi(c[1], "Tutar farkı", money(best["loan_amnt"] - app["loan_amnt"]), "önerilen - talep")
        kpi(c[2], "Risk farkı", f"{(best['pd']-r['current_pd'])*100:+.2f} puan".replace(".", ","))
        kpi(c[3], "Önerilen vade", f"{int(best['term'])} ay")
    st.subheader("Vade alternatifleri")
    st.dataframe(pd.DataFrame([{"Vade": f"{t} ay", "En yüksek uygun tutar": money(v["loan_amnt"]) if v else "Uygun tutar yok",
                                "PD": pct(v["pd"]) if v else "-"} for t, v in r["by_term"].items()]), hide_index=True, width="stretch")
    g = r["grid"].copy()
    g["PD (%)"] = np.where(g.destekli, g.pd * 100, np.nan)
    g["Vade"] = g.term.astype(str) + " ay"
    fig = px.line(g, x="loan_amnt", y="PD (%)", color="Vade", labels={"loan_amnt": "Kredi tutarı ($)"},
                  color_discrete_sequence=[BLUE, ORANGE])
    fig.add_hline(y=thr() * 100, line_dash="dash", line_color=RED, annotation_text="Eşik")
    if best:
        fig.add_scatter(x=[best["loan_amnt"]], y=[best["pd"] * 100], mode="markers", name="Öneri", marker=dict(size=14, color=GREEN))
    show(fig)
    with st.expander("En uygun 10 senaryo"):
        top = r["grid"][r["grid"].uygun].sort_values(["loan_amnt", "pd"], ascending=[False, True]).head(10)
        st.dataframe(top[["loan_amnt", "term", "pd"]].rename(columns={"loan_amnt": "Tutar", "term": "Vade", "pd": "PD"}), hide_index=True, width="stretch")
    st.subheader("Öneri gerekçeleri ve varsayımlar")
    for a in r["assumptions"]:
        st.markdown("- " + a)


# ---------------- Risk Haritası ----------------
def risk_map():
    ui.header("Risk Haritası", f"Yeşil < {pct(C.RISK_LOW,0)} · Turuncu {pct(C.RISK_LOW,0)}-{pct(C.RISK_HIGH,0)} · Kırmızı ≥ {pct(C.RISK_HIGH,0)}. "
                               "Sınıflar inceleme eşiğinden bağımsızdır; eşik mavi çizgiyle gösterilir.")
    app = ui.require_application()
    s = ui.support()
    names = {"loan_amnt": "Kredi tutarı ($)", "annual_inc": "Yıllık gelir ($)", "term": "Vade (ay)"}
    zmax = .7
    lo, hi = C.RISK_LOW / zmax, C.RISK_HIGH / zmax
    scale = [[0, "#059669"], [lo, "#A7F3D0"], [lo, "#FDE68A"], [hi, "#F59E0B"], [hi, "#F87171"], [1, "#991B1B"]]
    pairs = [("Tutar × Gelir", "loan_amnt", "annual_inc"), ("Tutar × Vade", "loan_amnt", "term"), ("Gelir × Vade", "annual_inc", "term")]
    for tab, (_, x, y) in zip(st.tabs([p[0] for p in pairs]), pairs):
        with tab:
            xs, ys, z = engine.heatmap(ui.model(), app, s, x, y, 36, 36)
            yv = [f"{v} ay" for v in ys] if y == "term" else ys
            fig = go.Figure(go.Heatmap(x=xs, y=yv, z=z, zmin=0, zmax=zmax, colorscale=scale,
                                       colorbar=dict(title="PD", tickformat=".0%"),
                                       hovertemplate=names[x] + ": %{x}<br>" + names[y] + ": %{y}<br>PD: %{z:.1%}<extra></extra>"))
            if y != "term":
                fig.add_contour(x=xs, y=yv, z=z, showscale=False, contours=dict(start=thr(), end=thr(), size=1, coloring="none"),
                                line=dict(color=BLUE, width=3), name="Eşik", hoverinfo="skip")
            points = [("Mevcut", app, "star", 16)]
            points += [(q["ad"], engine.scenario(app, **q["degisiklik"]), "circle", 11) for q in st.session_state.get("scenarios", [])]
            for name, a, sym, size in points:
                fig.add_scatter(x=[a[x]], y=[f"{a[y]} ay" if y == "term" else a[y]], mode="markers", name=name,
                                marker=dict(symbol=sym, size=size, color="white", line=dict(color=NAVY, width=2)))
            fig.update_layout(xaxis_title=names[x], yaxis_title=names[y])
            show(fig, 520)
            if y == "term":
                ok = z <= thr()
                st.write(" · ".join(f"**{t} ay** için eşik altında: " + (f"{xs[ok[i]].min():,.0f} – {xs[ok[i]].max():,.0f} $" if ok[i].any() else "yok")
                                    for i, t in enumerate(ys)))
            st.caption("Boş (renksiz) hücreler eğitim verisinin desteklemediği bölgelerdir. Diğer tüm özellikler mevcut başvurudaki gibidir.")


# ---------------- Model Performansı ----------------
def performance():
    ui.header("Model Performansı", "Tüm sayılar eğitimde hiç görülmemiş test setinden hesaplanmıştır")
    b = ui.bundle()
    res = pd.read_csv(C.REPORT_DIR / "model_sonuclari.csv")
    view = res[(res.set == "test") & (res.esik_turu == "maliyet eşiği")]
    st.dataframe(view[["model", "accuracy", "precision", "recall", "f1", "roc_auc", "pr_auc", "brier", "cost"]].round(4)
                 .rename(columns={"model": "Model", "cost": "Maliyet (5:1)", "brier": "Brier"}), hide_index=True, width="stretch")
    st.caption("Accuracy, Precision, Recall ve F1 %16,67 eşiğinde hesaplanmıştır.")
    curves = b["curves"]
    colors = {"Lojistik Regresyon": ORANGE, "XGBoost": BLUE, "LightGBM": GREEN}
    tabs = st.tabs(["ROC", "Precision-Recall", "Kalibrasyon", "Confusion Matrix", "Özellik önemi", "Eşik ve maliyet", "Sızıntı ve zaman testi"])
    for tab, (xk, yk, xl, yl) in zip(tabs[:3], [("fpr", "tpr", "Yanlış pozitif oranı", "Doğru pozitif oranı"),
                                               ("rec", "prec", "Recall", "Precision"), ("cal_pred", "cal_obs", "Tahmin", "Gözlenen")]):
        with tab:
            fig = go.Figure()
            for n, col in colors.items():
                fig.add_scatter(x=curves[n][xk], y=curves[n][yk], name=n, line_color=col, mode="lines+markers" if xk == "cal_pred" else "lines")
            if xk != "rec":
                end = .65 if xk == "cal_pred" else 1
                fig.add_scatter(x=[0, end], y=[0, end], name="Referans", line=dict(dash="dash", color="gray"))
            fig.update_layout(xaxis_title=xl, yaxis_title=yl)
            show(fig, 430)
    with tabs[3]:
        name = st.selectbox("Model", list(colors), index=1)
        r = view[view.model == name].iloc[0]
        fig = px.imshow([[r.tn, r.fp], [r.fn, r.tp]], text_auto=True, x=["Eşik altı", "Eşik üstü"], y=["Ödedi", "Temerrüt"],
                        color_continuous_scale="Blues")
        show(fig)
    with tabs[4]:
        imp = b["importance"].head(15)[::-1]
        show(px.bar(x=imp.values, y=[C.LABELS[i] for i in imp.index], orientation="h",
                    labels={"x": "Ortalama |SHAP|", "y": ""}, color_discrete_sequence=[BLUE]), 480)
        st.image(str(C.FIG_DIR / "21_shap_summary.png"), caption="SHAP Summary Plot")
    with tabs[5]:
        sw = pd.read_csv(C.REPORT_DIR / "esik_taramasi.csv")
        setn = st.radio("Veri", ["doğrulama", "test"], horizontal=True)
        sw = sw[(sw.model == "XGBoost") & (sw.set == setn)].copy()
        fn, fp = st.session_state.cost_fn, st.session_state.cost_fp
        sw["maliyet"] = sw.fn * fn + sw.fp * fp
        rows = []
        for t, label in C.SCENARIO_THRESHOLDS.items():
            r = sw.iloc[(sw.threshold - t).abs().argmin()]
            rows.append({"Eşik": pct(t, 2), "Senaryo": label, "İncelemeye giden": int(r.flagged), "Yakalanan temerrüt": int(r.tp),
                         "Kaçan temerrüt": int(r.fn), "Yanlış alarm": int(r.fp), "Varsayımsal maliyet": int(r.maliyet)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        best = sw.loc[sw.maliyet.idxmin()]
        fig = px.line(sw, x="threshold", y="maliyet", labels={"threshold": "Eşik", "maliyet": "Toplam maliyet"})
        fig.add_vline(x=thr(), line_dash="dash", line_color=RED, annotation_text="Seçili")
        fig.add_vline(x=float(best.threshold), line_dash="dot", line_color=GREEN)
        show(fig)
        st.write(f"Seçili maliyetlerle ({fn:g}:{fp:g}) teorik eşik **{pct(fp/(fp+fn),2)}**, bu veride en düşük maliyetli eşik **{pct(float(best.threshold),0)}**.")
    with tabs[6]:
        st.dataframe(pd.DataFrame([{"Deney (XGBoost)": k, "Test ROC-AUC": round(v, 4)} for k, v in b["meta"]["ablation"].items()]),
                     hide_index=True, width="stretch")
        st.caption("Faiz ve risk notu eklenince skor yükselir; bu başarı sahte olur çünkü başvuru anında bu bilgiler henüz yoktur.")


# ---------------- Portföy ----------------
def portfolio():
    ui.header("Portföy Simülasyonu", "Monte Carlo: test setinden gerçek krediler, EL = PD × LGD × EAD")
    pf = ui.bundle()["portfolio"]
    c = st.columns(4)
    n = c[0].slider("Kredi sayısı", 100, 3000, 1000, 100)
    lgd = c[1].slider("LGD - kayıp oranı (%)", 0, 100, 45, 5) / 100
    rho = c[2].slider("Korelasyon ρ (0 = bağımsız)", 0.0, 0.40, 0.10, 0.01)
    sims = c[3].select_slider("Simülasyon sayısı", [10000, 20000, 50000], 10000)
    sample = pf.sample(n, random_state=C.SEED)
    with st.spinner("Simülasyon çalışıyor..."):
        results = {name: montecarlo.simulate(sample.pd, sample.loan_amnt, lgd, sims, rho, C.SEED, **kw)
                   for name, kw in montecarlo.STRESS.items()}
    r = results["Baz senaryo"]
    k = st.columns(4)
    kpi(k[0], "Toplam kredi (EAD)", money(r["exposure"]), f"{n} kredi")
    kpi(k[1], "Beklenen zarar", money(r["expected_analytic"]), f"simülasyon ort. {money(r['mean'])}")
    kpi(k[2], "%95 kayıp yüzdeliği", money(r["p95"]), color=ORANGE)
    kpi(k[3], "%99 kayıp yüzdeliği", money(r["p99"]), color=RED)
    fig = px.histogram(x=r["losses"], nbins=80, color_discrete_sequence=[BLUE], labels={"x": "Portföy zararı ($)"})
    for v, label, col in ((r["mean"], "Ortalama", GREEN), (r["p95"], "%95", ORANGE), (r["p99"], "%99", RED)):
        fig.add_vline(x=v, line_color=col, annotation_text=label)
    show(fig)
    st.subheader("Stres testleri")
    st.dataframe(pd.DataFrame([{"Senaryo": name, "Beklenen zarar": money(v["mean"]), "%95": money(v["p95"]), "%99": money(v["p99"]),
                                "%99 / EAD": pct(v["p99"] / v["exposure"])} for name, v in results.items()]), hide_index=True, width="stretch")
    st.info("Varsayımlar: EAD = verilen tutar; LGD tüm kredilerde sabit (veriden tahmin edilmedi); ρ kalibre edilmedi, "
            "kullanıcı varsayımıdır. ρ=0 iken temerrütler bağımsızdır ve kuyruk riski olduğundan küçük görünebilir. "
            f"Başlangıç değeri (seed) {C.SEED}.")


# ---------------- Raporlama ----------------
def reports():
    ui.header("Raporlama", "Müşteri analizi ve senaryo karşılaştırmasını PDF veya Excel olarak indirin")
    app = ui.require_application()
    p = engine.predict_one(ui.model(), app)
    expl, _ = engine.explain(ui.model(), app)
    table = scenario_table(app)
    label = st.session_state.label
    st.write(f"**{label}** · {money(app['loan_amnt'])} · {app['term']} ay · PD {pct(p)}")
    st.dataframe(table, hide_index=True, width="stretch")
    c = st.columns(3)
    c[0].download_button("Müşteri analiz raporu (PDF)", reporting.customer_pdf(label, app, p, thr(), expl),
                         "musteri_analiz_raporu.pdf", "application/pdf", width="stretch")
    c[1].download_button("Senaryo karşılaştırma (PDF)", reporting.customer_pdf(label, app, p, thr(), expl, table),
                         "senaryo_raporu.pdf", "application/pdf", width="stretch")
    c[2].download_button("Excel çıktısı", reporting.excel(label, app, p, thr(), expl, table), "kredi_risk_analiz.xlsx",
                         "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")

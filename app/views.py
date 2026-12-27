"""Uygulama sayfaları."""
from datetime import datetime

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
def summary():
    ui.header("Özet", "Bu bilgisayarda kaydedilen başvuru analizleri")
    df = storage.load("analiz", ui.db_path())
    if len(df) < 5:
        apps = [ui.example_application(i) for i in range(25)]
        probs = engine.predict_many(ui.model(), apps)
        a, b = st.columns([3, 1], vertical_alignment="center")
        a.info("Henüz kayıtlı analiz yok. Aşağıda 25 gerçek test kaydı örnek olarak gösteriliyor." if df.empty
               else "Az sayıda kayıt var. İsterseniz 25 gerçek test kaydını ekleyebilirsiniz.")
        if b.button("Bu 25 kaydı ekle", key="seed", width="stretch"):
            for i, (x, p) in enumerate(zip(apps, probs)):
                storage.save(f"Test örneği #{i+1}", x, float(p), thr(), path=ui.db_path())
            st.rerun()
        if df.empty:
            now = datetime.now().isoformat(timespec="seconds")
            df = pd.DataFrame([{**x, "pd": float(p), "label": f"Test örneği #{i+1}", "created": now} for i, (x, p) in enumerate(zip(apps, probs))])
    above = int((df.pd > thr()).sum())
    c = st.columns(4)
    kpi(c[0], "Toplam analiz", len(df))
    kpi(c[1], "Ortalama ödememe ihtimali", pct(df.pd.mean()))
    kpi(c[2], "Eşik üstü", above, "ek inceleme", ORANGE)
    kpi(c[3], "Eşik altı", len(df) - above, f"eşik {pct(thr(), 2)}", GREEN)
    a, b = st.columns(2)
    counts = df.pd.map(engine.risk_class).value_counts().reindex(["Düşük", "Orta", "Yüksek"]).fillna(0)
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=.62, sort=False,
                           marker_colors=[GREEN, ORANGE, RED]))
    fig.update_layout(title="Risk dağılımı")
    with a:
        show(fig)
    with b:
        if len(df) < 5:
            st.caption("Kredi tutarı dağılımı en az 5 analizden sonra gösterilir.")
        else:
            fig = px.histogram(df, x="loan_amnt", nbins=20, color_discrete_sequence=[BLUE], title="Kredi tutarı dağılımı",
                               labels={"loan_amnt": "Tutar ($)"})
            fig.update_yaxes(title="Adet")
            show(fig)
    st.subheader("Son analizler")
    view = df.head(15)[["created", "label", "loan_amnt", "term", "annual_inc", "pd"]].copy()
    view["created"] = view.created.str.replace("T", " ").str[:16]
    view["sınıf"] = view.pd.map(engine.risk_class)
    ui.table(["Başvuru", "Tarih", "Tutar", "Vade", "Gelir", "Risk", "Sınıf"],
             [[r.label, r.created, money(r.loan_amnt), f"{r.term} ay", money(r.annual_inc), pct(r.pd), r.sınıf] for r in view.itertuples()])
    with st.expander("Geçmişi temizle"):
        if st.checkbox("Tüm analiz kayıtlarını silmek istiyorum") and st.button("Kayıtları sil"):
            storage.clear("analiz", ui.db_path())
            st.rerun()


# ---------------- Başvuru Analizi ----------------
HISTORY = ["credit_history_years", "open_acc", "total_acc", "mort_acc", "revol_bal", "revol_util", "pub_rec", "pub_rec_bankruptcies"]


def _load_example(save=True):
    n = st.session_state.get("ex_next", ui.first_example())
    app = ui.example_application(n)
    st.session_state.ex_next = (n + 1) % len(ui.bundle()["examples"])
    st.session_state.form = app
    st.session_state.ad = ""
    st.session_state.form_ver = st.session_state.get("form_ver", 0) + 1
    st.session_state.form_errors = []
    ui.set_application(app, f"Test örneği #{n + 1}")
    if save:
        storage.save(st.session_state.label, app, engine.predict_one(ui.model(), app), thr(), path=ui.db_path())


def start():
    """İlk açılışta hiçbir sayfa boş kalmasın: gerçek test kaydı yüklenir, geçmişe yazılmaz."""
    if "started" not in st.session_state:
        st.session_state.started = True
        _load_example(save=False)


def _new_application():
    st.session_state.form = {}
    st.session_state.ad = ""
    st.session_state.form_ver = st.session_state.get("form_ver", 0) + 1
    st.session_state.form_errors = []
    st.session_state.pop("app", None)


def _form():
    d = st.session_state.get("form", {})
    v = st.session_state.get("form_ver", 0)

    def num(col, field, step=1.0, label=None, help=None, fmt="%.0f"):
        default = d.get(field)
        return col.number_input(label or C.LABELS[field], value=None if default is None else float(default), step=step,
                                key=f"f{v}_{field}", help=help, format=fmt, placeholder="Giriniz")

    def sel(col, field, options, fmt):
        default = d.get(field, options[0])
        return col.selectbox(C.LABELS[field], options, index=options.index(default) if default in options else 0,
                             format_func=fmt, key=f"f{v}_{field}")

    with st.form(f"basvuru{v}"):
        st.markdown("**Kredi talebi**")
        name = st.text_input("Ad (modele verilmez, kaydedilmez)", value=st.session_state.get("ad", ""), key=f"f{v}_ad", placeholder="İsteğe bağlı")
        app = {"loan_amnt": num(st, "loan_amnt", 500.0, "İstenen tutar ($)")}
        a, b = st.columns(2)  # satır satır: telefonda alan sırası bozulmaz
        app["term"] = sel(a, "term", [36, 60], lambda x: f"{x} ay")
        app["annual_inc"] = num(b, "annual_inc", 1000.0, "Yıllık gelir ($)")
        st.markdown("**Başvuran**")
        a, b = st.columns(2)
        app["dti"] = num(a, "dti", label="Borç / gelir (%)", help="Aylık borç ödemesi / aylık gelir. Konut kredisi ve bu kredi hariç.", fmt="%.2f")
        app["emp_length"] = num(b, "emp_length", help="0 = 1 yıldan az, 10 = 10 yıl ve üzeri. Bilinmiyorsa boş bırakın.")
        app["home_ownership"] = sel(st, "home_ownership", C.RAW_CATEGORICAL["home_ownership"], C.TR_VALUES.get)
        app["purpose"] = sel(st, "purpose", C.RAW_CATEGORICAL["purpose"], C.TR_VALUES.get)
        with st.expander("Kredi geçmişi bilgileri", expanded=not d or bool(st.session_state.get("form_errors"))):
            a, b = st.columns(2)
            for i, f in enumerate(HISTORY):
                app[f] = num(a if i % 2 == 0 else b, f, fmt="%.1f" if f in ("revol_util", "credit_history_years") else "%.0f")
            app["application_type"] = sel(st, "application_type", C.RAW_CATEGORICAL["application_type"], C.TR_VALUES.get)
        ok = st.form_submit_button("Riski hesapla", type="primary", width="stretch")
    if ok:
        errors, warnings = engine.validate(app, ui.support())
        st.session_state.form = app
        st.session_state.ad = name.strip()[:40]
        st.session_state.form_errors = errors
        if errors:
            st.session_state.pop("app", None)
        else:
            ui.set_application(app, "Başvuru")
            st.session_state.form_warnings = warnings
            storage.save("Başvuru", app, engine.predict_one(ui.model(), app), thr(), path=ui.db_path())
        st.rerun()
    if st.session_state.get("form_errors"):
        st.error("Lütfen şu alanları düzeltin:\n\n" + "\n".join(f"- {e}" for e in st.session_state.form_errors))


def application():
    a, b, c = st.columns([2.4, .8, 1], vertical_alignment="center")
    a.title("Kredi başvurusu analizi")
    b.button("Yeni başvuru", key="new_application", on_click=_new_application, width="stretch", help="Formu boşaltır.")
    c.button("Başka örnek başvuru" if "app" in st.session_state else "Örnek başvuru", key="load_example", on_click=_load_example,
             width="stretch", help="Modelin eğitimde görmediği gerçek bir test kaydını doldurur ve hesaplar.")
    with st.container(key="analysis"):
        left, right = st.columns([1.1, 2], gap="large")
    with left:
        _form()
    with right:
        if "app" not in st.session_state:
            st.info("Başvuru bilgilerini girip **Riski hesapla** deyin ya da **Örnek başvuru** ile deneyin.")
        else:
            _result(st.session_state.app)


def _rate():
    return st.session_state.get("rate", 11.0)


def _num(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",")


def _result(app):
    model, s = ui.model(), ui.support()
    p = engine.predict_one(model, app)
    for w in engine.support_warnings(app, s):
        st.warning(w)
    pts, need = engine.points(p), engine.points(thr())
    pay = engine.installment(app["loan_amnt"], app["term"], _rate())
    best = engine.optimize(model, app, s, thr())["best"]
    if best is None:
        offer = ("Önerilen tutar", "Yok", "denenen tutarların hiçbiri uymuyor")
    else:
        bpay = engine.installment(best["loan_amnt"], int(best["term"]), _rate())
        offer = ("Önerilen en yüksek tutar", money(best["loan_amnt"]), f"{int(best['term'])} ay · ayda {money(bpay)}")
    name = st.session_state.get("ad")
    if not name and st.session_state.label.startswith("Test örneği"):
        name = st.session_state.label
    who = f"{name + ' · ' if name else ''}{money(app['loan_amnt'])} · {app['term']} ay"
    ui.hero(who, p <= thr(), [("Ödememe ihtimali", pct(p), f"sınır {pct(thr())}"),
                              ("Puan", _num(pts), f"100 üzerinden · gereken {need:.0f}"),
                              ("Aylık taksit", money(pay), f"aylık gelire oranı {pct(pay / (app['annual_inc'] / 12))}"),
                              offer], pts, need, "Çubuk puanı, çizgi gereken puanı gösterir. Karar desteğidir; onay veya ret vermez.")
    t1, t2, t3, t4 = st.tabs(["Nedenler", "Öneri", "Senaryo dene", "Teknik detay"])
    with t1:
        _reasons_tab(app)
    with t2:
        _offer_tab(app, p, pay, best)
    with t3:
        _try_scenarios(app)
    with t4:
        _details(app)


def _reasons_tab(app):
    expl, _ = engine.explain(ui.model(), app)
    top = max(expl.katki.abs().max(), 1e-9)
    for title, rows, color in (("Riski artıran", expl[expl.katki > 0].head(3), "#FBBF24"),
                               ("Riski azaltan", expl[expl.katki < 0].head(3), "#34D399")):
        ui.table([title, "Bu başvuruda", "Etki gücü"], [[r.ad, r.deger, ui.bar(abs(r.katki) / top, color)] for r in rows.itertuples()])
    helps = engine.what_would_help(ui.model(), app, ui.typical())
    if helps:
        ui.table(["Puanı ne artırır?", "Yeni puan", "Fark"], [[t, _num(v), "+" + _num(g)] for t, v, g in helps])
    st.caption("Modelin davranışını gösterir; neden-sonuç kanıtı veya tavsiye değildir.")


def _offer_tab(app, p, pay, best):
    if best is None:
        st.info(f"Denenen tutar ve vadelerin hiçbiri {engine.points(thr()):.0f} puana ulaşmadı.")
        return
    amount, months = best["loan_amnt"], int(best["term"])
    new = engine.scenario(app, loan_amnt=amount, term=months)
    bp = engine.predict_one(ui.model(), new)
    bpay = engine.installment(amount, months, _rate())
    income = app["annual_inc"] / 12
    ui.table(["", "Talep", "Öneri"], [
        ["Tutar", money(app["loan_amnt"]), f"<b>{money(amount)}</b>"], ["Vade", f"{app['term']} ay", f"{months} ay"],
        ["Aylık taksit", money(pay), money(bpay)], ["Taksit / aylık gelir", pct(pay / income), pct(bpay / income)],
        ["Ödememe ihtimali", pct(p), pct(bp)], ["Puan", _num(engine.points(p)), _num(engine.points(bp))]])
    if thr() < .30:
        alt = engine.optimize(ui.model(), app, ui.support(), .30)["best"]
        if alt:
            st.markdown(f"Gereken puan **70** olsaydı en yüksek tutar **{money(alt['loan_amnt'])}** olurdu.".replace("$", "\\$"))
    st.caption(f"Yıllık faiz %{_rate():g} varsayılır. Faiz yalnızca taksit hesabındadır, puanı etkilemez.")


def _try_scenarios(app):
    s = ui.support()
    with st.form("try_form", border=False):
        a, b, c = st.columns([1, 1, .6], vertical_alignment="bottom")
        amount = a.number_input("Denenecek tutar ($)", float(s["loan_min"]), float(s["loan_max"]),
                                float(min(max(app["loan_amnt"], s["loan_min"]), s["loan_max"])), 500.0, format="%.0f", key="try_amt")
        income = b.number_input("Denenecek yıllık gelir ($)", 1000.0, None, float(max(app["annual_inc"], 1000)), 1000.0, format="%.0f", key="try_inc")
        add = c.form_submit_button("Senaryo ekle", width="stretch")
    if add:
        st.session_state.scenarios.append({"ad": f"Senaryo {len(st.session_state.scenarios) + 1}",
                                           "degisiklik": dict(loan_amnt=amount, annual_inc=income)})
    rows = [("Mevcut başvuru", {})] + [(x["ad"], x["degisiklik"]) for x in st.session_state.scenarios]
    apps = [engine.scenario(app, **ch) for _, ch in rows]
    probs = engine.predict_many(ui.model(), apps)
    ui.table(["Senaryo", "Gelir", "Tutar", "Risk", "Puan", "Durum"],
             [[n, money(x["annual_inc"]), money(x["loan_amnt"]), pct(float(p)), _num(engine.points(float(p))),
               "Eşiğe uygun" if p <= thr() else "Eşiği aşıyor"] for (n, _), x, p in zip(rows, apps, probs)])


def _details(app):
    p = engine.predict_one(ui.model(), app)
    cls = engine.risk_class(p)
    c = st.columns(3)
    kpi(c[0], "Ödememe ihtimali (PD)", pct(p), "temerrüt olasılığı", ui.CLASS_COLOR[cls])
    kpi(c[1], "Risk sınıfı", cls, f"<{pct(C.RISK_LOW,0)} düşük · ≥{pct(C.RISK_HIGH,0)} yüksek", ui.CLASS_COLOR[cls])
    kpi(c[2], "Teknik risk puanı", int(engine.score(p)), "300-850 ölçeği, yüksek puan düşük risk")
    st.dataframe(pd.DataFrame([{k: pct(v) for k, v in engine.ratios(app).items()}]), hide_index=True, width="stretch")
    expl, base = engine.explain(ui.model(), app)
    t1, t2, t3, t4 = st.tabs(["Risk faktörleri", "Katkı grafiği (SHAP)", "Lojistik regresyon adım adım", "Puan formülü"])
    with t1:
        st.caption("SHAP: her bilginin tahmini yukarı mı aşağı mı ittiğini gösterir. Log-odds, modelin iç hesap birimidir; yüzde puan değildir.")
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
                          "İhtimal (%)": round(float(p) * 100, 2), "Puan": round(engine.points(float(p)), 1), "Değişim (yüzde puan)": round(float(p - base_p) * 100, 2),
                          "Eşik": "Altında" if p <= thr() else "Üstünde"} for (n, _), a, p in zip(specs, apps, probs)])


def _show_scenarios(table):
    ui.table(["Senaryo", "Tutar", "Vade", "Gelir", "Risk", "Puan", "Değişim", "Durum"],
             [[r["Senaryo"], money(r["Tutar"]), f"{r['Vade']} ay", money(r["Gelir"]), pct(r["İhtimal (%)"] / 100), _num(r["Puan"]),
               f"{r['Değişim (yüzde puan)']:+.1f}".replace(".", ","), "Eşiğe uygun" if r["Eşik"] == "Altında" else "Eşiği aşıyor"]
              for r in table.to_dict("records")])


def whatif():
    st.caption("Tutarı, vadeyi veya geliri değiştirin; aynı model yeni bilgilerle tekrar hesaplar.")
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
    kpi(c[3], "Kredi/gelir", pct(new["loan_amnt"] / new["annual_inc"]), "borç/gelir %" + f"{new['dti']:.1f}".replace(".", ","))
    amounts = np.linspace(max(1000, s["loan_min"]), s["loan_max"], 80)
    fig = go.Figure()
    for t, col in ((36, BLUE), (60, ORANGE)):
        pts = pd.DataFrame([engine.scenario(app, loan_amnt=x, term=t, annual_inc=income) for x in amounts])
        y = np.where(engine.supported(pts, s), ui.model().predict_pd(pts) * 100, np.nan)
        fig.add_scatter(x=amounts, y=y, name=f"{t} ay", line_color=col)
    fig.add_hline(y=thr() * 100, line_dash="dash", line_color=RED, annotation_text="Eşik")
    fig.add_scatter(x=[amt], y=[p1 * 100], mode="markers", name="Senaryo", marker=dict(size=13, color=GREEN))
    fig.update_layout(title="Risk değişimi: tutar ve vade", xaxis_title="Kredi tutarı ($)", yaxis_title="İhtimal (%)")
    show(fig, 320)
    if st.button("Bu senaryoyu kaydet", key="save_scenario"):
        name = f"Kayıtlı #{len(st.session_state.scenarios)+1}"
        st.session_state.scenarios.append({"ad": name, "degisiklik": dict(loan_amnt=amt, term=term, annual_inc=income)})
        storage.save(f"{st.session_state.label} · {name}", new, p1, thr(), kind="senaryo", path=ui.db_path())
        st.toast("Senaryo kaydedildi")
    st.subheader("Senaryo karşılaştırması")
    table = scenario_table(app)
    _show_scenarios(table)
    fig = px.bar(table, x="Senaryo", y="İhtimal (%)", color="Eşik", color_discrete_map={"Altında": GREEN, "Üstünde": ORANGE},
                 category_orders={"Senaryo": table.Senaryo.tolist()})
    fig.update_layout(showlegend=False, xaxis_title=None)
    fig.add_hline(y=thr() * 100, line_dash="dash", line_color=RED)
    show(fig, 340)
    st.info("Gelir artışı senaryoları varsayımsaldır; müşterinin bugün yapabileceği bir öneri değildir. Kredi geçmişi gibi "
            "bugün değiştirilemeyen özellikler simülasyona açılmamıştır.")


# ---------------- Optimizasyon ----------------
def optimization():
    st.caption("Tüm tutar ve vade seçenekleri denenir; inceleme eşiğini aşmayan en yüksek tutar bulunur.")
    app = ui.require_application()
    s = ui.support()
    c = st.columns(4)
    lo = c[0].number_input("Minimum tutar ($)", float(s["loan_min"]), float(s["loan_max"]), 1000.0, 500.0, format="%.0f")
    hi = c[1].number_input("Maksimum tutar ($)", float(s["loan_min"]), float(s["loan_max"]), float(s["loan_max"]), 500.0, format="%.0f")
    step = c[2].number_input("Arama adımı ($)", 100.0, 5000.0, 500.0, 100.0, format="%.0f")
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
                                "İhtimal": pct(v["pd"]) if v else "-"} for t, v in r["by_term"].items()]), hide_index=True, width="stretch")
    g = r["grid"].copy()
    g["İhtimal (%)"] = np.where(g.destekli, g.pd * 100, np.nan)
    g["Vade"] = g.term.astype(str) + " ay"
    fig = px.line(g, x="loan_amnt", y="İhtimal (%)", color="Vade", labels={"loan_amnt": "Kredi tutarı ($)"},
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
    st.caption(f"Yeşil: düşük risk (<{pct(C.RISK_LOW,0)}), turuncu: orta, kırmızı: yüksek (≥{pct(C.RISK_HIGH,0)}). Mavi çizgi inceleme eşiğidir.")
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
    st.caption("Tüm sayılar modelin eğitimde hiç görmediği test verisinden hesaplanmıştır. SHAP: her bilginin tahmine katkısı.")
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
    st.caption("Çok sayıda kredi birlikte verilirse toplam zarar ne olur? (Monte Carlo: beklenen zarar = ihtimal x kayıp oranı x tutar)")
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
    st.caption("Son hesaplanan başvurunun raporunu PDF veya Excel olarak indirin.")
    app = ui.require_application()
    p = engine.predict_one(ui.model(), app)
    expl, _ = engine.explain(ui.model(), app)
    table = scenario_table(app)
    label = st.session_state.label
    st.write(f"**{label}** · {money(app['loan_amnt'])} · {app['term']} ay · ödememe ihtimali {pct(p)}")
    _show_scenarios(table)
    c = st.columns(3)
    c[0].download_button("Müşteri analiz raporu (PDF)", reporting.customer_pdf(label, app, p, thr(), expl),
                         "musteri_analiz_raporu.pdf", "application/pdf", width="stretch")
    c[1].download_button("Senaryo karşılaştırma (PDF)", reporting.customer_pdf(label, app, p, thr(), expl, table),
                         "senaryo_raporu.pdf", "application/pdf", width="stretch")
    c[2].download_button("Excel çıktısı", reporting.excel(label, app, p, thr(), expl, table), "kredi_risk_analiz.xlsx",
                         "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")

# ---------------- Birleşik sayfalar ----------------
def scenarios():
    ui.header("Senaryolar", "Koşullar değişirse risk ne olur?")
    if "app" in st.session_state:
        x = st.session_state.app
        st.markdown(f"Başvuru: **{st.session_state.label}** · {money(x['loan_amnt'])} · {x['term']} ay".replace("$", "\\$"))
    parts = {"Ne olursa?": whatif, "En yüksek tutar": optimization, "Risk haritası": risk_map, "Portföy": portfolio}
    parts[st.radio("Bölüm", list(parts), horizontal=True, key="sc_part", label_visibility="collapsed")]()


def model_report():
    ui.header("Model ve Rapor", "Rapor indirin veya modelin başarısını inceleyin")
    parts = {"Rapor indir": reports, "Model başarısı": performance}
    parts[st.radio("Bölüm", list(parts), horizontal=True, key="mr_part", label_visibility="collapsed")]()

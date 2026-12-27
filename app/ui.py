"""Ortak görsel bileşenler, durum yönetimi ve model yükleme."""
import base64
import html
import math
import os
import plotly.graph_objects as go
import streamlit as st
from kredi_risk import config as C, engine, storage
from kredi_risk.model import load_bundle

NAVY, BLUE, GREEN, ORANGE, RED = "#0F172A", "#2563EB", "#10B981", "#F59E0B", "#EF4444"
CLASS_COLOR = {"Düşük": GREEN, "Orta": ORANGE, "Yüksek": RED}
DARK = dict(card="#111C33", text="#F1F5F9", muted="#94A3B8", track="#24324F", warn="#3B2A06", warntx="#FCD34D", okbg="#0E2A22", oktx="#A7F3D0", num="#FBBF24", good="#34D399")
LIGHT = dict(card="#FFFFFF", text="#0F172A", muted="#475569", track="#E2E8F0", warn="#FFFBEB", warntx="#92400E", okbg="#ECFDF5", oktx="#065F46", num="#B45309", good="#047857")

CSS = """<style>
.block-container{padding-top:4rem;max-width:1280px}
.kpi,.card{background:%(card)s;border:1px solid rgba(148,163,184,.18);border-radius:16px}
.kpi{padding:16px 18px;min-height:112px;margin-bottom:.6rem}
.kpi .t{font-size:.8rem;color:%(muted)s}
.kpi .v{font-size:1.65rem;font-weight:700;margin:4px 0}
.kpi .s{font-size:.8rem;color:%(muted)s}
.card{padding:20px;text-align:center;margin-bottom:.8rem}
.card img{width:100%%;max-width:360px}
.pill{display:inline-block;border-radius:999px;padding:10px 18px;font-weight:600}
.muted{color:%(muted)s;font-size:.85rem;margin-top:8px}
.reasons{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:1rem}
.reasons .card{text-align:left;padding:14px 16px;margin:0}
.reasons .v{font-size:1.35rem;font-weight:700;color:%(num)s}
.reasons .s{font-size:.82rem}
.note{border-radius:14px;padding:16px 20px;margin-bottom:.8rem}
h1{font-size:1.75rem!important;letter-spacing:-.02em;padding-bottom:.2rem!important}
h2,h3{font-size:1.1rem!important}
[data-testid="stNumberInputStepDown"],[data-testid="stNumberInputStepUp"]{display:none}
.hero{background:%(card)s;border:1px solid rgba(148,163,184,.18);border-radius:18px;padding:22px 24px;margin-bottom:.6rem}
.hero .top{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center}
.hero .who{font-size:1.15rem;font-weight:700}
.chip{border-radius:999px;padding:6px 14px;font-weight:600;font-size:.85rem}
.tiles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin:20px 0 18px}
.tiles .l{font-size:.78rem;color:%(muted)s}
.tiles .n{font-size:1.75rem;font-weight:700;letter-spacing:-.02em;line-height:1.35;white-space:nowrap}
.tiles .h{font-size:.78rem;color:%(muted)s}
.track{position:relative;height:8px;border-radius:8px;background:%(track)s}
.track i{display:block;height:100%%;border-radius:8px}
.track b{position:absolute;top:-4px;width:3px;height:16px;background:%(text)s;border-radius:2px}
.foot{font-size:.75rem;color:%(muted)s;margin-top:10px}
.tbl{width:100%%;border-collapse:collapse;font-size:.9rem;margin-bottom:.6rem}
.tbl tr,.tbl th,.tbl td{border-left:0!important;border-right:0!important}
.tbl th:first-child{width:34%%}
.tbl th{border-top:0!important;font-size:.75rem;font-weight:600;color:%(muted)s;text-align:right;padding:6px 8px}
.tbl td{padding:9px 8px;text-align:right;border:0;border-top:1px solid rgba(148,163,184,.18)}
.tbl th:first-child,.tbl td:first-child{text-align:left}
.tbl td.bar{width:28%%}
@media (max-width:900px){.tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.st-key-analysis>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]>div{width:100%%!important}
.st-key-analysis>[data-testid="stLayoutWrapper"]>[data-testid="stHorizontalBlock"]{flex-direction:column-reverse}}
[data-testid="stSidebarNav"] a{padding:.55rem .75rem;border-radius:10px}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:#2563EB}
[data-testid="stSidebarNav"] a[aria-current="page"] *{color:#fff}
</style>"""


def palette():
    return LIGHT if st.context.theme.type == "light" else DARK


def inject_css():
    st.markdown(CSS % palette(), unsafe_allow_html=True)


def result_gauge(p, thr, title=None, extra=None):
    """Yarım daire gösterge (B tasarımı): dolu yay olasılık, beyaz/koyu çizgi inceleme eşiği."""
    c = palette()
    def pt(frac, r):
        a = math.pi * (1 - min(max(frac, 0), 1))
        return f"{160 + r*math.cos(a):.1f} {160 - r*math.sin(a):.1f}"
    above = p > thr
    fill = "#FBBF24" if above else "#34D399"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180" font-family="Inter,Segoe UI,Arial,sans-serif">'
           f'<path d="M{pt(0,130)} A130 130 0 0 1 {pt(1,130)}" fill="none" stroke="{c["track"]}" stroke-width="24"/>'
           f'<path d="M{pt(0,130)} A130 130 0 0 1 {pt(p,130)}" fill="none" stroke="{fill}" stroke-width="24"/>'
           f'<path d="M{pt(thr,113)} L{pt(thr,147)}" stroke="{c["text"]}" stroke-width="4"/>'
           f'<text x="160" y="148" text-anchor="middle" fill="{c["text"]}" font-size="46" font-weight="700">{pct(p)}</text>'
           f'<text x="160" y="172" text-anchor="middle" fill="{c["muted"]}" font-size="13">ödememe ihtimali</text></svg>')
    data = base64.b64encode(svg.encode()).decode()
    text = "Ek inceleme önerilir" if above else "Eşiğin altında"
    bg, tx = (c["warn"], c["warntx"]) if above else (c["okbg"], c["oktx"])
    head = f'<div style="font-size:1.35rem;font-weight:700;margin-bottom:6px">{html.escape(title)}</div>' if title else ""
    foot = f'<div style="margin-top:12px">{extra}</div>' if extra else ""
    st.markdown(f'<div class="card">{head}<img alt="Ödememe ihtimali {pct(p)}, inceleme eşiği {pct(thr, 2)}" src="data:image/svg+xml;base64,{data}"><br>'
                f'<span class="pill" style="background:{bg};color:{tx}">{text} · eşik {pct(thr, 2)}</span>'
                f'{foot}<div class="muted">Sistem onay veya ret vermez.</div></div>', unsafe_allow_html=True)


def hero(who, ok, tiles, score, need, foot):
    """Sonuç özeti: durum, dört temel rakam ve 0-100 puan çubuğu (çizgi = gereken puan)."""
    c = palette()
    bg, tx, fill = (c["okbg"], c["oktx"], "#34D399") if ok else (c["warn"], c["warntx"], "#FBBF24")
    chip = "Eşiğe uygun" if ok else "Ek inceleme önerilir"
    cells = "".join(f'<div><div class="l">{a}</div><div class="n">{b}</div><div class="h">{h}</div></div>' for a, b, h in tiles)
    st.markdown(f'<div class="hero"><div class="top"><span class="who">{html.escape(who)}</span>'
                f'<span class="chip" style="background:{bg};color:{tx}">{chip}</span></div><div class="tiles">{cells}</div>'
                f'<div class="track"><i style="width:{score:.1f}%;background:{fill}"></i><b style="left:{need:.1f}%"></b></div>'
                f'<div class="foot">{foot}</div></div>', unsafe_allow_html=True)


def table(head, rows):
    h = "".join(f"<th>{x}</th>" for x in head)
    body = "".join("<tr>" + "".join(x if str(x).startswith("<td") else f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    st.markdown(f'<table class="tbl"><tr>{h}</tr>{body}</table>', unsafe_allow_html=True)


def bar(share, color):
    return f'<td class="bar"><div class="track"><i style="width:{share*100:.0f}%;background:{color}"></i></div></td>'


def reasons(rows):
    cards = "".join(f'<div class="card"><div class="v">{r.deger}</div><div class="s">{r.ad}</div></div>' for r in rows.itertuples())
    st.markdown(f'<div class="reasons">{cards}</div>', unsafe_allow_html=True)


def note(title, text, ok=True):
    c = palette()
    bg, tx = (c["okbg"], c["oktx"]) if ok else (c["warn"], c["warntx"])
    st.markdown(f'<div class="note" style="background:{bg};color:{tx}"><strong>{title}</strong><br>{text}</div>', unsafe_allow_html=True)


@st.cache_resource(show_spinner="Model yükleniyor...")
def bundle():
    return load_bundle()


def model():
    b = bundle()
    return b["models"][b["primary"]]


def support():
    return bundle()["meta"]["support"]


def db_path():
    return C.DB_FILE if "KREDI_RISK_DB" not in os.environ else C.Path(os.environ["KREDI_RISK_DB"])


def header(title, subtitle):
    st.title(title)
    st.caption(subtitle)


def kpi(col, title, value, sub="", color=None):
    style = f' style="color:{color}"' if color else ""
    col.markdown(f'<div class="kpi"><div class="t">{title}</div><div class="v"{style}>{value}</div><div class="s">{sub}</div></div>',
                 unsafe_allow_html=True)


def pct(p, d=1):
    return f"%{p*100:.{d}f}".replace(".", ",")


def money(v):
    return f"{v:,.0f} $".replace(",", ".")


def style(fig, height=380):
    dark = st.context.theme.type == "dark"
    fig.update_layout(height=height, template="plotly_dark" if dark else "plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=40, b=10), font_family="Inter",
                      legend=dict(orientation="h", y=-0.22), separators=",.")
    return fig


def show(fig, height=380):
    st.plotly_chart(style(fig, height), width="stretch", theme=None, config={"displaylogo": False})


def gauge(p, thr):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=p * 100, number={"suffix": "%", "valueformat": ".1f"},
                                 gauge={"axis": {"range": [0, 100]}, "bar": {"color": CLASS_COLOR[engine.risk_class(p)]},
                                        "steps": [{"range": [0, C.RISK_LOW * 100], "color": "rgba(16,185,129,.18)"},
                                                  {"range": [C.RISK_LOW * 100, C.RISK_HIGH * 100], "color": "rgba(245,158,11,.18)"},
                                                  {"range": [C.RISK_HIGH * 100, 100], "color": "rgba(239,68,68,.18)"}],
                                        "threshold": {"line": {"color": BLUE, "width": 4}, "value": thr * 100}}))
    return fig


def set_application(app, label):
    st.session_state.app = dict(app)
    st.session_state.label = label
    st.session_state.scenarios = []
    for k in [k for k in st.session_state if str(k).startswith(("wi_", "try_"))]:
        del st.session_state[k]


def example_application(i):
    """Test setinden gerçek bir kayıt (eğitimde kullanılmadı)."""
    row = bundle()["examples"].iloc[i]
    app = {}
    for k in ["loan_amnt", "term", "annual_inc", "dti", "emp_length", "credit_history_years", "open_acc", "pub_rec",
              "revol_bal", "revol_util", "total_acc", "mort_acc", "pub_rec_bankruptcies", "home_ownership", "purpose", "application_type"]:
        v = row[k]
        if isinstance(v, str):
            app[k] = v
        elif v != v:          # NaN
            app[k] = None
        else:
            app[k] = int(v) if k == "term" else round(float(v), 2)
    return app


@st.cache_data
def typical():
    """Eğitimde kullanılmamış gerçek örnek kayıtlardan tipik değerler."""
    ex = bundle()["examples"]
    return {"loan_to_income": float((ex.loan_amnt / ex.annual_inc).median()), "emp_length": float(ex.emp_length.median()),
            "home_ownership": str(ex.home_ownership.mode()[0]), "purpose": str(ex.purpose.mode()[0])}


def first_example():
    """Taslaklarda kullanılan örnek (14.075 $, 32.000 $ gelir); bulunamazsa ilk test kaydı."""
    ex = bundle()["examples"]
    hit = ex.index[(ex.loan_amnt == 14075) & (ex.annual_inc == 32000)]
    return int(hit[0]) if len(hit) else 0


def require_application():
    if "app" not in st.session_state:
        st.info("Henüz bir başvuru hesaplanmadı. 'Başvuru Analizi' sayfasından girin ya da örnek bir kayıt yükleyin.")
        if st.button("Örnek başvuru yükle", type="primary", key="load_example"):
            i = first_example()
            set_application(example_application(i), f"Test örneği #{i + 1}")
            st.rerun()
        st.stop()
    return st.session_state.app

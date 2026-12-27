"""Ortak görsel bileşenler, durum yönetimi ve model yükleme."""
import base64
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
.block-container{padding-top:2.2rem;max-width:1280px}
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
[data-testid="stSidebarNav"] a{padding:.55rem .75rem;border-radius:10px}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:#2563EB}
[data-testid="stSidebarNav"] a[aria-current="page"] *{color:#fff}
</style>"""


def palette():
    return LIGHT if st.context.theme.type == "light" else DARK


def inject_css():
    st.markdown(CSS % palette(), unsafe_allow_html=True)


def result_gauge(p, thr):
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
    st.markdown(f'<div class="card"><img alt="Ödememe ihtimali {pct(p)}, inceleme eşiği {pct(thr, 2)}" src="data:image/svg+xml;base64,{data}"><br>'
                f'<span class="pill" style="background:{bg};color:{tx}">{text} · eşik {pct(thr, 2)}</span>'
                f'<div class="muted">Sistem onay veya ret vermez.</div></div>', unsafe_allow_html=True)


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
    for k in [k for k in st.session_state if str(k).startswith("wi_")]:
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

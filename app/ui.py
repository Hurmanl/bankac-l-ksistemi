"""Ortak görsel bileşenler, durum yönetimi ve model yükleme."""
import os
import plotly.graph_objects as go
import streamlit as st
from kredi_risk import config as C, engine, storage
from kredi_risk.model import load_bundle

NAVY, BLUE, GREEN, ORANGE, RED = "#0F172A", "#2563EB", "#10B981", "#F59E0B", "#EF4444"
CLASS_COLOR = {"Düşük": GREEN, "Orta": ORANGE, "Yüksek": RED}

CSS = """<style>
.block-container{padding-top:2.2rem;max-width:1320px}
.kpi{background:var(--card);border:1px solid rgba(148,163,184,.28);border-radius:14px;padding:16px 18px;min-height:112px;
     box-shadow:0 1px 3px rgba(15,23,42,.08);animation:rise .35s ease-out;margin-bottom:.6rem}
.kpi .t{font-size:.78rem;opacity:.65;letter-spacing:.02em}
.kpi .v{font-size:1.65rem;font-weight:700;margin:4px 0}
.kpi .s{font-size:.8rem;opacity:.7}
@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
</style>"""


def inject_css():
    dark = st.context.theme.type == "dark"
    st.markdown(CSS.replace("var(--card)", "#1E293B" if dark else "#FFFFFF"), unsafe_allow_html=True)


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


def require_application():
    if "app" not in st.session_state:
        st.info("Henüz bir başvuru seçilmedi. 'Yeni Başvuru' sayfasından girin veya aşağıdan gerçek bir test kaydı yükleyin.")
        if st.button("Örnek başvuru yükle (test setinden)", type="primary", key="load_example"):
            set_application(example_application(0), "Test örneği #1")
            st.rerun()
        st.stop()
    return st.session_state.app

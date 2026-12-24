"""Kredi Riski Tahminleme giriş noktası.  Çalıştırma:  streamlit run app/streamlit_app.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]

import streamlit as st
from kredi_risk import config as C
import ui, views

st.set_page_config(page_title="Kredi Riski Tahminleme", page_icon="📈", layout="wide")
ui.inject_css()
st.logo(str(Path(__file__).parent / "logo.svg"), size="large", icon_image=str(Path(__file__).parent / "logo_icon.svg"))

pages = [(views.dashboard, "Ana Dashboard", "dashboard"), (views.new_application, "Yeni Başvuru", "person_add"),
         (views.risk_analysis, "Risk Analizi", "speed"), (views.whatif, "What-If Simülasyonu", "tune"),
         (views.optimization, "Kredi Optimizasyonu", "target"), (views.risk_map, "Risk Haritası", "grid_view"),
         (views.performance, "Model Performansı", "monitoring"), (views.portfolio, "Portföy Simülasyonu", "casino"),
         (views.reports, "Raporlama", "description")]
nav = st.navigation([st.Page(f, title=t, icon=f":material/{i}:", url_path=f.__name__, default=f is views.dashboard) for f, t, i in pages])

with st.sidebar:
    st.markdown("**Risk politikası**")
    st.session_state.cost_fn = st.number_input("Yanlış negatif maliyeti", 0.5, 100.0, C.COST_FN, 0.5)
    st.session_state.cost_fp = st.number_input("Yanlış pozitif maliyeti", 0.5, 100.0, C.COST_FP, 0.5)
    presets = {"Maliyete göre": None, "Çok temkinli (%10)": .10, "Temkinli (%20)": .20, "Alternatif (%25)": .25,
               "İlk PDF örneği (%30)": .30, "Yüksek tolerans (%40)": .40, "Özel eşik": "custom"}
    choice = presets[st.selectbox("Risk iştahı", list(presets))]
    cost_thr = st.session_state.cost_fp / (st.session_state.cost_fp + st.session_state.cost_fn)
    if choice == "custom":
        st.session_state.threshold = st.slider("Risk eşiği (%)", 1.0, 80.0, round(cost_thr * 100, 1), 0.5) / 100
    else:
        st.session_state.threshold = cost_thr if choice is None else choice
    st.metric("İnceleme eşiği", ui.pct(st.session_state.threshold, 2))
    st.caption("Akademik maliyet varsayımıdır. Sistem onay/ret kararı vermez. Açık/koyu tema: sağ üst ⋮ menüsü → Settings.")

nav.run()

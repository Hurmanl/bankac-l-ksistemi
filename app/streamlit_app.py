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

pages = [(views.summary, "Özet", "home"), (views.application, "Başvuru Analizi", "speed"),
         (views.scenarios, "Senaryolar", "tune"), (views.model_report, "Model ve Rapor", "description")]
nav = st.navigation([st.Page(f, title=t, icon=f":material/{i}:", url_path=f.__name__, default=f is views.application) for f, t, i in pages])

with st.sidebar, st.expander("Bankanın kuralları"):
    cost_fn = st.session_state.get("cost_fn", C.COST_FN)
    cost_fp = st.session_state.get("cost_fp", C.COST_FP)
    presets = {"Maliyete göre": None, "Gereken puanı ben seçeyim": "custom", "Çok temkinli (90 puan)": .10,
               "5:1 maliyet (83 puan)": 1 / 6, "Temkinli (80 puan)": .20, "70 puan (en fazla %30 risk)": .30, "Yüksek tolerans (60 puan)": .40}
    choice = presets[st.selectbox("Risk iştahı", list(presets))]
    cost_thr = cost_fp / (cost_fp + cost_fn)
    if choice == "custom":
        st.session_state.threshold = 1 - st.slider("Gereken en az puan", 40, 95, round(100 * (1 - cost_thr))) / 100
    else:
        st.session_state.threshold = cost_thr if choice is None else choice
    st.metric("Gereken en az puan", f"{100 * (1 - st.session_state.threshold):.0f} / 100",
              help=f"Ödememe ihtimali en fazla {ui.pct(st.session_state.threshold, 2)}. Üstündeki başvurular ek incelemeye ayrılır.")
    st.number_input("Yıllık faiz (%), yalnızca taksit için", 0.0, 100.0, 11.0, 0.5, key="rate")
    st.number_input("Kaçan batık kredinin maliyeti", 0.5, 100.0, C.COST_FN, 0.5, key="cost_fn")
    st.number_input("Yanlış alarmın maliyeti", 0.5, 100.0, C.COST_FP, 0.5, key="cost_fp")
    st.caption("Puan, faiz ve maliyetler varsayımdır. Sistem onay/ret kararı vermez.")

views.start()
nav.run()

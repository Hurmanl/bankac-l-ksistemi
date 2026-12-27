"""Arayüz testleri: her sayfa hatasız açılır, ana etkileşimler çalışır."""
import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["summary", "application", "scenarios", "model_report"]
PARTS = ["whatif", "optimization", "risk_map", "portfolio", "performance", "reports"]


def script(page, with_app):
    import os, sys
    sys.path[:0] = [os.environ["CW_ROOT"], os.environ["CW_ROOT"] + "/app"]
    import streamlit as st
    import ui, views
    st.session_state.setdefault("threshold", 1 / 4)
    st.session_state.setdefault("cost_fn", 3.0)
    st.session_state.setdefault("cost_fp", 1.0)
    if with_app and "app" not in st.session_state:
        ui.set_application(ui.example_application(0), "Test")
    getattr(views, page)()


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    from conftest import ROOT
    monkeypatch.setenv("CW_ROOT", str(ROOT))
    monkeypatch.setenv("KREDI_RISK_DB", str(tmp_path / "ui.db"))


def run(page, with_app=True):
    at = AppTest.from_function(script, args=(page, with_app), default_timeout=90).run()
    assert not at.exception, at.exception
    return at


@pytest.mark.parametrize("page", PAGES + PARTS)
def test_sayfa_acilir(page):
    run(page)


@pytest.mark.parametrize("page", ["scenarios", "whatif", "optimization", "risk_map", "reports"])
def test_basvurusuz_sayfa_yonlendirir(page):
    at = run(page, with_app=False)
    assert at.info
    at.button(key="load_example").click().run()
    assert not at.exception and "app" in at.session_state


def test_uygulama_dolu_acilir():
    """Kullanıcı hiçbir şeye basmadan sonuç görür; örnek kayıt geçmişe yazılmaz."""
    import os
    from kredi_risk import storage
    at = AppTest.from_file(os.environ["CW_ROOT"] + "/app/streamlit_app.py", default_timeout=90).run()
    assert not at.exception, at.exception
    assert any("36,6" in m.value and "Test örneği" in m.value for m in at.markdown)
    assert storage.load("analiz", ui_db()).empty
    at.button(key="new_application").click().run()
    assert not at.exception and at.info and "app" not in at.session_state


def ui_db():
    import os
    from pathlib import Path
    return Path(os.environ["KREDI_RISK_DB"])


def test_ozet_bosken_onizleme():
    at = run("summary", with_app=False)
    assert at.info and any("Test örneği #1" in m.value for m in at.markdown)


def test_ozet_ornek_ekleme():
    at = run("summary", with_app=False)
    at.button(key="seed").click().run()
    assert not at.exception and any("Test örneği #25" in m.value for m in at.markdown)


def submit(at):
    return next(b for b in at.button if b.label == "Riski hesapla").click().run()


def test_bos_form_hata_gosterir():
    at = submit(run("application", with_app=False))
    assert at.error and not at.exception and "app" not in at.session_state


def test_ornek_basvuru_tek_tikla_sonuc():
    at = run("application", with_app=False)
    at.button(key="load_example").click().run()
    assert not at.exception and at.session_state.app["loan_amnt"] == 17000
    assert any("36,6" in m.value for m in at.markdown)
    at = submit(at)
    assert not at.exception and not at.error and at.session_state.app["annual_inc"] == 50000


def test_isim_puan_taksit_ve_senaryo():
    at = run("application", with_app=False)
    at.button(key="load_example").click().run()
    assert any(">63,4<" in m.value and "gereken 75" in m.value for m in at.markdown)
    next(t for t in at.text_input if t.label.startswith("Ad")).input("Ayşe")
    at = submit(at)
    assert any("Ayşe" in m.value for m in at.markdown)
    at.number_input(key="try_amt").set_value(1500.0)
    next(b for b in at.button if b.label == "Senaryo ekle").click().run()
    assert not at.exception and len(at.session_state.scenarios) == 1
    assert any("Senaryo 1" in m.value and "1.500 $" in m.value for m in at.markdown)


def test_bolum_secimi():
    at = run("scenarios")
    for part in ["En yüksek tutar", "Risk haritası", "Portföy", "Ne olursa?"]:
        at.radio(key="sc_part").set_value(part).run()
        assert not at.exception


def test_whatif_kaydirici_ve_kayit():
    at = run("whatif")
    amt = at.slider(key="wi_amt")
    amt.set_value(amt.value // 2 // 100 * 100).run()
    at.slider(key="wi_pct").set_value(30).run()
    at.button(key="save_scenario").click().run()
    assert not at.exception and len(at.session_state.scenarios) == 1

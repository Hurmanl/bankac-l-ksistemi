"""Arayüz testleri: her sayfa hatasız açılır, ana etkileşimler çalışır."""
import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["dashboard", "new_application", "risk_analysis", "whatif", "optimization", "risk_map", "performance", "portfolio", "reports"]


def script(page, with_app):
    import os, sys
    sys.path[:0] = [os.environ["CW_ROOT"], os.environ["CW_ROOT"] + "/app"]
    import streamlit as st
    import ui, views
    st.session_state.setdefault("threshold", 1 / 6)
    st.session_state.setdefault("cost_fn", 5.0)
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


@pytest.mark.parametrize("page", PAGES)
def test_sayfa_acilir(page):
    run(page)


@pytest.mark.parametrize("page", ["risk_analysis", "whatif", "optimization", "risk_map", "reports"])
def test_basvurusuz_sayfa_yonlendirir(page):
    at = run(page, with_app=False)
    assert at.info
    at.button(key="load_example").click().run()
    assert not at.exception


def test_dashboard_ornek_ekleme():
    at = run("dashboard", with_app=False)
    at.button(key="seed").click().run()
    assert not at.exception and at.dataframe


def test_bos_form_hata_gosterir():
    at = run("new_application", with_app=False)
    at.button[-1].click().run()
    assert at.error and not at.exception


def test_form_yukle_ve_analiz_et():
    at = run("new_application", with_app=False)
    at.button(key="load_into_form").click().run()
    at.button[-1].click().run()
    assert at.success and not at.exception


def test_whatif_kaydirici_ve_kayit():
    at = run("whatif")
    amt = at.slider(key="wi_amt")
    amt.set_value(amt.value // 2 // 100 * 100).run()
    at.slider(key="wi_pct").set_value(30).run()
    at.button(key="save_scenario").click().run()
    assert not at.exception and len(at.session_state.scenarios) == 1

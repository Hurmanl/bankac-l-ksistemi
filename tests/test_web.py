"""Web servisi testleri: sözleşme, sabit eşik, sütun sırası, defterle aynı sonuç."""
import json
import re
import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from web import api
from web.egit import veri_hazirla

istemci = TestClient(api.app)
MUSTERI = dict(yas=27, yillik_gelir=48000, ev_sahipligi="RENT", calisma_suresi=3, kredi_amaci="PERSONAL", kredi_notu="B",
               gecmis_temerrut="N", kredi_gecmisi_yili=5)
KOSUL = dict(kredi_tutari=15000, yillik_faiz_yuzde=36, vade_ay=24)


def sor(m=None, k=None, **ek):
    return istemci.post("/api/what-if", json=dict(musteri={**MUSTERI, **(m or {})}, kosullar={**KOSUL, **(k or {})}, **ek))


def test_model_defterdeki_sonucu_veriyor():
    """Kayıtlı model, defterdeki test sonuçlarını birebir üretir (ROC-AUC 0,9492; %33 eşiğinde TP=1107, FP=105)."""
    _, X, _, y = veri_hazirla()
    p = api.MODEL.predict_proba(X)[:, 1]
    assert api.META["test"]["roc_auc"] == 0.9492 and len(X) == 6482
    assert int(((p >= .33) & (y == 1)).sum()) == 1107 and int(((p >= .33) & (y == 0)).sum()) == 105


def test_servis_sonucu_dogrudan_modelle_ayni():
    _, X, _, _ = veri_hazirla()
    for _, r in X[X.calisma_suresi.notna()].head(25).iterrows():
        d = r.to_dict()
        c = sor({k: d[k] for k in MUSTERI}, {"kredi_tutari": d["kredi_tutari"]}).json()
        assert c["temerrut_olasiligi"] == pytest.approx(float(api.MODEL.predict_proba(pd.DataFrame([d])[api.SUTUNLAR])[0, 1]), abs=1e-6)


def test_faiz_ve_vade_pd_degistirmez_tutar_oran_gunceller():
    a, b, c = sor().json(), sor(k=dict(yillik_faiz_yuzde=12, vade_ay=60)).json(), sor(k=dict(kredi_tutari=12000)).json()
    assert a["temerrut_olasiligi"] == b["temerrut_olasiligi"] and a["aylik_taksit"] != b["aylik_taksit"]
    assert a["kredi_gelir_orani"] == 0.3125 and c["kredi_gelir_orani"] == 0.25 and c["temerrut_olasiligi"] != a["temerrut_olasiligi"]


def test_taksit_formulu():
    r = sor().json()
    assert r["aylik_taksit"] == 885.71 and r["toplam_faiz_maliyeti"] == pytest.approx(r["toplam_geri_odeme"] - 15000, abs=.01)
    assert sor(k=dict(yillik_faiz_yuzde=0)).json()["aylik_taksit"] == 625


def test_sabit_esik():
    for tutar in (3000, 9000, 14000, 15000, 30000):
        for notu in "ABCDEFG":
            r = sor(dict(kredi_notu=notu), dict(kredi_tutari=tutar)).json()
            assert r["karar_esigi"] == 0.33 and r["riskli"] == (r["temerrut_olasiligi"] >= .33) and r["durum"] == ("RİSKLİ" if r["riskli"] else "UYGUN")
    assert sor(karar_esigi=0.9).status_code == 422          # eşik istekle değiştirilemez


@pytest.mark.parametrize("m,k", [(dict(ad="Ayşe"), {}), (dict(faiz_orani=12), {}), (dict(temerrut=1), {}), (dict(yas=None), {}), (dict(yas=12), {}),
                                 (dict(yillik_gelir=0), {}), (dict(kredi_notu="H"), {}), (dict(calisma_suresi=20), {}), (dict(kredi_gecmisi_yili=50), {}),
                                 ({}, dict(kredi_tutari=0)), ({}, dict(kredi_tutari=None)), ({}, dict(vade_ay=0)), ({}, dict(yillik_faiz_yuzde=-1))])
def test_hatali_istek_reddedilir(m, k):
    r = sor(m, k)
    assert r.status_code == 422 and r.json()["hatalar"][0]["mesaj"]


def test_uyarilar():
    assert "Yapay veri kalıbı" in sor().json()["uyarilar"][0]
    assert sor(k=dict(kredi_tutari=12000)).json()["uyarilar"] == []
    assert any("aralığın" in u for u in sor(k=dict(kredi_tutari=100000)).json()["uyarilar"])


def test_sayfa_ve_meta():
    html = istemci.get("/").text
    assert "KREDİ RİSK KARAR DESTEK SİSTEMİ" in html and 'type="range"' not in html
    assert not re.search(r"https?://(?!www\.w3\.org)", html)          # internet olmadan da çalışır
    assert istemci.get("/static/tailwind.css").status_code == 200 and istemci.get("/api/durum").json()["karar_esigi"] == .33
    assert api.META["ozellik_sutunlari"] == list(api.MODEL.feature_names_in_)

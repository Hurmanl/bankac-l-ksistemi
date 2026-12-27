"""Kredi Risk Karar Destek Sistemi - web servisi.
Çalıştırma:  python -m web.api      (http://localhost:8600)

POST /api/what-if : başvuru + kredi koşulları -> temerrüt olasılığı ve ödeme özeti
GET  /api/durum   : model yüklü mü, eşik ve seçenekler
Tahminler yalnızca models/kredi_modeli.joblib dosyasındaki eğitilmiş modelden gelir."""
import json
import os
import socket
import sys
import threading
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator

KOK = Path(__file__).resolve().parents[1]
WEB = Path(__file__).resolve().parent
META = json.loads((KOK / "models" / "model_meta.json").read_text(encoding="utf-8"))
MODEL = joblib.load(KOK / "models" / "kredi_modeli.joblib")
SUTUNLAR = META["ozellik_sutunlari"]                 # eğitimdeki kesin sütun sırası
SABIT_ESIK = 0.33                                    # sabit karar eşiği; istekle değiştirilemez
assert META["karar_esigi"] == SABIT_ESIK, "model_meta.json eşiği 0,33 ile uyuşmuyor"

ALAN_ADI = {"yas": "Yaş", "yillik_gelir": "Yıllık gelir", "ev_sahipligi": "Ev sahipliği", "calisma_suresi": "Çalışma süresi",
            "kredi_amaci": "Kredi amacı", "kredi_notu": "Kredi notu", "gecmis_temerrut": "Geçmiş temerrüt",
            "kredi_gecmisi_yili": "Kredi geçmişi", "kredi_tutari": "Kredi tutarı", "yillik_faiz_yuzde": "Yıllık faiz oranı", "vade_ay": "Kredi vadesi"}


class Musteri(BaseModel):
    """Sabit profil. Ad gibi model dışı alanlar ile faiz_orani ve temerrut kabul edilmez."""
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    yas: int = Field(ge=20, le=99)
    yillik_gelir: float = Field(gt=0, le=10_000_000)
    ev_sahipligi: Literal["RENT", "OWN", "MORTGAGE", "OTHER"]
    calisma_suresi: float = Field(ge=0, le=60)
    kredi_amaci: Literal["PERSONAL", "EDUCATION", "MEDICAL", "VENTURE", "HOMEIMPROVEMENT", "DEBTCONSOLIDATION"]
    kredi_notu: Literal["A", "B", "C", "D", "E", "F", "G"]
    gecmis_temerrut: Literal["N", "Y"]
    kredi_gecmisi_yili: int = Field(ge=0, le=60)

    @model_validator(mode="after")
    def yasla_uyum(self):
        if self.calisma_suresi > self.yas - 14:
            raise ValueError("Çalışma süresi yaşla uyuşmuyor (en fazla yaş - 14 olabilir).")
        if self.kredi_gecmisi_yili > self.yas:
            raise ValueError("Kredi geçmişi yaştan uzun olamaz.")
        return self


class Kosullar(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    kredi_tutari: float = Field(gt=0, le=1_000_000)
    yillik_faiz_yuzde: float = Field(ge=0, le=200)
    vade_ay: int = Field(ge=1, le=360)


class Istek(BaseModel):
    model_config = ConfigDict(extra="forbid")
    musteri: Musteri
    kosullar: Kosullar


def taksit_hesapla(tutar, yillik_faiz_yuzde, vade_ay):
    """Eşit taksitli (anüite) plan. Vergi (KKDF/BSMV), sigorta ve dosya masrafı dahil değildir."""
    r = yillik_faiz_yuzde / 100 / 12
    taksit = tutar / vade_ay if r == 0 else tutar * r / (1 - (1 + r) ** -vade_ay)
    return dict(aylik_taksit=round(taksit, 2), toplam_geri_odeme=round(taksit * vade_ay, 2),
                toplam_faiz_maliyeti=round(taksit * vade_ay - tutar, 2))


def uyarilar(m, tutar, oran):
    lo, hi = META["egitim_araligi"]["kredi_tutari"]
    fmt = lambda v: f"{v:,.0f}".replace(",", ".")
    out = []
    if not lo <= tutar <= hi:
        out.append(f"Kredi tutarı, modelin eğitildiği aralığın ({fmt(lo)} - {fmt(hi)} $) dışında; tahmin güvenilir değildir.")
    if oran > META["egitim_araligi"]["kredi_gelir_orani"][1]:
        out.append("Kredi/gelir oranı eğitim verisinde görülmemiş düzeyde; tahmin güvenilir değildir.")
    # Veri setindeki yapay kalıplar (ayrıntı: akademik rapor, bölüm 3.2)
    if m.ev_sahipligi == "RENT" and round(oran, 2) >= 0.31:
        out.append("Yapay veri kalıbı: kredi/gelir oranı %31 ve üstü kiracıların tamamı temerrütte; risk abartılı olabilir.")
    elif m.ev_sahipligi == "RENT" and m.kredi_amaci == "HOMEIMPROVEMENT" and m.yillik_gelir < 48000:
        out.append("Yapay veri kalıbı: geliri 48.000 $ altında olup ev tadilatı isteyen kiracıların tamamı temerrütte; risk abartılı olabilir.")
    elif m.yillik_gelir < 20000:
        out.append("Yapay veri kalıbı: geliri 20.000 $ altında olanların %81'i temerrütte; risk abartılı olabilir.")
    return out


def degerlendir(istek: Istek):
    m, k = istek.musteri, istek.kosullar
    oran = round(k.kredi_tutari / m.yillik_gelir, 4)       # tutar değişince yeniden hesaplanır
    girdi = {**m.model_dump(), "kredi_tutari": k.kredi_tutari, "kredi_gelir_orani": oran}
    X = pd.DataFrame([{s: girdi[s] for s in SUTUNLAR}], columns=SUTUNLAR)
    pd_ = float(MODEL.predict_proba(X)[0, 1])
    return dict(kredi_tutari=k.kredi_tutari, yillik_faiz_yuzde=k.yillik_faiz_yuzde, vade_ay=k.vade_ay,
                **taksit_hesapla(k.kredi_tutari, k.yillik_faiz_yuzde, k.vade_ay),
                kredi_gelir_orani=oran, temerrut_olasiligi=pd_, karar_esigi=SABIT_ESIK,
                riskli=pd_ >= SABIT_ESIK, durum="RİSKLİ" if pd_ >= SABIT_ESIK else "UYGUN", uyarilar=uyarilar(m, k.kredi_tutari, oran))


@asynccontextmanager
async def yasam(app):
    if os.environ.get("TARAYICI_AC"):
        threading.Timer(1.0, webbrowser.open, [os.environ["TARAYICI_AC"]]).start()
    yield


app = FastAPI(title="Kredi Risk Karar Destek Sistemi", lifespan=yasam)


@app.exception_handler(RequestValidationError)
async def hatali_girdi(request: Request, exc: RequestValidationError):
    """Doğrulama hatalarını alan adıyla ve Türkçe döndürür."""
    out = []
    for e in exc.errors():
        alan = next((p for p in reversed(e["loc"]) if p in ALAN_ADI), None)
        c, ad = e.get("ctx", {}), ALAN_ADI.get(alan, str(e["loc"][-1]))
        t = e["type"]
        mesaj = {"missing": f"{ad} zorunludur.", "extra_forbidden": f"{e['loc'][-1]} modele gönderilemez.",
                 "greater_than": f"{ad} {c.get('gt')} değerinden büyük olmalıdır.", "greater_than_equal": f"{ad} en az {c.get('ge')} olmalıdır.",
                 "less_than_equal": f"{ad} en fazla {c.get('le')} olabilir.", "literal_error": f"{ad} için geçersiz seçim."}.get(t)
        out.append(dict(alan=alan, mesaj=mesaj or (str(c["error"]) if t == "value_error" else f"{ad} geçerli bir sayı olmalıdır.")))
    return JSONResponse(status_code=422, content=dict(hatalar=out))


@app.post("/api/what-if")
def what_if(istek: Istek):
    return degerlendir(istek)


@app.get("/api/durum")
def durum():
    return dict(model=META["model_adi"], karar_esigi=SABIT_ESIK, test=META["test"])


@app.get("/")
def anasayfa():
    return FileResponse(WEB / "index.html", headers={"Cache-Control": "no-store"})     # eski ekran önbellekte kalmasın


app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")


def bos_port(ilk=8600):
    for port in range(ilk, ilk + 10):
        with socket.socket() as s:
            s.settimeout(.5)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise SystemExit("8600-8609 arasındaki bütün portlar dolu. Açık uygulamaları kapatıp yeniden deneyin.")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 0)) or bos_port()
    if port != 8600 and not os.environ.get("PORT"):
        print(f"\n  8600 portunda başka bir uygulama açık (büyük olasılıkla eski ekran). Yeni ekran {port} portunda açılıyor.")
    print(f"\n  Kredi Risk Karar Destek Sistemi: http://localhost:{port}\n  Kapatmak için Ctrl+C\n")
    if "--tarayici" in sys.argv:
        os.environ["TARAYICI_AC"] = f"http://localhost:{port}"
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")

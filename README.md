# Kredi Riski Tahminleme

Makine öğrenmesi destekli kredi riski, What-If ve kredi optimizasyonu karar destek **prototipi**. Otomatik onay/ret vermez.

## Hızlı başlatma (Windows)

Önce projeyi indirin: `git clone https://github.com/Hurmanl/bankac-l-ksistemi.git` (ya da GitHub'da Code, Download ZIP).

`Baslat.bat` dosyasına çift tıklayın; ilk açılışta paketleri kurar, sonra tarayıcıda http://localhost:8600 adresini kendisi açar. Ctrl+C ile durur. 8600 doluysa 8601 ve sonrasını dener, adresi pencereye yazar.

## Kurulum (Windows PowerShell, Python 3.13)

```powershell
cd Kredi_Riski_Tahminleme
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-app.txt   # yalnızca uygulama; testler ve notebook için requirements.txt
```

### Veri dosyası (depoya dahil değildir; uygulamayı açmak için gerekmez)

Kaggle'dan indirin: https://www.kaggle.com/datasets/laotse/credit-risk-dataset ve `credit_risk_dataset.csv` dosyasını `data/raw/` klasörüne koyun. Yalnızca yeniden eğitim ve testler için gerekir; eğitim betiği dosyanın doğru sürüm olduğunu kendisi kontrol eder.

### Çalıştırma

```powershell
python -m web.api                       # ana arayüz: http://localhost:8600
python -m web.egit                      # ana arayüzün modelini yeniden eğitir (veri dosyası gerekir)
pip install -r requirements-detay.txt   # isteğe bağlı: ayrıntılı analiz ekranları
streamlit run app/streamlit_app.py --server.port 8610
python -m scripts.train                 # yeniden eğitim (2 çekirdekte yarım dakikadan kısa)
python -m scripts.eda                   # grafikler ve veri sözlüğü
python -m pytest -q                     # testler (veri dosyası gerekir)
```

Docker (isteğe bağlı, bu teslimde denenmedi): `docker build -t kredi-risk .` ve `docker run -p 8501:8501 kredi-risk`

`models/*.joblib` pickle tabanlıdır: yalnızca kendi ürettiğiniz model dosyasını yükleyin. Kütüphane sürümü farklıysa modeli yeniden eğitin.

## Dosyalar

| Dosya | Görevi |
|---|---|
| kredi_risk/config.py | Sabitler, değişken listeleri, varsayımlar |
| kredi_risk/data.py | Okuma, temizlik, ayrım |
| kredi_risk/features.py | Özellik mühendisliği |
| kredi_risk/model.py | Model sarmalayıcı, kalibrasyon, SHAP |
| kredi_risk/engine.py | Doğrulama, What-If, optimizasyon, harita, puan |
| kredi_risk/montecarlo.py | Portföy simülasyonu |
| kredi_risk/reporting.py | PDF ve Excel |
| kredi_risk/storage.py | SQLite analiz geçmişi (MySQL kullanılmadı) |
| web/api.py | Ana arayüzün servisi: POST /api/what-if (FastAPI) |
| web/index.html | Ana arayüz (tek sayfa, Tailwind) |
| web/egit.py | Ana arayüzün modeli: models/kredi_modeli.joblib ve model_meta.json |
| app/ | Streamlit arayüzü (streamlit_app.py, views.py, ui.py, logo) |
| scripts/ | train, eda, diagrams, facts, notebooks, report.js, deck.js, speech |
| tests/ | Birim ve arayüz testleri |
| notebooks/ | 3 çalıştırılmış Jupyter notebook |
| reports/ | Sonuç tabloları, grafikler, diyagramlar, ekran görüntüleri |
| docs/ | Rapor, sunum, konuşma, demo, soru-cevap, ekip planı, öğrenme notları |

## Sınırlılıklar
Veri setinin kaynağı ayrıntılı belgelenmemiştir ve yapay eşikler içerir. Test ROC-AUC 0,869; yapay gruplar hariç 0,766. Vade ve tarih yoktur. Türkiye'ye genellenemez. Ayrıntılar raporda.

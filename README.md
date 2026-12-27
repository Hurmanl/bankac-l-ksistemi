# Kredi Riski Tahminleme

Makine öğrenmesi destekli kredi riski, What-If ve kredi optimizasyonu karar destek **prototipi**. Otomatik onay/ret vermez.

## Hızlı başlatma (Windows)

Önce projeyi indirin: `git clone https://github.com/Hurmanl/bankac-l-ksistemi.git` (ya da GitHub'da Code, Download ZIP).

`Baslat.bat` dosyasına çift tıklayın; ilk açılışta paketleri kurar, sonra http://localhost:8600 adresinde açılır. Ctrl+C ile durur.

## Kurulum (Windows PowerShell, Python 3.13)

```powershell
cd Kredi_Riski_Tahminleme
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-app.txt   # yalnızca uygulama; testler ve notebook için requirements.txt
```

### Veri dosyası (depoya ve ZIP’e dahil değildir)

```powershell
git clone --depth 1 https://github.com/GauravAero/Lending-Club-Project "$env:TEMP\lc"
Copy-Item "$env:TEMP\lc\lending_club_loan_two.csv.gz" data\raw\
Get-FileHash data\raw\lending_club_loan_two.csv.gz -Algorithm SHA256
```
Beklenen özet: `ab721e30dab1f0dc2c42eed8e5889d0bfa50cbfc77ee5734ba13afffd7c92623`

### Çalıştırma

```powershell
streamlit run app/streamlit_app.py --server.port 8600   # hazır model paketiyle açılır
python -m scripts.train                 # yeniden eğitim (2 çekirdekte yaklaşık 3-4 dakika)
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
| app/ | Streamlit arayüzü (streamlit_app.py, views.py, ui.py, logo) |
| scripts/ | train, eda, diagrams, facts, notebooks, report.js, deck.js, speech |
| tests/ | Birim ve arayüz testleri |
| notebooks/ | 3 çalıştırılmış Jupyter notebook |
| reports/ | Sonuç tabloları, grafikler, diyagramlar, ekran görüntüleri |
| docs/ | Rapor, sunum, konuşma, demo, soru-cevap, ekip planı, öğrenme notları |

## Sınırlılıklar
ABD LendingClub onaylı kredileri; Türkiye'ye doğrudan genellenemez. ROC-AUC yaklaşık 0,70. Ayrıntılar raporda.

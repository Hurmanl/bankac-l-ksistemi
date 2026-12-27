---
title: Kredi Riski Tahminleme - Ekip Görev Dağılımı ve Çalışma Planı
---

## Görev dağılımı

| Kişi | Ana sorumluluk | Dosyalar | Yedek olarak bileceği bölüm |
|---|---|---|---|
| 1 | İş analizi, veri seti, temizlik, EDA | data.py, scripts/eda.py, notebook 01 | 2. kişinin modelleri |
| 2 | Lojistik regresyon, XGBoost, değerlendirme | features.py, model.py, scripts/train.py, notebook 02 | 3. kişinin simülasyonu |
| 3 | What-If, optimizasyon, harita, Monte Carlo | engine.py, montecarlo.py, notebook 03 | 4. kişinin arayüzü |
| 4 | Arayüz, entegrasyon, raporlama, test | app/, reporting.py, storage.py, tests/ | 1. kişinin veri bölümü |

Her hafta 45 dakikalık "öğretme oturumu": bir kişi kendi bölümünü yedeğine anlatır ve yedeği kodu çalıştırır.

## Haftalık plan

| Hafta | İş | Bağımlılık | Teslim |
|---|---|---|---|
| 1 | Gereksinim, PDF karşılaştırması, veri seti | - | Gereksinim listesi, veri doğrulama |
| 2 | Temizlik, EDA, arayüz taslağı | 1 | Grafikler, veri sözlüğü |
| 3 | Özellik mühendisliği, ilk LR | 2 | FeatureBuilder |
| 4 | XGBoost ve karşılaştırma | 3 | Model sonuçları |
| 5 | Kalibrasyon, eşik, What-If | 4 | Model paketi |
| 6 | Optimizasyon, harita, puan, entegrasyon | 5 | Çalışan demo |
| 7 | Monte Carlo, test, düzeltme | 6 | Test raporu |
| 8 | Rapor, sunum, prova | 7 | Nihai teslim |

![Gantt](../reports/diagrams/8_gantt.png)

## GitHub çalışma düzeni

- `main` her zaman çalışır durumda; doğrudan push yok.
- Dal adları: `feature/eda`, `feature/model`, `feature/whatif`, `feature/ui`.
- Her iş için Issue; Pull Request en az bir ekip arkadaşının onayıyla birleşir.
- Birleştirmeden önce `python -m pytest -q` geçmeli.
- Veri dosyası Git'e eklenmez (`.gitignore`); model paketi eklenir ki uygulama hemen açılsın.
- Commit mesajı: `model: Platt kalibrasyonu eklendi` biçiminde.

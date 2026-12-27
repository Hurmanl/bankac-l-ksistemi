@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.13 -m venv .venv
if not exist .venv\Scripts\python.exe goto hata
.venv\Scripts\python.exe -m pip install -r requirements-app.txt
if errorlevel 1 goto hata
.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py --server.port 8600 --server.address localhost
exit /b
:hata
echo Python 3.13 kurulu mu kontrol edin. README.md dosyasina bakin.
pause

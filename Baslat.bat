@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.13 -m venv .venv
if not exist .venv\Scripts\python.exe goto hata
.venv\Scripts\python.exe -m pip install -r requirements-app.txt
if errorlevel 1 goto hata
.venv\Scripts\python.exe -m web.api --tarayici
if errorlevel 1 pause
exit /b
:hata
echo Python 3.13 kurulu mu kontrol edin. README.md dosyasina bakin.
pause

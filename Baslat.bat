@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto run
where py >nul 2>&1 || (echo Python 3.11 veya 3.12 kurun. & pause & exit /b 1)
py -3 -m venv .venv || goto error
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto error
:run
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto error
exit /b 0
:error
echo Baslatma basarisiz. README.md dosyasini inceleyin.
pause
exit /b 1

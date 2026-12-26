@echo off
title Fable 5.2 - Free Community Edition
cd /d "%~dp0"
echo.
echo  Fable 5.2 - Free Community Edition
echo  Browser me khul raha hai: http://localhost:8000
echo  Band karne ke liye is window me Ctrl+C dabao.
echo.
where ollama >nul 2>nul
if not %errorlevel%==0 (
  echo  Note: Ollama abhi nahi mila, isliye app demo mode me chalega.
  echo  Asli AI jawab ke liye: 1^) https://ollama.com se Ollama install karo
  echo  2^) phir command chalao: ollama pull qwen3.5:4b
  echo.
)
where py >nul 2>nul
if %errorlevel%==0 (
  start /min powershell -NoProfile -Command "Start-Sleep -Seconds 2; Start-Process 'http://localhost:8000'"
  py server.py
  goto :end
)
where python >nul 2>nul
if %errorlevel%==0 (
  start /min powershell -NoProfile -Command "Start-Sleep -Seconds 2; Start-Process 'http://localhost:8000'"
  python server.py
  goto :end
)
echo Python nahi mila. Pehle https://www.python.org/downloads/ se Python install karo,
echo install karte time "Add python.exe to PATH" tick karna, phir ye file dobara chalao.
pause
:end

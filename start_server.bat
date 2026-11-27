@echo off
cd /d "%~dp0"
title Koha AI DDC Classifier Server
echo =================================================================
echo   Starting Koha AI DDC Classifier Web Dashboard
echo =================================================================
echo.
echo Local Computer:   http://127.0.0.1:8080
echo Wi-Fi / LAN IP:   http://172.16.20.126:8080
echo.
echo Opening http://127.0.0.1:8080 in your default browser...
start http://127.0.0.1:8080
python -m uvicorn app:app --host 0.0.0.0 --port 8080 --reload
pause

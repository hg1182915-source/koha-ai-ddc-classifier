@echo off
cd /d "%~dp0"
title Koha AI DDC Classifier - Cloudflare High-Speed Public Tunnel
echo =================================================================
echo   Koha AI DDC Classifier - Cloudflare Public Tunnel
echo =================================================================
echo.
echo Make sure the main server is running (start_server.bat).
echo Starting unthrottled high-speed Cloudflare Tunnel...
echo.
if exist "..\cloudflared.exe" (
    ..\cloudflared.exe tunnel --url http://127.0.0.1:8080
) else if exist "cloudflared.exe" (
    cloudflared.exe tunnel --url http://127.0.0.1:8080
) else (
    echo Error: cloudflared.exe not found.
)
pause

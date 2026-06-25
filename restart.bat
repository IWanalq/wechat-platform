@echo off
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8080.*LISTEN"') do taskkill /f /pid %%a >nul 2>&1
timeout /t 2 /nobreak >nul
cd /d C:\Users\card\WorkBuddy\2026-06-25-11-48-12\wechat-platform
start "uvicorn" /min python -m uvicorn main:app --reload --host 0.0.0.0 --port 8080
echo Server restarting...

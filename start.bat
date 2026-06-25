@echo off
chcp 65001 >nul
title 微信测试平台

echo ================================================
echo   微信公众号测试平台
echo ================================================
echo.

cd /d "%~dp0"

REM 检查 Python
where python >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.9+
    pause
    exit /b 1
)

REM 安装依赖
echo [1/3] 安装依赖...
python -m pip install -r requirements.txt -q
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo      完成

REM 修挂载 static 目录到 FastAPI（若 main.py 未挂载则补丁）
echo [2/3] 检查配置...
python -c "import json; c=json.load(open('config.json')); print('     AppID:', c['appid'][:8] + '...' if len(c.get('appid',''))>8 else c.get('appid','未设置'))"

echo.
echo [3/3] 启动服务...
echo      访问地址: http://localhost:8080
echo      微信回调: http://localhost:8080/wx
echo.
echo  提示: 需要公网访问请另开窗口运行 ngrok:
echo        ngrok http 8080
echo.
echo  按 Ctrl+C 停止服务
echo ================================================
echo.

python -m uvicorn main:app --host 0.0.0.0 --port 8080 --reload

pause

@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo [Xiaoze] working dir: %CD%
echo [Xiaoze] python: %PY%
if not exist "%PY%" (echo [ERROR] python not found & pause & exit /b 1)
if not exist "scripts\api_server.py" (echo [ERROR] script not found: scripts\api_server.py & pause & exit /b 1)
echo Starting Xiaoze 3B API server on http://127.0.0.1:8000 (keep this window open)...
"%PY%" scripts\api_server.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs\adapter_3b_repair3 --load_4bit --port 8000
set RC=%errorlevel%
echo.
echo [Xiaoze] program exited, code=%RC%
pause

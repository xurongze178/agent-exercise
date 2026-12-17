@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo Starting Yiban API server on http://127.0.0.1:8000 (keep this window open)...
"%PY%" scripts\api_server.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b_v2 --port 8000
pause

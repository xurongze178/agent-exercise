@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo Starting Yiban 3B demo (first load about 1 minute)...
"%PY%" scripts\api_server.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs/adapter_3b_v4_2 --load_4bit --port 8000
pause

@echo off
cd /d "%~dp0"
echo Starting Yiban API server on http://127.0.0.1:8000 (keep this window open)...
python scripts\api_server.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b --port 8000
pause

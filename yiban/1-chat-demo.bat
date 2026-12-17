@echo off
cd /d "%~dp0"
echo Starting Yiban chat demo (first load takes about 1 minute)...
python scripts\infer.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs/adapter_1.5b
pause

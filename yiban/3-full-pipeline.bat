@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo Regenerate data + validate + train + evaluate (full pipeline)
"%PY%" scripts\gen_data.py
"%PY%" scripts\validate_data.py
"%PY%" scripts\train_lora.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --epochs 2 --max_len 640 --batch 2 --grad_accum 4 --out outputs\adapter_1.5b_v3
"%PY%" scripts\eval_compare.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs\adapter_1.5b_v3 --split test_frozen
"%PY%" scripts\eval_memory.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs\adapter_1.5b_v3 --tag v3 --no_base
pause

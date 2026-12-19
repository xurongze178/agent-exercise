@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo Regenerate data + validate + train 3B (QLoRA) + evaluate
"%PY%" scripts\gen_data.py
"%PY%" scripts\validate_data.py
"%PY%" scripts\train_lora.py --model D:/yiban_models/Qwen2.5-3B-Instruct --load_4bit --epochs 2 --max_len 640 --batch 1 --grad_accum 8 --out outputs\adapter_3b_v4
"%PY%" scripts\eval_compare.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs\adapter_3b_v4 --split test_frozen --load_4bit --no_base
"%PY%" scripts\eval_memory.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs\adapter_3b_v4 --tag v4_3b --load_4bit --no_base
pause

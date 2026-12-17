@echo off
cd /d "%~dp0"
echo Regenerate data + validate + train + evaluate (full pipeline)
python scripts\gen_data.py
python scripts\validate_data.py
python scripts\train_lora.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --epochs 2 --max_len 640 --batch 2 --grad_accum 4 --out outputs\adapter_1.5b
python scripts\eval_compare.py --model D:/yiban_models/Qwen2.5-1.5B-Instruct --adapter outputs\adapter_1.5b --split test
pause

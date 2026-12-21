@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
set "MODEL=D:/yiban_models/Qwen2.5-3B-Instruct"
set "OUT=outputs\adapter_3b_full"
echo [Xiaoze] working dir: %CD%
echo [Xiaoze] python: %PY%
if not exist "%PY%" (echo [ERROR] python not found & pause & exit /b 1)
if not exist "scripts\gen_data.py" (echo [ERROR] script not found: scripts\gen_data.py & pause & exit /b 1)
if not exist "scripts\train_lora.py" (echo [ERROR] script not found: scripts\train_lora.py & pause & exit /b 1)

echo ============================================================
echo 忆伴全量重训流程（约 85-90 分钟，请保持窗口打开）
echo   1/5 生成数据 gen_data.py
echo   2/5 数据自检 validate_data.py
echo   3/5 训练 3B QLoRA（约 84 分钟）
echo   4/5 冻结测试集评测 eval_compare.py
echo   5/5 结构化记忆专项评测 eval_memory.py
echo 说明：本流程只用 data/sft/train.jsonl（v4 基座数据）重训，
echo       输出到 %OUT%，不会覆盖默认适配器 outputs\adapter_3b_v4_2；
echo       v4.2 = v4 + gen_repair.py / gen_repair2.py 补丁续训（各约 22 分钟）。
echo ============================================================
echo.

echo [1/5] 生成数据...
"%PY%" scripts\gen_data.py
if errorlevel 1 goto fail

echo.
echo [2/5] 数据自检...
"%PY%" scripts\validate_data.py
if errorlevel 1 goto fail

echo.
echo [3/5] 训练 3B QLoRA（约 84 分钟）...
"%PY%" scripts\train_lora.py --model "%MODEL%" --load_4bit --epochs 2 --max_len 640 --batch 1 --grad_accum 8 --out "%OUT%"
if errorlevel 1 goto fail

echo.
echo [4/5] 冻结测试集评测（先备份已有结果，避免覆盖 v4.2 成绩）...
if exist "outputs\eval_test_frozen.json" if not exist "outputs\eval_test_frozen_before_full.json" copy /y "outputs\eval_test_frozen.json" "outputs\eval_test_frozen_before_full.json" >nul
if exist "outputs\eval_test_frozen_samples.jsonl" if not exist "outputs\eval_test_frozen_before_full_samples.jsonl" copy /y "outputs\eval_test_frozen_samples.jsonl" "outputs\eval_test_frozen_before_full_samples.jsonl" >nul
"%PY%" scripts\eval_compare.py --model "%MODEL%" --adapter "%OUT%" --split test_frozen --load_4bit --no_base
if errorlevel 1 goto fail

echo.
echo [5/5] 结构化记忆专项评测...
"%PY%" scripts\eval_memory.py --model "%MODEL%" --adapter "%OUT%" --tag full_3b --load_4bit --no_base
if errorlevel 1 goto fail

echo.
echo [OK] 全量流程完成：适配器 %OUT%，结果见 outputs\eval_test_frozen.json 与 outputs\eval_memory_full_3b.json
goto end

:fail
echo.
echo [ERROR] 上一步执行失败，流程已中止（code=%errorlevel%），请查看上方报错。

:end
echo.
echo [Xiaoze] program exited, code=%errorlevel%
pause

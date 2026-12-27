@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY=C:/Users/Lenovo/.workbuddy-ai/binaries/python/versions/3.13.12/python.exe"
echo [Xiaoze] working dir: %CD%
echo [Xiaoze] python: %PY%
if not exist "%PY%" (echo [ERROR] python not found & pause & exit /b 1)
if not exist "scripts\infer.py" (echo [ERROR] script not found: scripts\infer.py & pause & exit /b 1)
echo Starting Xiaoze 3B chat demo (first load about 1 minute)...
"%PY%" scripts\infer.py --model D:/yiban_models/Qwen2.5-3B-Instruct --adapter outputs\adapter_3b_repair3 --load_4bit
set RC=%errorlevel%
echo.
echo [Xiaoze] program exited, code=%RC%
pause

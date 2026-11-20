@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto check
set "PY=python"

:check
"%PY%" -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo [缺少依赖] 当前 Python 里没有 PySide6。
    echo 请依次执行：
    echo     python -m venv .venv
    echo     .venv\Scripts\python -m pip install -r requirements.txt
    pause
    exit /b 1
)

if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" main.py
) else (
    start "" "%PY%" main.py
)

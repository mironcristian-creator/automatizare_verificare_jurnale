@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if %errorlevel% neq 0 (
        echo Nu am gasit Python in PATH. Instaleaza Python 3 pentru a porni serverul Django.
        pause
        exit /b 1
    )
    set "PY=python"
)
"%PY%" -c "import django" >nul 2>nul
if %errorlevel% neq 0 (
    echo Instalez Django din requirements.txt...
    "%PY%" -m pip install -r "%~dp0requirements.txt"
    if %errorlevel% neq 0 (
        pause
        exit /b 1
    )
)
"%PY%" "%~dp0server.py" --open
pause

@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title Bible Explainer - Render Tool (setup)
echo.
echo  Bible Explainer - Render Tool
echo  Checking what is installed...
echo.

rem ---- 1. Python 3.11 + the .venv -----------------------------------------
if not exist ".venv\Scripts\python.exe" (
    set "PY="
    py -3.11 -c "print(1)" >nul 2>&1 && set "PY=py -3.11"
    if not defined PY python -c "import sys; sys.exit(0 if sys.version_info[:2]>=(3,10) else 1)" >nul 2>&1 && set "PY=python"
    if not defined PY (
        echo  [X] Python 3.11 is not installed. Install it with:
        echo      winget install Python.Python.3.11
        echo      then run this file again.
        pause
        exit /b 1
    )
    echo  [..] Making the Python environment ^(.venv^)...
    !PY! -m venv .venv || (echo  [X] Could not make .venv & pause & exit /b 1)
)

rem ---- 2. Python packages (only when requirements.txt changed) --------------
fc /b requirements.txt ".venv\requirements.installed" >nul 2>&1
if errorlevel 1 (
    echo  [..] Installing Python packages ^(first time takes a few minutes^)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip -q
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt -q || (echo  [X] pip install failed & pause & exit /b 1)
    copy /y requirements.txt ".venv\requirements.installed" >nul
)
echo  [OK] Python packages

rem ---- 3. Node.js + the render engine ---------------------------------------
where node >nul 2>&1 || (
    echo  [X] Node.js is not installed. Install it with:
    echo      winget install OpenJS.NodeJS.LTS
    echo      then run this file again.
    pause
    exit /b 1
)
if not exist "engine\node_modules\remotion" (
    echo  [..] Installing the render engine ^(npm install, first time takes a few minutes^)...
    pushd engine
    call npm install --no-audit --no-fund || (popd & echo  [X] npm install failed & pause & exit /b 1)
    popd
)
echo  [OK] Render engine

rem ---- 4. ffmpeg -------------------------------------------------------------
where ffmpeg >nul 2>&1 || (
    echo  [X] ffmpeg is not installed. Install it with:
    echo      winget install Gyan.FFmpeg
    echo      then close this window and run this file again.
    pause
    exit /b 1
)
echo  [OK] ffmpeg
where nvidia-smi >nul 2>&1 && (echo  [OK] NVIDIA graphics card found) || (echo  [--] No NVIDIA tool found: GPU usage will show "not measured")

rem ---- 5. start ---------------------------------------------------------------
echo.
echo  Starting the Render Tool...
start "" ".venv\Scripts\pythonw.exe" "app\render_tool.py"
endlocal

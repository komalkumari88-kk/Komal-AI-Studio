@echo off
setlocal
cd /d "%~dp0"

REM 1. If .venv has streamlit installed, launch immediately (instant file check, no setup)
if exist ".venv\Scripts\streamlit.exe" (
    ".venv\Scripts\python.exe" -m streamlit run app.py --server.headless false --theme.base light
    if errorlevel 1 (
        echo.
        echo [ERROR] Learnova exited with an error.
        pause
        exit /b 1
    )
    exit /b 0
)

REM 2. If Streamlit is already installed in global Python, launch immediately
python -m streamlit --version >nul 2>&1
if %errorlevel%==0 (
    python -m streamlit run app.py --server.headless false --theme.base light
    if errorlevel 1 (
        echo.
        echo [ERROR] Learnova exited with an error.
        pause
        exit /b 1
    )
    exit /b 0
)

REM 3. First-time only: run setup once to install packages into .venv
echo First-time setup needed (installing dependencies into .venv)...
call "%~dp0setup.bat" --no-pause
if errorlevel 1 (
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -m streamlit run app.py --server.headless false --theme.base light
if errorlevel 1 (
    echo.
    echo [ERROR] Learnova exited with an error.
    pause
    exit /b 1
)

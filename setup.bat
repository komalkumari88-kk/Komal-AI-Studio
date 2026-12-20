@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   Learnova - Environment Setup
echo ============================================
echo.

REM Find Python executable
set "PYTHON_CMD="
where python >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON_CMD=python"
) else (
    where py >nul 2>&1
    if %errorlevel%==0 (
        set "PYTHON_CMD=py -3"
    ) else if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    ) else if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    ) else if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    )
)

if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python 3 was not found on your system.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    if /i not "%~1"=="--no-pause" pause
    exit /b 1
)

echo Using Python: %PYTHON_CMD%
echo.

REM Verify existing .venv works, otherwise recreate it cleanly
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" --version >nul 2>&1
    if errorlevel 1 (
        echo Existing .venv is invalid. Recreating .venv ...
        rmdir /s /q ".venv"
    )
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment in .venv ...
    if exist ".venv" (
        rmdir /s /q ".venv"
    )
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        if /i not "%~1"=="--no-pause" pause
        exit /b 1
    )
) else (
    echo Virtual environment already exists.
)

REM Ensure pip is available inside .venv
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m ensurepip --upgrade
)

echo.
echo Upgrading pip and installing dependencies from requirements.txt ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install --prefer-binary -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    if /i not "%~1"=="--no-pause" pause
    exit /b 1
)

if not exist ".env" (
    echo.
    echo [NOTE] .env file not found. Creating a template .env file...
    echo GROQ_API_KEY=your_groq_api_key_here> ".env"
    echo Please open .env and add your real GROQ_API_KEY before using the app.
)

echo.
echo ============================================
echo   Setup complete! Double-click run.bat to start Learnova.
echo ============================================
if /i not "%~1"=="--no-pause" pause
exit /b 0

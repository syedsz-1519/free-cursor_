@echo off
REM Custom Cursor System Setup and Launch
REM For Windows Systems

echo.
echo ╔═══════════════════════════════════════════════════════╗
echo ║  Custom Animated Triangular Cursor - Setup            ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo 💡 Please install Python 3.8+ from python.org
    echo    Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo ✅ Python found
python --version

REM Check if pip is available
echo.
echo 📦 Checking pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not available
    pause
    exit /b 1
)

echo ✅ pip is ready

REM Install dependencies
echo.
echo 📥 Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo ✅ Dependencies installed successfully
echo.
echo 🎯 Setup complete! Choose your cursor mode:
echo.
echo    1) BASIC MODE     - Standard cursor system
echo    2) ADVANCED MODE  - Screen overlay with real-time rendering
echo.
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo.
    echo 🚀 Launching BASIC cursor mode...
    echo.
    python cursor.py
) else if "%choice%"=="2" (
    echo.
    echo 🚀 Launching ADVANCED cursor mode...
    echo.
    python cursor_advanced.py
) else (
    echo ❌ Invalid choice
    pause
    exit /b 1
)

pause

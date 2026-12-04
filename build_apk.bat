@echo off
REM Build script for Tunnel Tools Android APK on Windows
REM Requires: WSL2 with Ubuntu, or Docker, or Linux VM

echo ============================================
echo Tunnel Tools - Android APK Builder
echo ============================================
echo.

echo Checking for build options...
echo.

echo [1] Build with Docker (Recommended for Windows)
echo [2] Build with WSL2 (Ubuntu)
echo [3] Build with GitHub Actions (Cloud)
echo [4] Show manual build instructions
echo.

set /p choice="Select option (1-4): "

if "%choice%"=="1" goto docker_build
if "%choice%"=="2" goto wsl_build
if "%choice%"=="3" goto github_build
if "%choice%"=="4" goto manual_build

echo Invalid option!
goto :eof

:docker_build
echo.
echo Building with Docker...
echo Make sure Docker Desktop is running!
echo.
docker build -t tunnel-tools .
if errorlevel 1 (
    echo Docker build failed!
    goto :eof
)
echo.
echo Build successful! Creating output directory...
mkdir bin 2>nul
docker run --rm -v "%cd%\bin:/app/bin" tunnel-tools
echo.
echo APK should be in bin/ folder
goto :eof

:wsl_build
echo.
echo Building with WSL2...
echo Make sure WSL2 is installed with Ubuntu!
echo.
wsl -d Ubuntu -e bash -c "cd '/mnt/c/Users/Hosopa/Desktop/project/SCREPTS/New folder (3)' && buildozer -v android debug"
echo.
echo APK should be in bin/ folder
goto :eof

:github_build
echo.
echo GitHub Actions Build
echo.
echo 1. Push this repository to GitHub
echo 2. Go to Actions tab in GitHub
echo 3. Run 'Build Android APK' workflow
echo 4. Download APK from artifacts
echo.
echo Or create a release to trigger release build
goto :eof

:manual_build
echo.
echo Manual Build Instructions:
echo =========================
echo.
echo Prerequisites (Ubuntu/Debian/WSL2):
echo   sudo apt-get update
echo   sudo apt-get install -y python3 python3-pip python3-venv build-essential git zip unzip openjdk-17-jdk libssl-dev libffi-dev
echo.
echo Install buildozer:
echo   pip3 install buildozer --break-system-packages
echo.
echo Build debug APK:
echo   buildozer -v android debug
echo.
echo Build release APK (requires keystore):
echo   keytool -genkey -v -keystore release.keystore -alias tunneltools -keyalg RSA -keysize 2048 -validity 10000
echo   # Edit buildozer.spec with keystore info
echo   buildozer -v android release
echo.
echo APK location: bin/
echo.
pause
goto :eof
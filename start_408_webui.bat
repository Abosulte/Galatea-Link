@echo off
setlocal
cd /d "%~dp0" || exit /b 1

if not exist ".venv\Scripts\python.exe" (
    echo Missing Galatea-Link Python environment: .venv\Scripts\python.exe
    pause
    exit /b 1
)
if not exist "data\408\config.yaml" (
    echo Missing 408 configuration: data\408\config.yaml
    pause
    exit /b 1
)

echo Galatea-Link 408 WebUI: http://127.0.0.1:8765
echo Leave this window open while using the WebUI.
".venv\Scripts\python.exe" -X utf8 scripts\link408.py start
set "LINK408_EXIT=%ERRORLEVEL%"
if not "%LINK408_EXIT%"=="0" pause
exit /b %LINK408_EXIT%

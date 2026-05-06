@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting YOLO Detection Backend...
echo Working directory: %CD%
set PYTHONUNBUFFERED=1
conda run -n yolov12 --no-capture-output uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
echo.
echo Server stopped. Press any key to exit.
pause >nul

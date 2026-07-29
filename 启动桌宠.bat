@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
  py -m pip install -r requirements.txt
  start "" pyw app.py
  exit /b 0
)

where python >nul 2>nul
if %errorlevel%==0 (
  python -m pip install -r requirements.txt
  start "" pythonw app.py
  exit /b 0
)

echo 未检测到 Python。
echo 请从 https://www.python.org/downloads/windows/ 安装 Python 3.10 或更高版本，
echo 安装时勾选 Add Python to PATH，然后再次双击本文件。
pause
exit /b 1

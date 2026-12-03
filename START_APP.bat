@echo off
title AC Physics Swap
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python is not installed.
  echo Get it from https://www.python.org/downloads/  and tick "Add Python to PATH" when installing.
  echo Then double-click START_APP.bat again.
  pause
  exit /b
)
rem Pillow shows the car pictures - installed once, quietly
py -c "import PIL" >nul 2>nul || py -m pip install --quiet pillow
start "" pyw "%~dp0ac_physics_swap.py"

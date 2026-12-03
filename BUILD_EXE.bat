@echo off
title Build AC Physics Swap
echo Building "AC Physics Swap.exe" ...
echo (needs Python from python.org - tick "Add Python to PATH" when installing)
echo.
py -m pip install --upgrade pyinstaller pillow
py -m PyInstaller --onefile --windowed --name "AC Physics Swap" "%~dp0ac_physics_swap.py"
echo.
if exist "dist\AC Physics Swap.exe" (
  echo DONE! Your app is in the "dist" folder: AC Physics Swap.exe
) else (
  echo Build failed - scroll up to see the error.
)
pause

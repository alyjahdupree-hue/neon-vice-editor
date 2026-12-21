@echo off
setlocal
title Neon Vice Mods
cd /d "%~dp0"
set "APPDIR=%~dp0."
set "VPY=%APPDIR%\.venv\Scripts\python.exe"
if exist "%VPY%" goto run
set "PYEXE="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PYEXE=py -3"
if not defined PYEXE python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PYEXE=python"
if not defined PYEXE goto nopython
echo First start: setting Neon Vice Mods up. This takes about a minute and happens only once.
%PYEXE% -m venv "%APPDIR%\.venv" || goto fail
"%VPY%" -m pip install --disable-pip-version-check -q -r "%APPDIR%\requirements.txt" || goto fail
:run
"%VPY%" "%APPDIR%\nvupdate.py"
echo Neon Vice Mods is starting. Your browser opens in a moment.
echo Keep this window open while you use it. Close it, or click Quit in the page, to stop.
set SAVEGARAGE_DESKTOP=1
"%VPY%" "%APPDIR%\engine\main.py" --open %*
pause
exit /b
:nopython
echo Neon Vice Mods needs Python 3.10 or newer, and this PC doesn't have it yet.
echo Install it from https://www.python.org/downloads/windows/ (tick "Add python.exe to PATH"), then open this again.
start "" https://www.python.org/downloads/windows/
pause
exit /b 1
:fail
echo Setup didn't finish. Open this again to retry. If it keeps failing, send us a screenshot of this window.
if exist "%APPDIR%\.venv" rmdir /s /q "%APPDIR%\.venv"
pause
exit /b 1

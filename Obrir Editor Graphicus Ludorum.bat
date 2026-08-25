@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -B editor_graphicus_ludorum.py
    exit /b %errorlevel%
)

where python >nul 2>nul
if %errorlevel%==0 (
    python -B editor_graphicus_ludorum.py
    exit /b %errorlevel%
)

echo No he trobat Python. Instal.la Python 3 i torna-ho a provar.
pause
exit /b 1

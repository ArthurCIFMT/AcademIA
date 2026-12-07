@echo off
setlocal
if /i "%~1"=="--nativo" goto nativo
if exist "%~dp0iniciador.compose.local.json" goto compose
if exist "%~dp0.env.compose" goto compose

:nativo
if not exist "%~dp0backend\.venv\Scripts\pythonw.exe" exit /b 1
start "" "%~dp0backend\.venv\Scripts\pythonw.exe" "%~dp0scripts\academia_local.py" --stop
exit /b 0

:compose
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\academia_compose.ps1" -Acao encerrar
if not errorlevel 1 exit /b 0
pause
exit /b 1

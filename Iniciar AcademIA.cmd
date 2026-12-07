@echo off
setlocal
if /i "%~1"=="--nativo" goto nativo
if exist "%~dp0iniciador.compose.local.json" goto compose
if exist "%~dp0.env.compose" goto compose

:nativo
set "ACADEMIA_PYTHON=%~dp0backend\.venv\Scripts\pythonw.exe"
if not exist "%ACADEMIA_PYTHON%" (
  echo O ambiente Python do projeto ainda nao esta instalado.
  echo Consulte docs\instalacao\iniciar-com-dois-cliques.md.
  pause
  exit /b 1
)
start "" "%ACADEMIA_PYTHON%" "%~dp0scripts\academia_local.py"
exit /b 0

:compose
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\academia_compose.ps1" -Acao iniciar
if not errorlevel 1 exit /b 0
pause
exit /b 1

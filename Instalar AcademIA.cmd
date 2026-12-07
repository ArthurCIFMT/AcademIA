@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\academia_compose.ps1" -Acao instalar
if not errorlevel 1 exit /b 0
pause
exit /b 1

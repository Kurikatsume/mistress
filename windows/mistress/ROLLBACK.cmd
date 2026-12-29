@echo off
setlocal
set "PY=E:\Mistress\Unified-0.5\Runtime\Scripts\python.exe"
if not exist "%PY%" (
 echo Unified fehlt. Bitte zuerst v0.5.1 installieren.
 pause
 exit /b 1
)
"%PY%" -X utf8 "%~dp0upgrade06.py" rollback
set "RC=%ERRORLEVEL%"
echo Status %RC%
pause
exit /b %RC%

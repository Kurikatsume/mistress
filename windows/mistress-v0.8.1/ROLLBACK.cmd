@echo off
setlocal
set "PY=E:\Mistress\Unified-0.5\Runtime\Scripts\python.exe"
if not exist "%PY%" (
 echo Unified-Installation fehlt.
 pause
 exit /b 1
)
"%PY%" -X utf8 "%~dp0upgrade081.py" rollback
set "RC=%ERRORLEVEL%"
echo Status %RC%
pause
exit /b %RC%

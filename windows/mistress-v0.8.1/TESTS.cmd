@echo off
setlocal
set "PY=E:\Mistress\Unified-0.5\Runtime\Scripts\python.exe"
if not exist "%PY%" (
 echo Unified-Installation fehlt.
 pause
 exit /b 1
)
set "PYTHONPATH=%~dp0App;%~dp0"
"%PY%" -X utf8 -m unittest discover -s "%~dp0tests" -v
set "RC=%ERRORLEVEL%"
echo Status %RC%
pause
exit /b %RC%

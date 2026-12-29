@echo off
setlocal
set "PY=E:\Mistress\Unified-0.5\Runtime\Scripts\python.exe"
if not exist "%PY%" (
 echo Unified fehlt. Bitte zuerst v0.5.1 installieren.
 pause
 exit /b 1
)
"%PY%" -X utf8 "%~dp0upgrade06.py" apply
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto done
"%PY%" -X utf8 "%~dp0setup_wake.py"
set "RC=%ERRORLEVEL%"
:done
echo Status %RC%
pause
exit /b %RC%

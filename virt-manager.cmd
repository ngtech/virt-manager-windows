@echo off
if "%~1"=="" (
  start "" "%~dp0bin\pythonw.exe" -I -B "%~dp0launch.py"
  exit /b
 )
"%~dp0bin\python.exe" -I -B "%~dp0launch.py" %*
exit /b %errorlevel%

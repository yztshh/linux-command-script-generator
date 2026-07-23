@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if not errorlevel 1 goto use_python

where py >nul 2>nul
if not errorlevel 1 goto use_py

echo Error: Python 3 was not found. Please install Python 3 first.
pause
exit /b 1

:use_python
python "%~dp0generate_linux_scripts.py" %*
goto finish

:use_py
py -3 "%~dp0generate_linux_scripts.py" %*

:finish
set "generator_exit_code=%errorlevel%"
if "%~1"=="" goto pause_before_exit
if not "%generator_exit_code%"=="0" pause
exit /b %generator_exit_code%

:pause_before_exit
pause
exit /b %generator_exit_code%

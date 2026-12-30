@echo off
title Xenoblade Chronicles 3D: Enhanced Edition
set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY goto nopython
%PY% -B "%~dp0patcher.py" %*
echo.
pause
exit /b

:nopython
echo This patcher needs Python, which is free. Get it from
echo     https://www.python.org/downloads/
echo and install it. Then drag your game file onto "Patch my game.bat" again.
echo.
pause

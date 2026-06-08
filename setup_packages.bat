@echo off
REM ====================================================================
REM   COMP3600 Project  -  One-click package installer (Option A)
REM   Installs pygame and pyamaze into your existing Python 3.12.
REM ====================================================================

setlocal

echo.
echo =========================================================
echo   COMP3600 - Installing pygame and pyamaze
echo =========================================================
echo.

REM ---- Path to your current Python (taken from VS Code screenshot) ----
set "PYEXE=C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe"

REM ---- Fallback to whatever 'python' is on PATH if that exact path is missing
if not exist "%PYEXE%" (
    echo [info] Python 3.12 path not found, falling back to system 'python'.
    set "PYEXE=python"
)

echo [step 1/3] Upgrading pip ...
"%PYEXE%" -m pip install --upgrade pip
if errorlevel 1 goto fail

echo.
echo [step 2/3] Installing pygame ...
"%PYEXE%" -m pip install pygame
if errorlevel 1 goto fail

echo.
echo [step 3/3] Installing pyamaze ...
"%PYEXE%" -m pip install pyamaze
if errorlevel 1 goto fail

echo.
echo =========================================================
echo   SUCCESS - pygame and pyamaze are now installed.
echo =========================================================
echo.
echo   Next step:
echo     1. Close VS Code completely.
echo     2. Reopen VS Code.
echo     3. Run any project file - the error is gone.
echo.
pause
endlocal
exit /b 0

:fail
echo.
echo =========================================================
echo   ERROR - something went wrong.
echo =========================================================
echo.
echo   Please send a screenshot of this whole window so the
echo   exact failure can be diagnosed.
echo.
pause
endlocal
exit /b 1

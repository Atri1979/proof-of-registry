@echo off
echo.
echo ========================================
echo     Aktywacja środowiska proof-registry
echo ========================================
echo.

cd /d "%~dp0"

if not exist "proof-registry-env\Scripts\activate.bat" (
    echo Blad: Nie znaleziono srodowiska proof-registry-env
    echo Upewnij sie, ze jestes w folderze projektu.
    pause
    exit /b
)

call proof-registry-env\Scripts\activate.bat

echo Srodowisko zostalo aktywowane!
echo (venv) powinno pojawic sie na poczatku linii.
echo.
cmd /k
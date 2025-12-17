@echo off
echo ====================================
echo   Cookie Extractor Desktop App
echo ====================================
echo.
echo Dang khoi dong ung dung...
echo.

python src\app_gui.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo   LOI: Khong the khoi dong ung dung!
    echo ========================================
    echo.
    echo Hay dam bao da cai dat dependencies:
    echo    pip install selenium webdriver-manager
    echo.
    pause
)

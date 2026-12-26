@echo off
title MA PLASTIC ERP
echo Starting MA PLASTIC ERP Application...
python main.py
if errorlevel 1 (
    echo.
    echo An error occurred while running MA PLASTIC ERP.
    pause
)

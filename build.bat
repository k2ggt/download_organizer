@echo off
setlocal
title Build Smart Download Organizer

where py >nul 2>nul
if %errorlevel% neq 0 (
    echo Python launcher ^(py^) was not found.
    pause
    exit /b 1
)

py -m pip install --upgrade pip
if %errorlevel% neq 0 goto :error

py -m pip install -r requirements.txt
if %errorlevel% neq 0 goto :error

py -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --windowed ^
    --name SmartDownloadOrganizer ^
    --add-data "README.md;." ^
    src\app.py

if %errorlevel% neq 0 goto :error

echo.
echo Build complete.
echo EXE path:
echo dist\SmartDownloadOrganizer\SmartDownloadOrganizer.exe
pause
exit /b 0

:error
echo.
echo Build failed.
pause
exit /b 1

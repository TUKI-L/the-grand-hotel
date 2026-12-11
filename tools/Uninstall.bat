@echo off
rem Removes The Grand Hotel: the save file and this game folder.
title Uninstall The Grand Hotel
echo This removes The Grand Hotel and your saved game:
echo   %~dp0
echo   %APPDATA%\Godot\app_userdata\The Grand Hotel
echo.
choice /C YN /M "Uninstall"
if errorlevel 2 exit /b
rmdir /s /q "%APPDATA%\Godot\app_userdata\The Grand Hotel" 2>nul
del /q "%~dp0TheGrandHotel.exe" 2>nul
del /q "%~dp0TheGrandHotel.pck" 2>nul
del /q "%~dp0Walkthrough.txt" 2>nul
echo The Grand Hotel has been removed. Goodnight.
timeout /t 3 >nul
rem the script deletes itself (and the folder, if it is now empty) after it closes
start "" /min cmd /c timeout /t 1 ^>nul ^& del /q "%~f0" ^& rmdir "%~dp0."

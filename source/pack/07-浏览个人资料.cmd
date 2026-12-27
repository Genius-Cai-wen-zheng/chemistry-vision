@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
"%~dp0chemview.exe" serve --personal
if errorlevel 1 pause
popd
endlocal

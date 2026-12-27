@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
"%~dp0chemview.exe" verify
pause
popd
endlocal

@echo off
setlocal DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "CV_ARCH=windows-amd64"
if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "CV_ARCH=windows-arm64"
if /i "%PROCESSOR_ARCHITEW6432%"=="ARM64" set "CV_ARCH=windows-arm64"
set "CV_EXE=runtime\%CV_ARCH%\chemview.exe"
if not exist "%CV_EXE%" goto missing
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $h=(Get-FileHash -LiteralPath $env:CV_EXE -Algorithm SHA256).Hash; $m=Get-Content -LiteralPath 'distribution.json' -Raw -Encoding UTF8 | ConvertFrom-Json; if ($h -ne $m.binaries.($env:CV_ARCH)) {exit 1}"
if errorlevel 1 goto missing
chcp 65001 >nul
"%CV_EXE%" install %*
set "status=%ERRORLEVEL%"
goto done
:missing
echo Cannot verify Chemistry Vision. Please check that all repository files are present and Windows PowerShell is available.
set "status=1"
:done
popd
if not defined CV_NO_PAUSE pause
exit /b %status%

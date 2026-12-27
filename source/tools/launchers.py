"""Generate text-only Windows launchers and portable shortcuts."""
from pathlib import Path
import shutil
scripts={
 '01-打开化学视界':r'''"%~dp0chemview.exe" serve --lab
if errorlevel 1 pause''',
 '02-用 Kimi Code 备课':r'''"%~dp0chemview.exe" kimi
if errorlevel 1 pause''',
 '03-打开本机素材导出':r'''"%~dp0chemview.exe" serve
if errorlevel 1 pause''',
 '04-检查教材与文件':r'''"%~dp0chemview.exe" verify
pause''',
 '05-安装到本机并连接 Kimi Code':r'''"%~dp0chemview.exe" install
pause''',
 '06-安装到本机供 Kimi Work 使用':r'''"%~dp0chemview.exe" install --work-only
pause''',
 '11-分子的空间结构与极性':r'''"%~dp0chemview.exe" serve --example
if errorlevel 1 pause''',
 '10-希沃课堂演练':r'''"%~dp0chemview.exe" serve --rehearsal
if errorlevel 1 pause''',
 '07-浏览个人资料':r'''"%~dp0chemview.exe" serve --personal
if errorlevel 1 pause'''
}
def cmd(body):
 return ('@echo off\nsetlocal DisableDelayedExpansion\nchcp 65001 >nul\npushd "%~dp0" || exit /b 1\n'+body+'\npopd\nendlocal\n').replace('\n','\r\n').encode('ascii')
for name,body in scripts.items():
 p=Path('pack')/(name+'.cmd')
 p.write_bytes(cmd(body))
 shutil.copy2(p,Path('dist')/p.name)
# Windows PowerShell checks the native program even when unsigned scripts are disabled.
p=Path('distribution/install.cmd')
p.parent.mkdir(parents=True,exist_ok=True)
p.write_bytes((r'''@echo off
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
''').replace('\n','\r\n').encode('ascii'))

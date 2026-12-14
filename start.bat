@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PORT=8767
echo ==========================================
echo   海口经济学院 · 南洋小街 3D 街区
echo   访问地址: http://127.0.0.1:%PORT%/
echo   关闭此窗口即停止服务
echo ==========================================
set PY=
where python >nul 2>nul && set PY=python
if not defined PY where py >nul 2>nul && set PY=py
if not defined PY (
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)
if not defined PY (
  echo [错误] 未找到 Python，请先安装 Python 3。
  pause
  exit /b 1
)
start "" "http://127.0.0.1:%PORT%/"
%PY% -m http.server %PORT% --bind 127.0.0.1
pause

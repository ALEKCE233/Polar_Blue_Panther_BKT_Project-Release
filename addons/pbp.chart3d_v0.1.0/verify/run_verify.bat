@echo off
REM PBP Chart3D (pbp.chart3d) 模组自检一键脚本
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "PYEXE="
where python >nul 2>&1 && set "PYEXE=python"
if not defined PYEXE (
  where py >nul 2>&1 && set "PYEXE=py -3"
)
if not defined PYEXE (
  echo [错误] 未找到 Python，请先安装 Python 3 或把 python 加入 PATH。
  pause
  exit /b 1
)

echo Running: %PYEXE% verify_chart3d.py
%PYEXE% verify_chart3d.py
set "RC=%ERRORLEVEL%"

echo.
pause
exit /b %RC%

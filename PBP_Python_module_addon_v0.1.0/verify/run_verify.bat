@echo off
rem ============================================================
rem  module-addons · 官方模组基准回归入口
rem  优先系统 py -3.12（基线），其次模组内便携 Python。
rem  用法: run_verify.bat <payload.json> [out.json]
rem ============================================================
setlocal
set PY=

rem ① 系统 py -3.12（含 flask/numpy 基线）
py -3.12 -c "import flask,numpy" >nul 2>&1
if %errorlevel%==0 (
  set "PY=py -3.12"
) else (
  rem ② 模组内便携 Python
  if exist "%~dp0..\python-3.12.0-embed-amd64\python.exe" (
    set "PY=%~dp0..\python-3.12.0-embed-amd64\python.exe"
  )
)

if not defined PY (
  echo [module-addons] 未找到可信 Python 环境（需 3.12 + flask/numpy）。
  echo   方案 A：安装官方基线 Python 3.12 与配套依赖
  echo   方案 B：确认本模组内便携 Python 已安装 offline_pkgs 依赖
  exit /b 1
)

%PY% "%~dp0verify_engine.py" %*

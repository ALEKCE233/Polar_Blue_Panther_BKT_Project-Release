@echo off
rem ============================================================
rem  Eternal-Sofia 模组验收脚本（Windows）
rem  优先使用官方便携 Python（若存在），否则回退系统 python
rem ============================================================
setlocal
set HERE=%~dp0
set PY=

rem 1) 常见便携 Python 位置（同级或父目录的 PBP_Python_module_addon）
for %%P in (
  "%HERE%..\..\..\PBP_Python_module_addon_v0.1.0\python-3.12.0-embed-amd64\python.exe"
  "%HERE%..\..\PBP_Python_module_addon_v0.1.0\python-3.12.0-embed-amd64\python.exe"
) do (
  if exist %%P if not defined PY set PY=%%~P
)
if not defined PY set PY=python

echo Using Python: %PY%
"%PY%" "%HERE%verify_eternal_sofia.py" %*
echo.
pause

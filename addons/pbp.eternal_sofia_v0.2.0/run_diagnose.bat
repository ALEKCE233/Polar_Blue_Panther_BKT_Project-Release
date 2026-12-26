@echo off
setlocal
set "ADDON=%~dp0"
set "APPROOT=%ADDON%..\..\"
set "PY=%APPROOT%PBP_Python_module_addon_v0.1.0\python-3.12.0-embed-amd64\python.exe"
set "LIB=%ADDON%work\variants\cpu\llama_cpp\lib"
echo ============================================
echo  PBP Eternal-Sofia backend diagnostic
echo ============================================
if not exist "%PY%" (
  echo [ERROR] portable python not found:
  echo "%PY%"
  pause
  exit /b 1
)
if not exist "%LIB%" (
  echo [ERROR] lib dir not found. Start the app once to unpack it first:
  echo "%LIB%"
  pause
  exit /b 1
)
"%PY%" "%ADDON%diagnose_backend.py" --lib "%LIB%"
echo.
echo ============================================
echo  Done. Please photograph this whole window.
echo ============================================
pause
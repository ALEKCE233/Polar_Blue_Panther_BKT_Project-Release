@echo off
chcp 65001 >nul
echo ============================================================
echo PBP BKT 灰箱增强模组 v0.0.1 —— 自检启动器
echo ============================================================
echo.

cd /d "%~dp0"

echo [1/2] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python 3.12+
    pause
    exit /b 1
)
python --version
echo.

echo [2/2] 运行自检脚本...
echo.
python verify_grey_box.py

echo.
echo ============================================================
echo 自检完成。按任意键退出...
pause >nul

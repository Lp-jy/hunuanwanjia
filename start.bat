@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ==============================================
echo   护暖万家 · 问卷数据可视化后台
echo ==============================================
echo.

:: 检查Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 创建虚拟环境（首次运行）
if not exist "venv\" (
    echo [首次运行] 正在创建虚拟环境...
    python -m venv venv
    echo.
)

:: 激活虚拟环境
call venv\Scripts\activate

:: 安装依赖（首次运行）
if not exist "venv\Lib\site-packages\flask\" (
    echo [首次运行] 正在安装依赖包...
    pip install -r requirements.txt -q
    echo.
)

:: 启动服务器
echo 正在启动服务器...
echo 浏览器将自动打开 http://localhost:5000
echo 按 Ctrl+C 停止服务器
echo.

start http://localhost:5000
python app.py
pause

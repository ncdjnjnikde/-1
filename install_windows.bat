@echo off
chcp 65001 >nul
echo ========================================
echo   离线实时同声传译系统 - Windows 安装器
echo   自动安装到 D 盘
echo ========================================
echo.

:: 检查是否在 D 盘运行
if not "%~d0"=="D:" (
    echo ⚠️  请将此脚本复制到 D 盘运行！
    echo    当前路径：%~d0
    echo.
    pause
    exit /b 1
)

set INSTALL_DIR=D:\OfflineInterpreter
set PYTHON_CMD=python

echo 📁 安装目录：%INSTALL_DIR%
echo.

:: 创建安装目录
echo [1/5] 创建安装目录...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
if not exist "%INSTALL_DIR%\models" mkdir "%INSTALL_DIR%\models"

:: 复制项目文件
echo [2/5] 复制项目文件...
copy /Y "%~dp0lightweight_interpreter.py" "%INSTALL_DIR%\" >nul
copy /Y "%~dp0config.json" "%INSTALL_DIR%\" >nul
copy /Y "%~dp0requirements.txt" "%INSTALL_DIR%\" >nul
echo ✅ 文件复制完成

:: 检查 Python 是否已安装
echo [3/5] 检查 Python 环境...
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到 Python，请先安装 Python 3.8+
    echo    下载地址：https://www.python.org/downloads/
    echo    ⚠️  安装时请勾选 "Add Python to PATH"
    pause
    exit /b 1
)

%PYTHON_CMD% --version
echo ✅ Python 已安装

:: 创建虚拟环境
echo [4/5] 创建虚拟环境...
if exist "%INSTALL_DIR%\venv" (
    echo ℹ️  虚拟环境已存在，跳过创建
) else (
    %PYTHON_CMD% -m venv "%INSTALL_DIR%\venv"
    echo ✅ 虚拟环境创建完成
)

:: 激活虚拟环境并安装依赖
echo [5/5] 安装依赖包（首次可能需要 5-10 分钟）...
call "%INSTALL_DIR%\venv\Scripts\activate.bat"
pip install --upgrade pip -q
pip install -r "%INSTALL_DIR%\requirements.txt" -q

echo.
echo ========================================
echo   🎉 安装完成！
echo ========================================
echo.
echo 📂 安装位置：%INSTALL_DIR%
echo.
echo ▶️  启动方法:
echo    1. 双击运行：start_interpreter.bat
echo    2. 或命令行：cd /d %INSTALL_DIR% && start_interpreter.bat
echo.
echo ⚙️  配置语言:
echo    编辑：%INSTALL_DIR%\config.json
echo.
echo 📝 支持的语言代码:
echo    en=英语，zh=中文，ja=日语，ko=韩语
echo    fr=法语，de=德语，es=西班牙语，ru=俄语
echo.
echo ========================================
pause

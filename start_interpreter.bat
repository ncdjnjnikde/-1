@echo off
chcp 65001 >nul
title 离线实时同声传译系统

set INSTALL_DIR=D:\OfflineInterpreter

echo ========================================
echo   离线实时同声传译系统
echo ========================================
echo.

if not exist "%INSTALL_DIR%" (
    echo ❌ 未检测到安装，请先运行 install_windows.bat
    pause
    exit /b 1
)

:: 激活虚拟环境
call "%INSTALL_DIR%\venv\Scripts\activate.bat"

:: 设置模型缓存目录到 D 盘
set WHISPER_CACHE_DIR=%INSTALL_DIR%\models\whisper
set ARGOS_CACHE_DIR=%INSTALL_DIR%\models\argos

echo 🚀 启动同声传译...
echo 📂 模型缓存：%WHISPER_CACHE_DIR%
echo.

:: 运行程序
cd /d "%INSTALL_DIR%"
python lightweight_interpreter.py

pause

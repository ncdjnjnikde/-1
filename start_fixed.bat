@echo off
chcp 65001 >nul
title 离线同声传译 - 一键修复启动

echo ==========================================
echo   离线同声传译 - 自动修复并启动
echo ==========================================
echo.

cd /d "%~dp0"

REM 检查是否安装了 ffmpeg
if not exist "ffmpeg.exe" (
    echo [1/3] 正在下载 ffmpeg...
    curl -L -o ffmpeg.zip "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    powershell -Command "Expand-Archive -Path ffmpeg.zip -DestinationPath . -Force"
    move /Y "ffmpeg-*\bin\ffmpeg.exe" "ffmpeg.exe" >nul
    rmdir /s /q "ffmpeg-*" >nul
    del ffmpeg.zip >nul
    echo ✅ ffmpeg 安装完成
) else (
    echo [1/3] ffmpeg 已存在，跳过
)

echo.
echo [2/3] 激活虚拟环境...
call python_env\Scripts\activate.bat

echo.
echo [3/3] 启动同声传译...
echo ==========================================
echo   🎙️  正在启动实时翻译...
echo   ⚠️  首次运行需下载模型 (约300-500MB)
echo   ⏳  请耐心等待，完成后自动开始翻译
echo ==========================================
echo.

python lightweight_interpreter.py

pause

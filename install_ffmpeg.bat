@echo off
chcp 65001 >nul
title 离线同声传译 - FFmpeg 自动安装

echo ==========================================
echo   FFmpeg 自动下载和安装
echo ==========================================
echo.

cd /d "%~dp0"

if exist "ffmpeg.exe" (
    echo ✅ ffmpeg 已存在，无需安装
    pause
    exit /b
)

echo [1/4] 正在下载 ffmpeg...
curl -L -o ffmpeg.zip "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

if not exist "ffmpeg.zip" (
    echo ❌ 下载失败，请检查网络连接
    pause
    exit /b 1
)

echo [2/4] 正在解压...
powershell -Command "Expand-Archive -Path ffmpeg.zip -DestinationPath . -Force"

echo [3/4] 正在提取 ffmpeg.exe...
for /d %%i in (ffmpeg-*) do (
    move /Y "%%i\bin\ffmpeg.exe" . >nul
    move /Y "%%i\bin\ffprobe.exe" . >nul 2>nul
    rmdir /s /q "%%i" >nul
)

del ffmpeg.zip >nul

echo [4/4] 验证安装...
if exist "ffmpeg.exe" (
    echo ✅ ffmpeg 安装成功！
    echo.
    echo 下一步：将当前目录添加到系统 PATH 或在此目录运行程序
    echo.
    ffmpeg.exe -version | findstr ffmpeg
) else (
    echo ❌ 安装失败
)

echo.
pause

@echo off
chcp 65001 >nul
title 离线同声传译 - 国内镜像快速修复

echo ==========================================
echo   使用清华镜像源快速修复安装
echo ==========================================
echo.

cd /d "%~dp0"

if not exist "python_env" (
    echo ❌ 未找到虚拟环境，请先运行 install_windows.bat
    pause
    exit /b 1
)

echo [1/4] 激活虚拟环境...
call python_env\Scripts\activate.bat

echo [2/4] 升级 pip（使用清华镜像）...
python -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [3/4] 安装核心依赖（使用清华镜像）...
pip install setuptools wheel -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install sounddevice numpy soundfile pydub pyttsx3 -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install faster-whisper argostranslate -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [4/4] 验证安装...
python -c "import sounddevice; import numpy; import soundfile; from pydub import AudioSegment; print('✅ 所有依赖安装成功！')"

echo.
echo ==========================================
echo   ✅ 修复完成！
echo ==========================================
echo.
echo 下一步：
echo 1. 如果还没安装 ffmpeg，请运行 install_ffmpeg.bat
echo 2. 启用 Windows 开发者模式（可选，解决警告）
echo 3. 运行 start_fixed.bat 启动程序
echo.
pause

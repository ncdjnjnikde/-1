#!/bin/bash
# 离线同声传译系统 - 快速启动脚本

echo "=========================================="
echo "🎙️  离线实时同声传译系统 - 启动向导"
echo "=========================================="

# 检查Python版本
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "✅ Python版本: $python_version"

# 检查依赖
echo ""
echo "📦 检查依赖..."
pip3 install -q -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ 依赖安装完成"
else
    echo "❌ 依赖安装失败，请手动运行: pip3 install -r requirements.txt"
    exit 1
fi

# 显示配置
echo ""
echo "⚙️  当前配置:"
cat config.json | python3 -m json.tool

echo ""
echo "=========================================="
echo "💡 使用说明:"
echo "  - 首次运行需联网下载模型 (约1-2GB)"
echo "  - 之后可完全离线使用"
echo "  - 对着麦克风说话即可实时翻译"
echo "  - 按 Ctrl+C 停止"
echo "=========================================="
echo ""

# 启动程序
echo "🚀 启动中..."
python3 realtime_interpreter.py

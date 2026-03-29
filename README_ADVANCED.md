# 离线同声传译系统 - Intel Ultra优化版

## 系统要求
- Python 3.9+
- 32GB+ 内存
- Intel Ultra系列处理器（利用AVX-512和核显加速）

## 安装步骤

### 1. 安装系统依赖
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y portaudio19-dev espeak espeak-data libespeak-dev ffmpeg

# 如果使用PyTorch GPU加速（可选，需要独立显卡）
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 2. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 3. 首次运行（需联网下载模型）
```bash
python realtime_interpreter.py
```

## 配置说明

编辑 `config.json` 文件：
```json
{
    "source_language": "en",
    "target_language": "zh",
    "whisper_model": "large-v3-turbo",
    "translation_model": "nllb-200-distilled-600M",
    "chunk_duration": 3.0,
    "silence_threshold": 0.5,
    "use_cpu_optimization": true
}
```

## 性能预期（Intel Ultra 5 + 32GB RAM）
- 语音识别准确率：90-93%
- 翻译准确率：88-92%
- 端到端延迟：800ms - 1.5s
- 支持语言：100+ 种

## 使用方法
运行后程序会自动：
1. 持续监听麦克风
2. 实时识别语音
3. 即时翻译并朗读
4. 按 Ctrl+C 停止

## 支持的语言代码
- 英语: en
- 中文: zh
- 日语: ja
- 韩语: ko
- 法语: fr
- 德语: de
- 西班牙语: es
- 俄语: ru
- 阿拉伯语: ar
- 葡萄牙语: pt
- 意大利语: it
- 等等100+种语言

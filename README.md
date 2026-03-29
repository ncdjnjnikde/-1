# 离线同声传译软件 (Offline Simultaneous Interpreter)

这是一个完全离线的实时语音翻译原型，基于 Python 开发。它能够将一种语言的语音实时转换为另一种语言的语音。

## 🌟 功能特点

- **完全离线**: 首次下载模型后，无需互联网连接即可运行。
- **实时性**: 采用流式录音和处理机制，低延迟。
- **多语言支持**: 支持全球数十种语言的互译 (取决于 Argos Translate 模型)。
- **模块化设计**: 包含录音 (ASR Input)、语音识别 (ASR)、机器翻译 (MT)、语音合成 (TTS) 四个独立模块。

## 🛠️ 技术栈

1. **语音识别 (ASR)**: [faster-whisper](https://github.com/guillaumekln/faster-whisper) (基于 OpenAI Whisper 的 C++ 实现，速度快，显存占用低)。
2. **机器翻译 (MT)**: [argos-translate](https://github.com/argosopentech/argos-translate) (基于 OpenNMT 的离线神经机器翻译)。
3. **语音合成 (TTS)**: [pyttsx3](https://github.com/nateshmbhat/pyttsx3) (调用操作系统自带的 TTS 引擎，无需额外模型)。
4. **音频处理**: `sounddevice`, `numpy`, `soundfile`。

## 🚀 快速开始

### 1. 环境准备

确保你已安装 Python 3.8 或更高版本。

### 2. 安装依赖

你需要安装以下核心库。由于涉及深度学习框架，建议使用虚拟环境。

```bash
# 创建虚拟环境 (可选但推荐)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install sounddevice numpy soundfile faster-whisper argos-translate pyttsx3
```

> **注意**: 
> - `faster-whisper` 需要 `ctranslate2`，在某些系统上可能需要安装 `cmake` 和构建工具。
> - 如果你在 Linux 上遇到 `pyttsx3` 问题，可能需要安装 `espeak`: `sudo apt-get install espeak`.
> - `sounddevice` 在 Linux 上可能需要 `portaudio`: `sudo apt-get install portaudio19-dev`.

### 3. 配置与运行

编辑 `offline_interpreter.py` 文件顶部的配置区域：

```python
TARGET_LANGUAGE_CODE = "zh"  # 目标语言 (例如: en, zh, es, fr, de, ja)
SOURCE_LANGUAGE_CODE = "en"  # 源语言
WHISPER_MODEL_SIZE = "tiny"  # 模型大小: tiny (最快), base, small, medium, large-v3 (最准)
```

运行程序：

```bash
python offline_interpreter.py
```

### 4. 首次运行说明

程序首次运行时会自动执行以下操作（**需要联网**）：
1. 下载 Whisper 语音识别模型 (约 40MB - 3GB 不等，取决于选择的模型大小)。
2. 下载 Argos Translate 语言包 (约 50MB - 200MB)。

下载完成后，后续运行将**完全离线**。

## ⚙️ 工作流程

1. **录音**: 程序每 5 秒（可配置）录制一段音频。
2. **识别**: 使用 Whisper 将音频转为源语言文本。
3. **翻译**: 使用 Argos Translate 将源语言文本翻译为目标语言文本。
4. **播报**: 使用系统 TTS 朗读翻译后的文本。

## 🔧 常见问题与优化

- **延迟问题**: 
  - 减小 `CHUNK_DURATION` 可以降低延迟，但可能导致句子被切断，影响翻译质量。
  - 使用更小的 Whisper 模型 (`tiny` 或 `base`) 可以显著提高识别速度。
  
- **准确率问题**:
  - 如果识别不准，尝试增大 `WHISPER_MODEL_SIZE` (如 `small` 或 `medium`)，但这会增加计算资源消耗。
  - 确保麦克风输入清晰，背景噪音小。

- **没有声音**:
  - 检查系统默认输出设备。
  - 确认 `pyttsx3` 是否能正常工作 (可以尝试单独运行一个简单的 TTS 脚本测试)。
  - Linux 用户请确保安装了 `espeak` 或 `festival`。

## 📝 许可证

本项目代码仅供学习和原型演示使用。依赖库遵循各自的开源许可证。

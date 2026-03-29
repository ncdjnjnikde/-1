#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线同声传译原型 (Offline Simultaneous Interpreter Prototype)
技术栈:
- ASR: faster-whisper (Local Whisper implementation)
- MT: argos-translate (Offline Neural Machine Translation)
- TTS: pyttsx3 (Offline Text-to-Speech via OS engine)
- Audio: sounddevice, numpy

注意: 首次运行时会自动下载模型文件，请确保初次联网，之后可完全离线运行。
"""

import os
import sys
import time
import threading
import queue
import numpy as np
import sounddevice as sd
import soundfile as sf
import tempfile
import wave

# 引入 AI 库
from faster_whisper import WhisperModel
import argostranslate.package
import argostranslate.translate
import pyttsx3

# ================= 配置区域 =================
SAMPLE_RATE = 16000  # Whisper 需要的采样率
CHANNELS = 1
CHUNK_DURATION = 5.0  # 每次录音的时长 (秒)，越短延迟越低，但可能影响识别完整性
TARGET_LANGUAGE_CODE = "zh"  # 目标语言代码 (例如: en, zh, es, fr)
SOURCE_LANGUAGE_CODE = "en"  # 源语言代码
WHISPER_MODEL_SIZE = "tiny"  # 模型大小: tiny, base, small, medium, large-v3
# ===========================================

class AudioRecorder:
    """负责麦克风录音并分块输出"""
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.is_recording = False
        self.audio_queue = queue.Queue()

    def record_callback(self, indata, frames, time_info, status):
        if status:
            print(f"Status: {status}")
        self.audio_queue.put(indata.copy())

    def start_recording(self, duration):
        """录制指定时长的音频"""
        print(f"🎤 正在录音 {duration} 秒...")
        self.is_recording = True
        with sd.InputStream(samplerate=self.sample_rate, channels=self.channels,
                            callback=self.record_callback):
            start_time = time.time()
            audio_data = []
            while time.time() - start_time < duration:
                if not self.is_recording:
                    break
                try:
                    chunk = self.audio_queue.get(timeout=0.1)
                    audio_data.append(chunk)
                except queue.Empty:
                    continue
        
        if audio_data:
            return np.concatenate(audio_data, axis=0)
        return np.array([])

    def stop(self):
        self.is_recording = False

class SpeechRecognizer:
    """负责将音频转换为文本 (ASR)"""
    def __init__(self, model_size="tiny", device="auto"):
        print(f"🧠 加载 Whisper 模型 ({model_size})... 这可能需要几分钟 (首次运行)")
        # compute_type="float32" 兼容性最好，如果有显卡可用 "float16" 或 "int8"
        self.model = WhisperModel(model_size, device=device, compute_type="float32")
        print("✅ 模型加载完成")

    def transcribe(self, audio_array):
        """转录音频"""
        if len(audio_array) == 0:
            return ""
        
        # 保存临时文件供 whisper 读取
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            temp_path = f.name
            sf.write(temp_path, audio_array, 16000)

        try:
            segments, info = self.model.transcribe(temp_path, beam_size=5, language=SOURCE_LANGUAGE_CODE)
            text = " ".join([segment.text for segment in segments]).strip()
            return text
        except Exception as e:
            print(f"❌ 识别错误: {e}")
            return ""
        finally:
            os.unlink(temp_path)

class Translator:
    """负责文本翻译 (MT)"""
    def __init__(self, from_code, to_code):
        print(f"🌍 初始化翻译引擎 ({from_code} -> {to_code})...")
        # 更新包索引并安装语言包 (首次运行需要网络)
        try:
            argostranslate.package.update_package_index()
            available_packages = argostranslate.package.get_available_packages()
            
            # 检查是否已安装，未安装则下载
            package_to_install = next(
                filter(
                    lambda x: x.from_code == from_code and x.to_code == to_code,
                    available_packages
                ), None
            )
            
            if package_to_install:
                package_path = package_to_install.download()
                argostranslate.package.install_from_path(package_path)
                print("✅ 翻译模型准备就绪")
            else:
                # 尝试查找反向或其他变体，这里简化处理
                installed_languages = argostranslate.translate.get_installed_languages()
                lang_codes = [f"{l.code}" for l in installed_languages]
                print(f"⚠️ 未找到直接从 {from_code} 到 {to_code} 的包。已安装语言: {lang_codes}")
                
        except Exception as e:
            print(f"⚠️ 翻译包初始化警告 (如果是离线状态请忽略): {e}")

    def translate(self, text):
        if not text:
            return ""
        try:
            translated_text = argostranslate.translate.translate(text, SOURCE_LANGUAGE_CODE, TARGET_LANGUAGE_CODE)
            return translated_text
        except Exception as e:
            print(f"❌ 翻译错误: {e}")
            return text

class TextToSpeech:
    """负责将文本转为语音 (TTS)"""
    def __init__(self):
        self.engine = pyttsx3.init()
        # 设置属性
        self.engine.setProperty('rate', 150)  # 语速
        self.engine.setProperty('volume', 0.9)  # 音量
        
        # 尝试设置目标语言的声音
        voices = self.engine.getProperty('voices')
        target_found = False
        for voice in voices:
            # 简单的启发式匹配，实际中可能需要更复杂的逻辑
            if TARGET_LANGUAGE_CODE.lower() in voice.languages or TARGET_LANGUAGE_CODE.upper() in voice.id:
                self.engine.setProperty('voice', voice.id)
                target_found = True
                print(f"🔊 使用语音: {voice.name}")
                break
        
        if not target_found:
            print("⚠️ 未找到特定目标语言语音，使用默认系统语音")

    def speak(self, text):
        if not text:
            return
        print(f"🔊 正在播报: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

class OfflineInterpreter:
    """主控制器：协调录音、识别、翻译和播报"""
    def __init__(self):
        self.recorder = AudioRecorder(SAMPLE_RATE, CHANNELS)
        self.asr = SpeechRecognizer(WHISPER_MODEL_SIZE)
        self.mt = Translator(SOURCE_LANGUAGE_CODE, TARGET_LANGUAGE_CODE)
        self.tts = TextToSpeech()
        self.running = True

    def run(self):
        print("\n🚀 离线同声传译已启动!")
        print(f"   源语言: {SOURCE_LANGUAGE_CODE} -> 目标语言: {TARGET_LANGUAGE_CODE}")
        print("   按 Ctrl+C 停止\n")

        try:
            while self.running:
                # 1. 录音
                audio_data = self.recorder.start_recording(CHUNK_DURATION)
                
                if len(audio_data) == 0:
                    continue

                # 2. 识别 (ASR)
                print("⏳ 识别中...")
                source_text = self.asr.transcribe(audio_data)
                
                if not source_text:
                    print("   (未检测到有效语音)")
                    continue
                
                print(f"🗣️  原文: {source_text}")

                # 3. 翻译 (MT)
                print("⏳ 翻译中...")
                target_text = self.mt.translate(source_text)
                print(f"📝 译文: {target_text}")

                # 4. 播报 (TTS)
                if target_text:
                    self.tts.speak(target_text)
                
                # 简单的流式控制：如果原文很长，可以考虑中断当前的录音循环优先处理
                # 这里采用简单的批处理方式
                
        except KeyboardInterrupt:
            print("\n🛑 用户终止程序")
            self.running = False
        except Exception as e:
            print(f"\n💥 发生严重错误: {e}")
            self.running = False

if __name__ == "__main__":
    # 可以在这里修改配置，或者通过命令行参数传入
    # 示例：将英语实时翻译成中文
    # SOURCE_LANGUAGE_CODE = "en"
    # TARGET_LANGUAGE_CODE = "zh"
    
    # 检查必要的依赖是否看起来正常 (简单检查)
    try:
        import sounddevice
        import numpy
    except ImportError:
        print("❌ 缺少必要的 Python 库，请运行: pip install sounddevice numpy faster-whisper argos-translate pyttsx3 soundfile")
        sys.exit(1)

    app = OfflineInterpreter()
    app.run()

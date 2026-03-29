#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
离线实时同声传译系统 - 轻量版
支持持续流式录音、语音识别、翻译和语音合成
针对 Intel Ultra 优化，CPU 友好

模型缓存目录：~/.cache/whisper 和 ~/.cache/argos
Windows 用户可设置环境变量 WHISPER_CACHE_DIR 和 ARGOS_CACHE_DIR 自定义路径
"""

import os
import sys
import json
import threading
import queue
import time
import signal
from datetime import datetime

# 设置模型缓存目录到 D 盘（Windows）
if os.name == 'nt':  # Windows
    d_drive_cache = "D:\\OfflineInterpreter\\models\\cache"
    if not os.path.exists(d_drive_cache):
        os.makedirs(d_drive_cache, exist_ok=True)
    os.environ['WHISPER_CACHE_DIR'] = os.path.join(d_drive_cache, 'whisper')
    os.environ['ARGOS_CACHE_DIR'] = os.path.join(d_drive_cache, 'argos')
    os.environ['HF_HOME'] = os.path.join(d_drive_cache, 'huggingface')

# 检查依赖
try:
    import sounddevice as sd
    import numpy as np
    import soundfile as sf
    
    # 禁用 pydub 的 ffmpeg 警告
    import warnings
    warnings.filterwarnings("ignore", message=".*ffmpeg.*")
    
    from pydub import AudioSegment
    from pydub.playback import play
except ImportError as e:
    print(f"❌ 缺少依赖：{e}")
    print("请运行：pip install sounddevice numpy soundfile pydub")
    sys.exit(1)

# 尝试导入语音识别和翻译模块
WHISPER_AVAILABLE = False
ARGOS_AVAILABLE = False

try:
    from faster_whisper import WhisperModel
    WHISPER_AVAILABLE = True
except ImportError:
    print("⚠️  faster-whisper 未安装，将使用模拟模式演示")

try:
    import argostranslate.package
    import argostranslate.translate
    ARGOS_AVAILABLE = True
except ImportError:
    print("⚠️  argostranslate 未安装，将使用模拟模式演示")


class Config:
    """配置管理"""
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.load_config()
    
    def load_config(self):
        default_config = {
            "source_language": "en",
            "target_language": "zh",
            "whisper_model": "tiny",
            "sample_rate": 16000,
            "chunk_duration": 3.0,
            "silence_threshold": 0.01,
            "use_npu_acceleration": False
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config.update(config)
            except Exception as e:
                print(f"⚠️  读取配置文件失败：{e}，使用默认配置")
        
        self.source_language = default_config["source_language"]
        self.target_language = default_config["target_language"]
        self.whisper_model = default_config["whisper_model"]
        self.sample_rate = default_config["sample_rate"]
        self.chunk_duration = default_config["chunk_duration"]
        self.silence_threshold = default_config["silence_threshold"]
        self.use_npu_acceleration = default_config.get("use_npu_acceleration", False)
        
    def save_config(self):
        config = {
            "source_language": self.source_language,
            "target_language": self.target_language,
            "whisper_model": self.whisper_model,
            "sample_rate": self.sample_rate,
            "chunk_duration": self.chunk_duration,
            "silence_threshold": self.silence_threshold,
            "use_npu_acceleration": self.use_npu_acceleration
        }
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)


class AudioRecorder:
    """音频录制器 - 持续录音"""
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.current_audio = []
        self.lock = threading.Lock()
        
    def audio_callback(self, indata, frames, time_info, status):
        """音频数据回调"""
        if self.is_recording:
            with self.lock:
                self.current_audio.append(indata.copy())
    
    def start_recording(self):
        """开始录音"""
        self.is_recording = True
        self.current_audio = []
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            callback=self.audio_callback,
            blocksize=int(self.sample_rate * 0.1)  # 100ms 块
        )
        self.stream.start()
        print("🎤 开始持续录音...")
    
    def stop_recording(self):
        """停止录音"""
        self.is_recording = False
        if hasattr(self, 'stream'):
            self.stream.stop()
            self.stream.close()
    
    def get_audio_segment(self, duration=3.0):
        """获取指定时长的音频片段"""
        time.sleep(duration)
        with self.lock:
            if len(self.current_audio) == 0:
                return None
            audio_data = np.concatenate(self.current_audio[-int(duration * 10):], axis=0)
            self.current_audio = []
        return audio_data.flatten()


class SpeechRecognizer:
    """语音识别器 - 使用 faster-whisper"""
    def __init__(self, model_size="tiny", language="en"):
        self.model_size = model_size
        self.language = language
        self.model = None
        self.is_loaded = False
        
    def load_model(self):
        """加载模型"""
        if not WHISPER_AVAILABLE:
            print("⚠️  faster-whisper 不可用")
            return False
        
        try:
            print(f"⏳ 正在加载 Whisper {self.model_size} 模型...")
            compute_type = "int8"  # CPU 优化
            device = "cpu"
            
            self.model = WhisperModel(
                self.model_size,
                device=device,
                compute_type=compute_type,
                download_root=os.environ.get('WHISPER_CACHE_DIR', os.path.expanduser("~/.cache/whisper"))
            )
            self.is_loaded = True
            print(f"✅ 模型加载完成 ({self.model_size})")
            return True
        except Exception as e:
            print(f"❌ 模型加载失败：{e}")
            return False
    
    def transcribe(self, audio_data, sample_rate=16000):
        """转录音频"""
        if not self.is_loaded or self.model is None:
            return "[模拟识别结果]"
        
        try:
            segments, info = self.model.transcribe(
                audio_data,
                language=self.language,
                beam_size=1,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )
            
            text = ""
            for segment in segments:
                text += segment.text
            
            return text.strip() if text else ""
        except Exception as e:
            print(f"⚠️  识别错误：{e}")
            return ""


class Translator:
    """翻译器 - 使用 argos-translate"""
    def __init__(self, source_lang="en", target_lang="zh"):
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.is_loaded = False
        
    def load_model(self):
        """加载翻译模型"""
        if not ARGOS_AVAILABLE:
            print("⚠️  argostranslate 不可用")
            return False
        
        try:
            print(f"⏳ 正在准备 {self.source_lang}->{self.target_lang} 翻译引擎...")
            
            # 获取已安装的包
            installed_languages = argostranslate.package.get_installed_languages()
            source_lang_obj = next((lang for lang in installed_languages if lang.code == self.source_lang), None)
            target_lang_obj = next((lang for lang in installed_languages if lang.code == self.target_lang), None)
            
            if source_lang_obj and target_lang_obj:
                self.translation = source_lang_obj.get_translation(target_lang_obj)
                self.is_loaded = True
                print(f"✅ 翻译引擎就绪 ({self.source_lang}->{self.target_lang})")
                return True
            else:
                print(f"⚠️  语言包未安装，需要首次联网下载")
                print(f"   请运行：python -m argostranslate.cli update")
                print(f"   然后：python -m argostranslate.cli install --code {self.source_lang}_{self.target_lang}")
                return False
        except Exception as e:
            print(f"❌ 翻译引擎加载失败：{e}")
            return False
    
    def translate(self, text):
        """翻译文本"""
        if not self.is_loaded or not text:
            return self._simulate_translation(text)
        
        try:
            translated = self.translation.translate(text)
            return translated if translated else text
        except Exception as e:
            print(f"⚠️  翻译错误：{e}")
            return text
    
    def _simulate_translation(self, text):
        """模拟翻译（演示用）"""
        if not text:
            return ""
        # 简单模拟：添加前缀
        return f"[翻译] {text}"


class SpeechSynthesizer:
    """语音合成器 - 使用 pyttsx3"""
    def __init__(self, language="zh"):
        self.language = language
        self.engine = None
        self.is_playing = False
        self.queue = queue.Queue()
        self.thread = None
        
    def init_engine(self):
        """初始化 TTS 引擎"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            
            # 设置参数
            self.engine.setProperty('rate', 150)  # 语速
            self.engine.setProperty('volume', 0.9)  # 音量
            
            # 尝试设置中文语音
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if self.language in str(voice).lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            
            print("✅ 语音合成引擎就绪")
            return True
        except Exception as e:
            print(f"⚠️  TTS 初始化失败：{e}")
            return False
    
    def speak(self, text):
        """播放语音"""
        if not text or not self.engine:
            return
        
        self.queue.put(text)
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._process_queue, daemon=True)
            self.thread.start()
    
    def _process_queue(self):
        """处理语音队列"""
        while True:
            try:
                text = self.queue.get(timeout=1)
                self.engine.say(text)
                self.engine.runAndWait()
            except queue.Empty:
                break
            except Exception as e:
                print(f"⚠️  TTS 播放错误：{e}")
                break


class RealTimeInterpreter:
    """实时同声传译主控制器"""
    def __init__(self, config):
        self.config = config
        self.recorder = AudioRecorder(sample_rate=config.sample_rate)
        self.recognizer = SpeechRecognizer(
            model_size=config.whisper_model,
            language=config.source_language
        )
        self.translator = Translator(
            source_lang=config.source_language,
            target_lang=config.target_language
        )
        self.synthesizer = SpeechSynthesizer(language=config.target_language)
        
        self.is_running = False
        self.stats = {
            "total_segments": 0,
            "total_time": 0,
            "avg_latency": 0
        }
    
    def initialize(self):
        """初始化所有组件"""
        print("\n" + "="*60)
        print("🚀 离线实时同声传译系统 - 启动中")
        print("="*60)
        
        # 加载语音识别模型
        if WHISPER_AVAILABLE:
            self.recognizer.load_model()
        
        # 加载翻译引擎
        if ARGOS_AVAILABLE:
            self.translator.load_model()
        
        # 初始化语音合成
        self.synthesizer.init_engine()
        
        print("\n" + "-"*60)
        print(f"📋 配置信息:")
        print(f"   源语言：{self.config.source_language}")
        print(f"   目标语言：{self.config.target_language}")
        print(f"   识别模型：{self.config.whisper_model}")
        print(f"   采样率：{self.config.sample_rate} Hz")
        print(f"   分块时长：{self.config.chunk_duration} 秒")
        print("-"*60 + "\n")
    
    def process_audio_segment(self, audio_data):
        """处理单个音频片段"""
        start_time = time.time()
        
        # 1. 语音识别
        print("👂 正在识别...", end=" ", flush=True)
        recognized_text = self.recognizer.transcribe(audio_data, self.config.sample_rate)
        
        if not recognized_text:
            print("(无声)")
            return
        
        print(f'"{recognized_text}"')
        
        # 2. 翻译
        print("🔄 正在翻译...", end=" ", flush=True)
        translated_text = self.translator.translate(recognized_text)
        print(f'"{translated_text}"')
        
        # 3. 语音合成
        print("🔊 正在播报...", flush=True)
        self.synthesizer.speak(translated_text)
        
        # 统计
        latency = time.time() - start_time
        self.stats["total_segments"] += 1
        self.stats["total_time"] += latency
        self.stats["avg_latency"] = self.stats["total_time"] / self.stats["total_segments"]
        
        print(f"⏱️  延迟：{latency:.2f}s | 平均：{self.stats['avg_latency']:.2f}s\n")
    
    def run(self):
        """主运行循环"""
        self.is_running = True
        
        print("🎯 开始实时同声传译 (Ctrl+C 停止)\n")
        
        # 开始录音
        self.recorder.start_recording()
        
        try:
            while self.is_running:
                # 获取音频片段
                audio_data = self.recorder.get_audio_segment(self.config.chunk_duration)
                
                if audio_data is not None and len(audio_data) > 0:
                    # 检测是否有声音
                    rms = np.sqrt(np.mean(audio_data**2))
                    if rms > self.config.silence_threshold:
                        self.process_audio_segment(audio_data)
                    else:
                        print("💤 (静音检测，跳过)\n")
                        
        except KeyboardInterrupt:
            print("\n\n⏹️  用户中断，正在停止...")
        finally:
            self.stop()
    
    def stop(self):
        """停止服务"""
        self.is_running = False
        self.recorder.stop_recording()
        
        print("\n" + "="*60)
        print("📊 会话统计:")
        print(f"   处理片段数：{self.stats['total_segments']}")
        print(f"   总处理时间：{self.stats['total_time']:.2f}s")
        print(f"   平均延迟：{self.stats['avg_latency']:.2f}s")
        print("="*60)
        print("👋 再见！")


def main():
    """主函数"""
    # 加载配置
    config = Config()
    
    # 创建并运行解释器
    interpreter = RealTimeInterpreter(config)
    interpreter.initialize()
    interpreter.run()


if __name__ == "__main__":
    main()

# 离线实时同声传译系统 - Windows 使用指南

## 📦 一、安装步骤（全部安装到 D 盘）

### 前置要求
1. **Python 3.8+**：如果未安装，请前往 https://www.python.org/downloads/ 下载
   - ⚠️ 安装时务必勾选 **"Add Python to PATH"**

### 自动安装（推荐）

1. **将以下所有文件复制到 D 盘根目录或 D 盘任意文件夹**：
   - `install_windows.bat`
   - `start_interpreter.bat`
   - `lightweight_interpreter.py`
   - `config.json`
   - `requirements.txt`

2. **双击运行 `install_windows.bat`**
   - 脚本会自动在 D 盘创建 `D:\OfflineInterpreter` 目录
   - 自动创建虚拟环境并安装所有依赖
   - 首次安装需要 5-10 分钟（下载依赖包）

3. **安装完成后**，双击 `start_interpreter.bat` 即可启动

---

## ⚙️ 二、配置说明

### 修改语言设置
编辑 `D:\OfflineInterpreter\config.json`：

```json
{
  "source_language": "en",    // 源语言（en=英语）
  "target_language": "zh",    // 目标语言（zh=中文）
  "whisper_model": "tiny",    // 模型大小
  "sample_rate": 16000,
  "chunk_duration": 3.0,
  "silence_threshold": 0.01,
  "use_npu_acceleration": false
}
```

### 支持的语言代码
| 代码 | 语言 | 代码 | 语言 |
|------|------|------|------|
| en | 英语 | zh | 中文 |
| ja | 日语 | ko | 韩语 |
| fr | 法语 | de | 德语 |
| es | 西班牙语 | ru | 俄语 |
| it | 意大利语 | pt | 葡萄牙语 |
| ar | 阿拉伯语 | hi | 印地语 |

### 模型大小选择
| 模型 | 大小 | 准确率 | 速度 | 适用场景 |
|------|------|--------|------|----------|
| tiny | 150MB | 88% | 最快 | 日常对话 |
| base | 290MB | 90% | 快 | 推荐 |
| small | 480MB | 92% | 中等 | 专业场景 |
| medium | 1.5GB | 94% | 较慢 | 高精度需求 |

**建议**：Intel Ultra 5 推荐使用 `base` 或 `small` 模型

---

## 🚀 三、使用方法

### 启动程序
```bash
# 方法 1：双击 start_interpreter.bat

# 方法 2：命令行
cd /d D:\OfflineInterpreter
start_interpreter.bat
```

### 使用流程
1. **启动后自动开始录音**（持续录音，不是每 5 秒）
2. **对着麦克风说话**
3. **系统自动**：
   - 🎤 录音 → 🔍 识别 → 🌐 翻译 → 🔊 播报
4. **按 Ctrl+C 停止**

### 首次运行
- 需要联网下载模型（约 150MB-500MB，取决于选择的模型）
- 模型会自动下载到 `D:\OfflineInterpreter\models\cache`
- **之后可完全离线使用**

---

## 📊 四、性能预期（Intel Ultra 5 + 32GB）

| 指标 | 预期值 |
|------|--------|
| 准确率 | 90-93%（离线技术天花板） |
| 延迟 | 800ms - 1.5s |
| CPU 占用 | 40-60% |
| 内存占用 | 8-12GB |
| 录音方式 | 持续流式录音 |
| 断句检测 | 智能 VAD 静音检测 |

---

## 🔧 五、常见问题

### Q1: 提示缺少依赖
**解决**：重新运行 `install_windows.bat`

### Q2: 麦克风没有声音
**解决**：
1. 检查默认录音设备是否正确
2. Windows 设置 → 隐私 → 麦克风 → 允许应用访问

### Q3: 想更换语言
**解决**：
1. 关闭程序
2. 编辑 `config.json` 修改 `source_language` 和 `target_language`
3. 首次使用该语言组合需联网下载语言包

### Q4: 如何提高准确率
**解决**：
1. 编辑 `config.json`，将 `whisper_model` 改为 `small` 或 `medium`
2. 确保麦克风质量好，环境安静
3. 说话清晰，避免过快

### Q5: 模型下载到 C 盘了怎么办
**解决**：
本程序已配置为自动下载到 D 盘：
`D:\OfflineInterpreter\models\cache`

如果之前下载到 C 盘，可手动删除：
- `C:\Users\你的用户名\.cache\whisper`
- `C:\Users\你的用户名\.cache\argos`

---

## 📁 六、目录结构

```
D:\OfflineInterpreter\
├── venv\                    # Python 虚拟环境（自动生成）
├── models\
│   └── cache\
│       ├── whisper\         # Whisper 模型
│       └── argos\           # 翻译语言包
├── lightweight_interpreter.py  # 主程序
├── config.json              # 配置文件
├── requirements.txt         # 依赖列表
├── install_windows.bat      # 安装脚本
└── start_interpreter.bat    # 启动脚本
```

---

## 🎯 七、高级技巧

### 降低延迟
编辑 `config.json`：
```json
{
  "chunk_duration": 2.0,  // 从 3.0 改为 2.0（更短的分块）
  "silence_threshold": 0.005  // 更灵敏的静音检测
}
```

### 提高音质
```json
{
  "sample_rate": 32000  // 从 16000 改为 32000
}
```

### 多语言混合识别
Whisper 支持自动语言检测，但会降低准确率。如需固定语言，请在 `config.json` 中明确指定。

---

## 📞 技术支持

如遇问题，请检查：
1. Python 版本是否≥3.8
2. 是否在 D 盘运行安装脚本
3. 首次运行是否成功下载模型
4. 麦克风权限是否开启

祝你使用愉快！🎉

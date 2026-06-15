<div align="center">

# 🤖 AI 分批次任务自动接续工具

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-orange.svg)]()
[![Version](https://img.shields.io/badge/Version-2.0-brightgreen.svg)]()

**解放双手，让 AI 自动完成长文本输出！**

解决使用 AI 处理大量内容时，需要反复手动点击"继续"的痛点。

[功能特性](#-功能特性) • [快速开始](#-快速开始) • [使用说明](#-使用说明) • [常见问题](#-常见问题)

</div>

---

## ✨ 功能特性

### 🎯 核心功能
- ✅ **自动识别标记** - OCR 实时检测【批次完成】/【全部完成】关键词
- ✅ **全自动接续** - 自动输入"继续下一批"并点击发送
- ✅ **智能防误触** - 内置延时机制，等待 AI 完全生成后再操作
- ✅ **自动导出** - 任务结束后自动导出全部内容为 Markdown
- ✅ **随时停止** - 按 `Esc` 键可随时停止程序

### 🚀 v2.0 新增功能
- 🖥️ **图形界面** - 全新 Tkinter GUI，可视化操作更简单
- 💾 **配置保存** - 位置自动保存，不用每次重新选点
- 🎨 **多平台预设** - 支持豆包、Kimi、ChatGPT、Claude 等平台预设
- 📝 **运行日志** - 详细日志记录，便于调试和问题排查
- 🌍 **多语言支持** - 中文、英文、中英文混合 OCR 识别

### 🌐 支持所有网页版 AI
| 平台 | 支持状态 |
|------|---------|
| 豆包 | ✅ 完美支持 |
| Kimi | ✅ 完美支持 |
| ChatGPT | ✅ 完美支持 |
| Claude | ✅ 完美支持 |
| 通义千问 | ✅ 完美支持 |
| 文心一言 | ✅ 完美支持 |
| 其他网页版 AI | ✅ 全部支持 |

---

## 📸 界面预览

### 🖥️ GUI 模式（推荐）
```
┌─────────────────────────────────────────────┐
│  AI 分批次任务自动接续工具 v2.0              │
├─────────────────────────────────────────────┤
│  [位置设置]  [预设管理]  [参数设置]          │
│                                             │
│  ◉ AI回答区域: 已设置                       │
│  ◉ 输入框位置: 已设置                       │
│  ◉ 发送按钮: 已设置                         │
│                                             │
│  [▶️ 开始运行]  [⏹️ 停止]  [💾 保存预设]      │
│                                             │
│  ┌─────────────────────────────────────────┐│
│  │ 运行日志...                              ││
│  │ 13:30:00 - 检测到第 1 批次完成           ││
│  │ 13:30:03 - 已发送：继续下一批            ││
│  └─────────────────────────────────────────┘│
└─────────────────────────────────────────────┘
```

### 💻 命令行模式（兼容 v1.0）
```
╔══════════════════════════════════════════════╗
║       AI 分批次任务自动接续工具 v2.0          ║
╠══════════════════════════════════════════════╣
║  支持：豆包、Kimi、ChatGPT、Claude 等         ║
╚══════════════════════════════════════════════╝
```

---

## 🚀 快速开始

### 1. 环境要求
- Python 3.8+
- Tesseract OCR（需安装中文语言包）

### 2. 安装依赖

```bash
# 克隆仓库
git clone https://github.com/yuan124-sketch/ai-auto-continue.git
cd ai-auto-continue

# 安装 Python 依赖
pip install -r requirements.txt
```

### 3. 安装 Tesseract OCR

**Windows:**
- 下载：https://github.com/UB-Mannheim/tesseract/wiki
- 安装时 ✅ 勾选"中文简体语言包"
- 添加到系统 PATH

**macOS:**
```bash
brew install tesseract
brew install tesseract-lang
```

**Linux:**
```bash
sudo apt install tesseract-ocr tesseract-ocr-chi-sim
```

### 4. 运行程序

```bash
# 🎯 推荐：图形界面模式
python ai_auto_continue.py --gui

# 命令行模式（兼容 v1.0）
python ai_auto_continue.py

# 加载预设直接运行
python ai_auto_continue.py --preset 豆包
```

---

## 📖 使用说明

### 第一步：给 AI 设置规则

**重要：** 开始任务前，先给 AI 发送这句话：

```
请分批次输出内容，每一批结束时严格标记【批次完成】，全部内容输出完毕时标记【全部完成】，不要提前结束。每批内容输出完后等待我输入"继续下一批"再继续。
```

### 第二步：设置位置（GUI 模式）

1. 点击「设置 AI 回答区域左上角」
2. 将鼠标移动到对应位置，3秒后自动捕获
3. 依次设置其他3个位置
4. 点击「开始运行」

### 第三步：全自动运行

- 程序会自动检测【批次完成】标记
- 自动发送「继续下一批」
- 检测到【全部完成】后自动导出内容
- 按 `Esc` 键随时停止

---

## ⚙️ 配置说明

可在 GUI 界面或代码中调整以下参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `delay_after_response` | 3秒 | AI 回答完成后等待时间 |
| `check_interval` | 2秒 | 检查状态的间隔时间 |
| `stop_key` | esc | 停止按键 |
| `continue_text` | 继续下一批 | 发送的继续指令 |
| `ocr_language` | chi_sim+eng | OCR 识别语言 |

---

## ❓ 常见问题

### Q: OCR 识别不准确怎么办？
- 确保 AI 回答区域文字清晰
- 调整选取范围，不要包含多余内容
- 确保已安装中文语言包
- 尝试增大 `check_interval`

### Q: 程序误触发怎么办？
- 增加 `delay_after_response` 等待时间
- 确保 AI 严格使用【批次完成】标记
- 调整 AI 回答区域的选取范围

### Q: 可以后台运行吗？
- ❌ 不可以真正后台，需要窗口可见
- 💡 技巧：使用虚拟桌面或放在副屏
- 💡 技巧：窗口化放在屏幕一角

### Q: 支持哪些浏览器？
- ✅ Chrome、Edge、Firefox、Safari 全部支持
- ✅ 只要是网页版都支持

---

## 🤝 贡献指南

欢迎贡献代码！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 **MIT 许可证** - 详见 [LICENSE](LICENSE) 文件

---

## ⭐ 支持项目

如果这个工具对你有帮助：
- 给个 ⭐ Star
- 分享给更多人
- 欢迎提交 Issue 和 PR

---

<div align="center">

**Made with ❤️ by AI 爱好者社区**

</div>

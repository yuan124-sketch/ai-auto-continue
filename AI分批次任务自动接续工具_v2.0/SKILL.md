---
name: ai-auto-continue
title: AI分批次任务自动接续工具
description: 解决AI处理大量内容时需反复手动点击"继续"的痛点，自动识别批次完成标记、自动发送继续指令、任务结束自动导出全部内容，支持所有网页版AI，新增GUI界面、多平台预设、日志功能
version: 2.0.0
author: AI Assistant
category: automation
tags:
  - AI
  - 自动化
  - OCR
  - 批量处理
  - GUI
dependencies:
  python:
    - pyautogui>=0.9.54
    - pyperclip>=1.8.2
    - keyboard>=0.13.5
    - pytesseract>=0.3.10
    - Pillow>=10.0.0
  system:
    - Tesseract OCR (需安装中文语言包)
    - Python tkinter (通常随Python自带)
---
# AI分批次任务自动接续工具
## 功能介绍
解决使用AI处理大量内容时，需要反复手动点击"继续"的痛点。全自动识别批次完成标记、自动发送继续指令、任务结束自动导出全部内容。

## v2.0 新增特性
- **🖥️ 图形界面** - 基于tkinter的直观GUI操作界面
- **📁 配置文件** - 自动保存位置设置，无需每次重新选点
- **🎯 多平台预设** - 保存不同AI平台的位置预设（豆包、Kimi、ChatGPT等）
- **📝 运行日志** - 详细日志记录，便于调试和问题排查
- **🌍 多语言OCR** - 支持中文、英文、中英文混合识别

## 核心特性
- **自动识别标记**：OCR实时检测【批次完成】/【全部完成】关键词
- **全自动接续**：自动输入"继续下一批"并点击发送
- **防误操作**：内置延时机制，等待AI完全生成后再操作
- **自动导出**：任务结束后自动导出全部内容为 `.md` 文件
- **通用适配**：支持所有网页版AI（豆包、Kimi、ChatGPT、Claude等）
- **随时停止**：按 `Esc` 键可随时停止程序

## 使用方法
### 1. 前置准备
- 安装Tesseract OCR引擎及中文语言包
- 打开网页版AI

### 2. 给AI设置规则
发送给AI：
```
请分批次输出内容，每一批结束时严格标记【批次完成】，全部内容输出完毕时标记【全部完成】，不要提前结束。每批内容输出完后等待我输入"继续下一批"再继续。
```

### 3. 运行工具
**图形界面模式（推荐）：**
```bash
python ai_auto_continue.py --gui
```

**命令行模式：**
```bash
python ai_auto_continue.py
```

**加载预设直接运行：**
```bash
python ai_auto_continue.py --preset 豆包
```

### 4. 图形界面操作
1. **设置位置** - 点击每个位置的"设置"按钮，3秒后自动捕获鼠标位置
2. **保存预设** - 设置完成后点击"保存"，命名为对应平台名称
3. **调整参数** - 可设置OCR语言、继续指令、检查间隔
4. **开始运行** - 点击"开始运行"按钮启动自动接续

## 配置文件说明
配置文件自动保存在：
- Windows: `C:\Users\用户名\.ai_auto_continue\`
- Linux/Mac: `~/.ai_auto_continue/`

目录结构：
```
.ai_auto_continue/
├── default.json          # 默认配置
├── presets/              # 平台预设文件夹
│   ├── 豆包.json
│   ├── Kimi.json
│   └── ChatGPT.json
└── logs/                 # 运行日志文件夹
    └── ai_auto_continue_20240615.log
```

## 文件说明
```
├── SKILL.md              # Skill元数据文件（本文件）
├── ai_auto_continue.py   # 主程序脚本 (v2.0)
├── requirements.txt      # Python依赖包
└── README.md             # 详细使用说明
```

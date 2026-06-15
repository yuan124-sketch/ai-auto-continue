#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI分批次任务自动接续工具 v2.0
支持所有网页版AI：豆包、Kimi、ChatGPT、Claude等
新增功能：配置文件、多平台预设、日志、GUI界面、多语言OCR
"""
import time
import pyautogui
import pyperclip
import keyboard
import pytesseract
from PIL import ImageGrab
import os
import sys
import json
import logging
import threading
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ==================== 配置管理类 ====================
class ConfigManager:
    """配置文件管理器"""
    
    def __init__(self, config_dir=None):
        if config_dir is None:
            self.config_dir = Path.home() / '.ai_auto_continue'
        else:
            self.config_dir = Path(config_dir)
        
        self.config_dir.mkdir(exist_ok=True)
        self.presets_dir = self.config_dir / 'presets'
        self.presets_dir.mkdir(exist_ok=True)
        
        # 默认配置
        self.default_config = {
            'delay_after_response': 3,
            'check_interval': 2,
            'stop_key': 'esc',
            'ocr_language': 'chi_sim+eng',
            'continue_message': '继续下一批',
            'batch_keywords': ['【批次完成】', '批次完成', '请输入继续'],
            'done_keywords': ['【全部完成】', '全部完成']
        }
    
    def get_config_path(self, name='default'):
        """获取配置文件路径"""
        return self.config_dir / f'{name}.json'
    
    def get_preset_path(self, name):
        """获取预设文件路径"""
        return self.presets_dir / f'{name}.json'
    
    def save_config(self, config, name='default'):
        """保存配置"""
        path = self.get_config_path(name)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    
    def load_config(self, name='default'):
        """加载配置"""
        path = self.get_config_path(name)
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self.default_config.copy()
    
    def save_preset(self, name, positions):
        """保存平台预设"""
        preset = {
            'name': name,
            'positions': positions,
            'created_at': datetime.now().isoformat()
        }
        path = self.get_preset_path(name)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(preset, f, indent=2, ensure_ascii=False)
        return True
    
    def load_preset(self, name):
        """加载平台预设"""
        path = self.get_preset_path(name)
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def list_presets(self):
        """列出所有预设"""
        presets = []
        for f in self.presets_dir.glob('*.json'):
            try:
                with open(f, 'r', encoding='utf-8') as fp:
                    data = json.load(fp)
                    presets.append(data.get('name', f.stem))
            except:
                presets.append(f.stem)
        return sorted(presets)
    
    def delete_preset(self, name):
        """删除预设"""
        path = self.get_preset_path(name)
        if path.exists():
            path.unlink()
            return True
        return False

# ==================== 日志管理类 ====================
class Logger:
    """日志管理器"""
    
    def __init__(self, log_dir=None):
        if log_dir is None:
            self.log_dir = Path.home() / '.ai_auto_continue' / 'logs'
        else:
            self.log_dir = Path(log_dir)
        
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建logger
        self.logger = logging.getLogger('AIAutoContinue')
        self.logger.setLevel(logging.DEBUG)
        
        # 避免重复添加handler
        if not self.logger.handlers:
            # 文件handler
            timestamp = datetime.now().strftime("%Y%m%d")
            log_file = self.log_dir / f'ai_auto_continue_{timestamp}.log'
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            
            # 控制台handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # 格式
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def info(self, msg):
        self.logger.info(msg)
    
    def debug(self, msg):
        self.logger.debug(msg)
    
    def warning(self, msg):
        self.logger.warning(msg)
    
    def error(self, msg, exc_info=False):
        self.logger.error(msg, exc_info=exc_info)

# ==================== 主程序类 ====================
class AIAutoContinue:
    def __init__(self, use_gui=False):
        self.config_manager = ConfigManager()
        self.logger = Logger()
        self.config = self.config_manager.load_config()
        
        self.positions = {}
        self.running = False
        self.use_gui = use_gui
        self.gui = None
        
        # 从配置加载参数
        self.stop_key = self.config.get('stop_key', 'esc')
        self.delay_after_response = self.config.get('delay_after_response', 3)
        self.check_interval = self.config.get('check_interval', 2)
        self.ocr_language = self.config.get('ocr_language', 'chi_sim+eng')
        self.continue_message = self.config.get('continue_message', '继续下一批')
        self.batch_keywords = self.config.get('batch_keywords', ['【批次完成】', '批次完成', '请输入继续'])
        self.done_keywords = self.config.get('done_keywords', ['【全部完成】', '全部完成'])
        
        self.logger.info("AIAutoContinue 初始化完成")
    
    def set_ocr_language(self, lang):
        """设置OCR语言"""
        lang_map = {
            '中文': 'chi_sim',
            '英文': 'eng',
            '中英文': 'chi_sim+eng'
        }
        self.ocr_language = lang_map.get(lang, 'chi_sim+eng')
        self.logger.info(f"OCR语言设置为: {self.ocr_language}")
    
    def get_position(self, name):
        """获取用户点击的位置"""
        msg = f"\n请将鼠标移动到【{name}】，然后按回车键确认..."
        print(msg)
        self.logger.info(f"等待设置位置: {name}")
        input()
        x, y = pyautogui.position()
        print(f"✓ {name} 位置已记录: ({x}, {y})")
        self.logger.info(f"{name} 位置: ({x}, {y})")
        return (x, y)
    
    def setup_positions(self):
        """设置四个关键位置"""
        print("=" * 50)
        print("📌 位置设置步骤")
        print("=" * 50)
        
        self.positions['ai_top_left'] = self.get_position('AI回答区域 左上角')
        self.positions['ai_bottom_right'] = self.get_position('AI回答区域 右下角')
        self.positions['input_box'] = self.get_position('输入框位置')
        self.positions['send_button'] = self.get_position('发送按钮位置')
        
        print("\n✅ 所有位置设置完成！")
        self.logger.info("所有位置设置完成")
        print(f"\n按回车键开始自动运行，按【{self.stop_key.upper()}】随时停止")
        input()
    
    def check_ai_response(self):
        """检查AI回答区域是否包含完成标记"""
        try:
            x1, y1 = self.positions['ai_top_left']
            x2, y2 = self.positions['ai_bottom_right']
            
            # 截取AI回答区域
            screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))
            
            # OCR识别文字
            text = pytesseract.image_to_string(screenshot, lang=self.ocr_language)
            
            # 检查全部完成关键词
            for keyword in self.done_keywords:
                if keyword in text:
                    self.logger.debug(f"检测到完成标记: {keyword}")
                    return 'all_done'
            
            # 检查批次完成关键词
            for keyword in self.batch_keywords:
                if keyword in text:
                    self.logger.debug(f"检测到批次标记: {keyword}")
                    return 'batch_done'
            
            return 'generating'
            
        except Exception as e:
            self.logger.error(f"识别错误: {e}", exc_info=True)
            print(f"识别错误: {e}")
            return 'error'
    
    def send_continue(self):
        """发送继续下一批指令"""
        # 点击输入框
        pyautogui.click(self.positions['input_box'])
        time.sleep(0.3)
        
        # 全选并删除现有内容
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.1)
        pyautogui.press('backspace')
        time.sleep(0.1)
        
        # 输入并发送
        pyperclip.copy(self.continue_message)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.2)
        
        pyautogui.click(self.positions['send_button'])
        msg = f"📤 已发送：{self.continue_message}"
        print(msg)
        self.logger.info(msg)
    
    def export_content(self):
        """导出全部对话内容为markdown"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ai_chat_export_{timestamp}.md"
        
        # 点击AI回答区域
        pyautogui.click(self.positions['ai_top_left'][0] + 50, self.positions['ai_top_left'][1] + 50)
        time.sleep(0.3)
        
        # 全选复制
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.5)
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.5)
        
        content = pyperclip.paste()
        
        # 保存文件
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        msg = f"\n📄 内容已导出到: {filename}"
        print(msg)
        print("📋 同时已复制到剪贴板")
        self.logger.info(f"内容已导出: {filename}")
        return filename
    
    def stop_listener(self):
        """监听停止按键"""
        while self.running:
            if keyboard.is_pressed(self.stop_key):
                msg = "\n⏹️  用户手动停止"
                print(msg)
                self.logger.info("用户手动停止程序")
                self.running = False
                break
            time.sleep(0.1)
    
    def run(self):
        """主运行循环 - 命令行模式"""
        self.setup_positions()
        
        print("\n" + "=" * 50)
        print("🚀 开始自动运行...")
        print("=" * 50)
        self.logger.info("开始自动运行")
        
        self.running = True
        batch_count = 0
        
        stop_thread = threading.Thread(target=self.stop_listener, daemon=True)
        stop_thread.start()
        
        try:
            while self.running:
                status = self.check_ai_response()
                
                if status == 'all_done':
                    print("\n🎉 检测到【全部完成】，任务结束！")
                    self.logger.info("检测到全部完成，任务结束")
                    self.export_content()
                    self.running = False
                    break
                
                elif status == 'batch_done':
                    batch_count += 1
                    print(f"\n✅ 检测到第 {batch_count} 批次完成")
                    self.logger.info(f"第 {batch_count} 批次完成")
                    time.sleep(self.delay_after_response)
                    self.send_continue()
                    time.sleep(5)  # 等待AI开始生成
                
                elif status == 'generating':
                    print(f"⏳ AI正在生成中... (按 {self.stop_key.upper()} 停止)", end='\r')
                
                time.sleep(self.check_interval)
        
        except KeyboardInterrupt:
            print("\n⏹️  程序中断")
            self.logger.info("程序被键盘中断")
        
        finally:
            self.running = False
            print("\n🏁 程序结束")
            self.logger.info("程序结束")

# ==================== GUI界面类 ====================
class AIAutoContinueGUI:
    """图形界面"""
    
    def __init__(self, app):
        self.app = app
        self.app.gui = self
        self.root = tk.Tk()
        self.root.title("AI分批次任务自动接续工具 v2.0")
        self.root.geometry("600x550")
        self.root.resizable(True, True)
        
        # 设置主题
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass
        
        self.current_positions = {}
        self.setuping_position = None
        self.position_vars = {}
        
        self.create_widgets()
        self.load_presets_list()
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 标题
        title_label = ttk.Label(
            main_frame, 
            text="🤖 AI分批次任务自动接续工具",
            font=('微软雅黑', 16, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 15))
        
        # ==================== 预设管理区 ====================
        preset_frame = ttk.LabelFrame(main_frame, text="📁 平台预设", padding="10")
        preset_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        preset_frame.columnconfigure(1, weight=1)
        
        ttk.Label(preset_frame, text="选择预设:").grid(row=0, column=0, sticky=tk.W)
        
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(preset_frame, textvariable=self.preset_var, state='readonly')
        self.preset_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        self.preset_combo.bind('<<ComboboxSelected>>', self.on_preset_selected)
        
        ttk.Button(preset_frame, text="加载", command=self.load_preset, width=8).grid(row=0, column=2, padx=2)
        ttk.Button(preset_frame, text="保存", command=self.save_preset, width=8).grid(row=0, column=3, padx=2)
        ttk.Button(preset_frame, text="删除", command=self.delete_preset, width=8).grid(row=0, column=4, padx=2)
        
        # ==================== 位置设置区 ====================
        position_frame = ttk.LabelFrame(main_frame, text="📍 位置设置", padding="10")
        position_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        position_frame.columnconfigure(1, weight=1)
        
        position_names = [
            ('ai_top_left', 'AI回答区域 左上角'),
            ('ai_bottom_right', 'AI回答区域 右下角'),
            ('input_box', '输入框位置'),
            ('send_button', '发送按钮位置')
        ]
        
        for i, (key, name) in enumerate(position_names):
            ttk.Label(position_frame, text=f"{name}:").grid(row=i, column=0, sticky=tk.W, pady=3)
            
            var = tk.StringVar(value="未设置")
            self.position_vars[key] = var
            ttk.Label(position_frame, textvariable=var).grid(row=i, column=1, sticky=tk.W, padx=5)
            
            ttk.Button(
                position_frame, 
                text="设置", 
                command=lambda k=key, n=name: self.start_set_position(k, n),
                width=8
            ).grid(row=i, column=2, pady=3)
        
        # ==================== 参数设置区 ====================
        config_frame = ttk.LabelFrame(main_frame, text="⚙️ 参数设置", padding="10")
        config_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        config_frame.columnconfigure(1, weight=1)
        
        # OCR语言
        ttk.Label(config_frame, text="OCR语言:").grid(row=0, column=0, sticky=tk.W, pady=3)
        self.lang_var = tk.StringVar(value="中英文")
        lang_combo = ttk.Combobox(
            config_frame, 
            textvariable=self.lang_var,
            values=['中文', '英文', '中英文'],
            state='readonly',
            width=15
        )
        lang_combo.grid(row=0, column=1, sticky=tk.W, padx=5, pady=3)
        
        # 继续消息
        ttk.Label(config_frame, text="继续指令:").grid(row=1, column=0, sticky=tk.W, pady=3)
        self.continue_var = tk.StringVar(value=self.app.continue_message)
        ttk.Entry(config_frame, textvariable=self.continue_var).grid(
            row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=3
        )
        
        # 检查间隔
        ttk.Label(config_frame, text="检查间隔(秒):").grid(row=2, column=0, sticky=tk.W, pady=3)
        self.interval_var = tk.StringVar(value=str(self.app.check_interval))
        ttk.Entry(config_frame, textvariable=self.interval_var, width=10).grid(
            row=2, column=1, sticky=tk.W, padx=5, pady=3
        )
        
        # ==================== 运行控制区 ====================
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=4, column=0, columnspan=3, pady=15)
        
        self.start_btn = ttk.Button(
            control_frame, 
            text="🚀 开始运行", 
            command=self.start_run,
            width=20
        )
        self.start_btn.grid(row=0, column=0, padx=5)
        
        ttk.Button(
            control_frame, 
            text="⏹️ 停止 (Esc)", 
            command=self.stop_run,
            width=20
        ).grid(row=0, column=1, padx=5)
        
        # ==================== 日志区 ====================
        log_frame = ttk.LabelFrame(main_frame, text="📝 运行日志", padding="10")
        log_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        self.log_text = tk.Text(log_frame, height=8, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.log("程序启动，欢迎使用！")
    
    def log(self, message):
        """添加日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.app.logger.info(message)
    
    def load_presets_list(self):
        """加载预设列表"""
        presets = self.app.config_manager.list_presets()
        self.preset_combo['values'] = presets
        if presets:
            self.preset_combo.current(0)
    
    def on_preset_selected(self, event):
        """预设选中事件"""
        pass
    
    def load_preset(self):
        """加载预设"""
        name = self.preset_var.get()
        if not name:
            messagebox.showwarning("提示", "请先选择一个预设")
            return
        
        preset = self.app.config_manager.load_preset(name)
        if preset and 'positions' in preset:
            self.current_positions = preset['positions']
            self.app.positions = preset['positions']
            
            # 更新显示
            for key, pos in preset['positions'].items():
                if key in self.position_vars:
                    self.position_vars[key].set(f"({pos[0]}, {pos[1]})")
            
            self.log(f"已加载预设: {name}")
            messagebox.showinfo("成功", f"预设 '{name}' 加载成功！")
        else:
            messagebox.showerror("错误", "加载预设失败")
    
    def save_preset(self):
        """保存预设"""
        if not self.current_positions:
            messagebox.showwarning("提示", "请先设置位置")
            return
        
        name = filedialog.asksaveasfilename(
            title="保存预设",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")],
            initialdir=str(self.app.config_manager.presets_dir)
        )
        
        if name:
            name = Path(name).stem
            self.app.config_manager.save_preset(name, self.current_positions)
            self.load_presets_list()
            self.log(f"已保存预设: {name}")
            messagebox.showinfo("成功", f"预设 '{name}' 保存成功！")
    
    def delete_preset(self):
        """删除预设"""
        name = self.preset_var.get()
        if not name:
            messagebox.showwarning("提示", "请先选择一个预设")
            return
        
        if messagebox.askyesno("确认", f"确定要删除预设 '{name}' 吗？"):
            self.app.config_manager.delete_preset(name)
            self.load_presets_list()
            self.log(f"已删除预设: {name}")
    
    def start_set_position(self, key, name):
        """开始设置位置"""
        self.setuping_position = (key, name)
        self.status_var.set(f"请将鼠标移到【{name}】，3秒后自动捕获...")
        self.log(f"准备设置: {name}")
        self.root.after(3000, self.capture_position)
    
    def capture_position(self):
        """捕获当前鼠标位置"""
        if self.setuping_position:
            key, name = self.setuping_position
            x, y = pyautogui.position()
            self.current_positions[key] = (x, y)
            self.position_vars[key].set(f"({x}, {y})")
            self.log(f"{name} 位置已设置: ({x}, {y})")
            self.status_var.set("就绪")
            self.setuping_position = None
    
    def start_run(self):
        """开始运行"""
        if len(self.current_positions) < 4:
            messagebox.showwarning("提示", "请先完成所有4个位置的设置")
            return
        
        # 更新参数
        self.app.set_ocr_language(self.lang_var.get())
        self.app.continue_message = self.continue_var.get()
        try:
            self.app.check_interval = float(self.interval_var.get())
        except:
            pass
        
        self.app.positions = self.current_positions
        self.app.running = True
        
        # 启动监听线程
        stop_thread = threading.Thread(target=self.app.stop_listener, daemon=True)
        stop_thread.start()
        
        # 启动主循环线程
        run_thread = threading.Thread(target=self.run_loop, daemon=True)
        run_thread.start()
        
        self.start_btn.config(state=tk.DISABLED)
        self.log("开始自动运行...")
        self.status_var.set("运行中...")
    
    def run_loop(self):
        """运行循环"""
        batch_count = 0
        
        try:
            while self.app.running:
                status = self.app.check_ai_response()
                
                if status == 'all_done':
                    self.log("检测到【全部完成】，任务结束！")
                    self.app.export_content()
                    self.app.running = False
                    break
                
                elif status == 'batch_done':
                    batch_count += 1
                    self.log(f"第 {batch_count} 批次完成")
                    time.sleep(self.app.delay_after_response)
                    self.app.send_continue()
                    time.sleep(5)
                
                elif status == 'generating':
                    self.status_var.set(f"AI生成中... 批次: {batch_count}")
                
                time.sleep(self.app.check_interval)
        
        finally:
            self.app.running = False
            self.root.after(0, self.on_run_finished)
    
    def on_run_finished(self):
        """运行结束回调"""
        self.start_btn.config(state=tk.NORMAL)
        self.log("程序结束")
        self.status_var.set("就绪")
    
    def stop_run(self):
        """停止运行"""
        self.app.running = False
        self.log("用户手动停止")
    
    def show(self):
        """显示界面"""
        self.root.mainloop()

# ==================== 辅助函数 ====================
def print_banner():
    print("""
╔══════════════════════════════════════════════════╗
║       AI 分批次任务自动接续工具 v2.0              ║
╠══════════════════════════════════════════════════╣
║  支持：豆包、Kimi、ChatGPT、Claude 等所有网页版AI  ║
║  新增：配置文件、多平台预设、日志、GUI、多语言OCR   ║
╚══════════════════════════════════════════════════╝
    """)

def print_help():
    print("""
使用方法:
  python ai_auto_continue.py [选项]

选项:
  --gui, -g      启动图形界面模式
  --cli, -c      启动命令行模式 (默认)
  --help, -h     显示帮助信息
  --preset NAME  加载指定预设后直接运行 (仅CLI模式)

示例:
  python ai_auto_continue.py              # 命令行模式
  python ai_auto_continue.py --gui        # 图形界面模式
  python ai_auto_continue.py --preset 豆包 # 加载豆包预设运行
    """)

# ==================== 主入口 ====================
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='AI分批次任务自动接续工具')
    parser.add_argument('--gui', '-g', action='store_true', help='启动图形界面模式')
    parser.add_argument('--cli', '-c', action='store_true', help='启动命令行模式')
    parser.add_argument('--preset', type=str, help='加载指定预设')
    args = parser.parse_args()
    
    print_banner()
    
    if args.gui:
        print("🖥️  启动图形界面模式...\n")
        app = AIAutoContinue(use_gui=True)
        gui = AIAutoContinueGUI(app)
        gui.show()
    else:
        print("⌨️  命令行模式\n")
        print("\n⚠️  使用前请确保：")
        print("1. 已安装所有依赖包")
        print("2. AI网页已打开并准备好")
        print("3. 先给AI发送规则：分批次输出，每批结束标记【批次完成】，全部结束标记【全部完成】")
        print("\n💡 提示: 使用 --gui 参数可启动图形界面模式\n")
        
        app = AIAutoContinue()
        
        # 如果指定了预设，尝试加载
        if args.preset:
            preset = app.config_manager.load_preset(args.preset)
            if preset and 'positions' in preset:
                app.positions = preset['positions']
                print(f"✅ 已加载预设: {args.preset}")
                print(f"\n按回车键开始自动运行，按【{app.stop_key.upper()}】随时停止")
                input()
            else:
                print(f"❌ 预设 '{args.preset}' 不存在，将进入位置设置流程\n")
                app.setup_positions()
        else:
            print("\n按回车键开始...")
            input()
            app.setup_positions()
        
        app.run()

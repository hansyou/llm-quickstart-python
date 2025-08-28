#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置对话框模块
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
# 使用相对导入
from ..client.ai_client import AIClient


class ConfigDialog:
    """配置对话框"""
    
    def __init__(self, parent, config):
        self.config = config
        self.result = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("AI 配置")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        
        # 居中显示
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """创建配置界面组件"""
        main_frame = ttk.Frame(self.dialog, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 标题
        title_label = ttk.Label(main_frame, text="AI 模型配置", font=('Microsoft YaHei', 12, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky=tk.W)
        
        # API 配置 - 使用更大的间距
        ttk.Label(main_frame, text="API Base URL:", font=('Microsoft YaHei', 9)).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.api_base_var = tk.StringVar(value=self.config.config["api_base"])
        api_base_entry = ttk.Entry(main_frame, textvariable=self.api_base_var, width=55, font=('Microsoft YaHei', 9))
        api_base_entry.grid(row=1, column=1, pady=8, padx=(10, 0))
        
        ttk.Label(main_frame, text="API Key:", font=('Microsoft YaHei', 9)).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.api_key_var = tk.StringVar(value=self.config.config["api_key"])
        api_key_entry = ttk.Entry(main_frame, textvariable=self.api_key_var, width=55, show="*", font=('Microsoft YaHei', 9))
        api_key_entry.grid(row=2, column=1, pady=8, padx=(10, 0))
        
        ttk.Label(main_frame, text="Model:", font=('Microsoft YaHei', 9)).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.model_var = tk.StringVar(value=self.config.config["model"])
        model_entry = ttk.Entry(main_frame, textvariable=self.model_var, width=55, font=('Microsoft YaHei', 9))
        model_entry.grid(row=3, column=1, pady=8, padx=(10, 0))
        
        ttk.Label(main_frame, text="Max Tokens:", font=('Microsoft YaHei', 9)).grid(row=4, column=0, sticky=tk.W, pady=8)
        self.max_tokens_var = tk.StringVar(value=str(self.config.config["max_tokens"]))
        max_tokens_entry = ttk.Entry(main_frame, textvariable=self.max_tokens_var, width=55, font=('Microsoft YaHei', 9))
        max_tokens_entry.grid(row=4, column=1, pady=8, padx=(10, 0))
        
        ttk.Label(main_frame, text="Temperature:", font=('Microsoft YaHei', 9)).grid(row=5, column=0, sticky=tk.W, pady=8)
        self.temperature_var = tk.StringVar(value=str(self.config.config["temperature"]))
        temperature_entry = ttk.Entry(main_frame, textvariable=self.temperature_var, width=55, font=('Microsoft YaHei', 9))
        temperature_entry.grid(row=5, column=1, pady=8, padx=(10, 0))
        
        # 说明文字
        help_text = """提示：
• API Base URL: OpenAI 兼容 API 的端点地址
• API Key: 您的 API 访问密钥
• Model: 要使用的模型名称
• Max Tokens: 每次请求的最大 token 数量
• Temperature: 生成文本的随机性 (0-2)"""
        
        help_label = ttk.Label(main_frame, text=help_text, font=('Microsoft YaHei', 8), foreground="gray")
        help_label.grid(row=6, column=0, columnspan=2, pady=(15, 20), sticky=tk.W)
        
        # 按钮 - 使用更大的间距
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="保存配置", command=self.save_config, width=12).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="测试连接", command=self.test_connection, width=12).pack(side=tk.LEFT, padx=8)
        ttk.Button(button_frame, text="取消", command=self.cancel, width=12).pack(side=tk.LEFT, padx=8)
        
        # 设置列权重使输入框可以扩展
        main_frame.columnconfigure(1, weight=1)
    
    def save_config(self):
        """保存配置"""
        try:
            self.config.config.update({
                "api_base": self.api_base_var.get().strip(),
                "api_key": self.api_key_var.get().strip(),
                "model": self.model_var.get().strip(),
                "max_tokens": int(self.max_tokens_var.get()),
                "temperature": float(self.temperature_var.get())
            })
            self.config.save_config()
            self.result = True
            self.dialog.destroy()
        except ValueError as e:
            messagebox.showerror("错误", f"配置值格式错误：{e}")
    
    def cancel(self):
        """取消配置"""
        self.dialog.destroy()
    
    def test_connection(self):
        """测试连接"""
        # 暂时保存当前配置用于测试
        temp_config = self.config.config.copy()
        try:
            self.config.config.update({
                "api_base": self.api_base_var.get().strip(),
                "api_key": self.api_key_var.get().strip(),
                "model": self.model_var.get().strip(),
                "max_tokens": int(self.max_tokens_var.get()),
                "temperature": float(self.temperature_var.get())
            })
            
            client = AIClient(self.config)
            test_messages = [{"role": "user", "content": "Hello"}]
            
            def test_callback(success, response):
                if success:
                    messagebox.showinfo("成功", "API 连接测试成功！")
                else:
                    messagebox.showerror("失败", f"API 连接测试失败：{response}")
            
            # 在新线程中测试
            thread = threading.Thread(target=lambda: client.chat(test_messages, test_callback))
            thread.daemon = True
            thread.start()
            
        except ValueError as e:
            messagebox.showerror("错误", f"配置值格式错误：{e}")
            self.config.config = temp_config  # 恢复原配置
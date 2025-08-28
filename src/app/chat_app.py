#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天应用主模块
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import threading
from datetime import datetime

# 使用相对导入
from ..config.config import AIConfig
from ..conversation.manager import ConversationManager
from ..client.ai_client import AIClient
import os


class ChatApp:
    """AI 聊天应用主类"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI 大模型快速测试工具")
        self.root.geometry("1280x800")
        self.root.resizable(False, False)  # 禁止缩放
        # self.root.iconbitmap(os.path.join("icon","favicon.ico"))
        
        # 初始化组件
        self.config = AIConfig()
        self.conversation_manager = ConversationManager()
        self.ai_client = AIClient(self.config)
        
        self.create_widgets()
        self.load_conversations()
        
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部配置区域 - 优化布局
        config_frame = ttk.LabelFrame(self.root, text="API 配置", padding="10")
        config_frame.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        # 第一行：主要配置
        ttk.Label(config_frame, text="API Base URL:", font=('Microsoft YaHei', 9)).grid(row=0, column=0, sticky=tk.W, pady=3)
        self.api_base_var = tk.StringVar(value=self.config.config["api_base"])
        ttk.Entry(config_frame, textvariable=self.api_base_var, width=50, font=('Microsoft YaHei', 9)).grid(row=0, column=1, pady=3, padx=(5, 15))
        
        ttk.Label(config_frame, text="API Key:", font=('Microsoft YaHei', 9)).grid(row=0, column=2, sticky=tk.W, pady=3)
        self.api_key_var = tk.StringVar(value=self.config.config["api_key"])
        ttk.Entry(config_frame, textvariable=self.api_key_var, width=35, show="*", font=('Microsoft YaHei', 9)).grid(row=0, column=3, pady=3, padx=(5, 15))
        
        ttk.Label(config_frame, text="Model:", font=('Microsoft YaHei', 9)).grid(row=0, column=4, sticky=tk.W, pady=3)
        self.model_var = tk.StringVar(value=self.config.config["model"])
        ttk.Entry(config_frame, textvariable=self.model_var, width=20, font=('Microsoft YaHei', 9)).grid(row=0, column=5, pady=3, padx=(5, 15))
        
        # 第二行：参数配置和按钮
        ttk.Label(config_frame, text="Max Tokens:", font=('Microsoft YaHei', 9)).grid(row=1, column=0, sticky=tk.W, pady=3)
        self.max_tokens_var = tk.StringVar(value=str(self.config.config["max_tokens"]))
        ttk.Entry(config_frame, textvariable=self.max_tokens_var, width=8, font=('Microsoft YaHei', 9)).grid(row=1, column=1, pady=3, padx=(5, 15), sticky=tk.W)
        
        ttk.Label(config_frame, text="Temperature:", font=('Microsoft YaHei', 9)).grid(row=1, column=2, sticky=tk.W, pady=3)
        self.temperature_var = tk.StringVar(value=str(self.config.config["temperature"]))
        ttk.Entry(config_frame, textvariable=self.temperature_var, width=8, font=('Microsoft YaHei', 9)).grid(row=1, column=3, pady=3, padx=(5, 15), sticky=tk.W)
        
        # 配置按钮
        ttk.Button(config_frame, text="保存配置", command=self.save_config, width=10).grid(row=1, column=4, padx=(20, 5))
        ttk.Button(config_frame, text="测试连接", command=self.test_connection, width=10).grid(row=1, column=5, padx=5)
        
        # 配置提示（不起眼的位置）
        help_label = ttk.Label(config_frame, text="💡 配置完成后点击保存", foreground="gray", font=('Microsoft YaHei', 8))
        help_label.grid(row=1, column=6, sticky=tk.E, padx=(10, 0))
        
        # 主面板
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 左侧面板 - 会话列表
        left_frame = ttk.Frame(main_paned, width=250)
        main_paned.add(left_frame, weight=1)
        
        # 会话管理按钮
        session_button_frame = ttk.Frame(left_frame)
        session_button_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(session_button_frame, text="新建会话", command=self.new_conversation).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(session_button_frame, text="删除会话", command=self.delete_conversation).pack(side=tk.LEFT)
        
        # 会话列表
        ttk.Label(left_frame, text="会话列表：").pack(anchor=tk.W)
        
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        self.conversation_listbox = tk.Listbox(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.conversation_listbox.yview)
        self.conversation_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.conversation_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.conversation_listbox.bind('<<ListboxSelect>>', self.on_conversation_select)
        
        # 右侧面板 - 对话区域
        right_frame = ttk.Frame(main_paned)
        main_paned.add(right_frame, weight=3)
        
        # 工具栏
        toolbar = ttk.Frame(right_frame)
        toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(toolbar, text="清空对话", command=self.clear_current_conversation).pack(side=tk.LEFT)
        
        # 对话显示区域
        self.chat_display = scrolledtext.ScrolledText(
            right_frame,
            state=tk.DISABLED,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 10)
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        # 输入区域
        input_frame = ttk.Frame(right_frame)
        input_frame.pack(fill=tk.X)
        
        self.message_entry = scrolledtext.ScrolledText(input_frame, height=6, wrap=tk.WORD, font=('Microsoft YaHei', 10))
        self.message_entry.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(0, 5))
        
        send_button = ttk.Button(input_frame, text="发送", command=self.send_message)
        send_button.pack(side=tk.RIGHT)
        
        # 绑定快捷键
        self.message_entry.bind('<Control-Return>', lambda e: self.send_message())
        
        # 状态栏
        self.status_label = ttk.Label(right_frame, text="💡 提示：Ctrl+Enter 发送消息")
        self.status_label.pack(fill=tk.X, pady=(5, 0))
    
    def load_conversations(self):
        """加载会话列表"""
        self.conversation_listbox.delete(0, tk.END)
        for conv_id, conv_data in self.conversation_manager.conversations.items():
            title = conv_data.get("title", "未命名对话")
            self.conversation_listbox.insert(tk.END, title)
            # 存储 ID 到 listbox 的映射
            if not hasattr(self, 'conv_id_map'):
                self.conv_id_map = {}
            self.conv_id_map[self.conversation_listbox.size() - 1] = conv_id
    
    def new_conversation(self):
        """创建新对话"""
        title = simpledialog.askstring("新建会话", "请输入会话标题：")
        if title:
            conv_id = self.conversation_manager.create_conversation(title.strip())
            self.load_conversations()
            # 选中新创建的会话
            self.select_conversation_by_id(conv_id)
            self.status_label.config(text=f"✅ 已创建新会话：{title}")
    
    def delete_conversation(self):
        """删除选中的会话"""
        selection = self.conversation_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要删除的会话")
            return
        
        index = selection[0]
        conv_id = self.conv_id_map.get(index)
        conv_title = self.conversation_listbox.get(index)
        
        if messagebox.askyesno("确认删除", f"确定要删除会话 '{conv_title}' 吗？"):
            self.conversation_manager.delete_conversation(conv_id)
            self.load_conversations()
            self.chat_display.config(state=tk.NORMAL)
            self.chat_display.delete(1.0, tk.END)
            self.chat_display.config(state=tk.DISABLED)
            self.conversation_manager.current_conversation_id = None
            self.status_label.config(text=f"🗑️ 已删除会话：{conv_title}")
    
    def on_conversation_select(self, event):
        """选择会话时的处理"""
        selection = self.conversation_listbox.curselection()
        if selection:
            index = selection[0]
            conv_id = self.conv_id_map.get(index)
            self.conversation_manager.current_conversation_id = conv_id
            self.load_conversation_messages(conv_id)
            conv_title = self.conversation_listbox.get(index)
            self.status_label.config(text=f"📝 当前会话：{conv_title}")
    
    def select_conversation_by_id(self, conv_id):
        """根据 ID 选中会话"""
        for index, mapped_id in self.conv_id_map.items():
            if mapped_id == conv_id:
                self.conversation_listbox.selection_clear(0, tk.END)
                self.conversation_listbox.selection_set(index)
                self.conversation_listbox.see(index)
                self.conversation_manager.current_conversation_id = conv_id
                self.load_conversation_messages(conv_id)
                break
    
    def load_conversation_messages(self, conv_id):
        """加载会话消息"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete(1.0, tk.END)
        
        messages = self.conversation_manager.get_conversation_messages(conv_id)
        for message in messages:
            role = message["role"]
            content = message["content"]
            timestamp = message.get("timestamp", "")
            
            if role == "user":
                self.chat_display.insert(tk.END, f"👤 用户 ({timestamp[:19]}):\n", "user_header")
                self.chat_display.insert(tk.END, f"{content}\n\n", "user_message")
            else:
                self.chat_display.insert(tk.END, f"🤖 助手 ({timestamp[:19]}):\n", "ai_header")
                self.chat_display.insert(tk.END, f"{content}\n\n", "ai_message")
        
        # 配置文本样式
        self.chat_display.tag_config("user_header", foreground="blue", font=('Microsoft YaHei', 10, 'bold'))
        self.chat_display.tag_config("ai_header", foreground="green", font=('Microsoft YaHei', 10, 'bold'))
        self.chat_display.tag_config("user_message", font=('Microsoft YaHei', 10))
        self.chat_display.tag_config("ai_message", font=('Microsoft YaHei', 10))
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """发送消息"""
        # 如果没有选择会话，则保存配置并创建新会话
        if not self.conversation_manager.current_conversation_id:
            # 先保存当前配置
            try:
                self.save_config()
            except ValueError as e:
                messagebox.showerror("错误", f"配置值格式错误，无法创建会话：{e}")
                return
            
            # 使用当前模型名称作为会话标题
            model_name = self.model_var.get().strip()
            title = f"{model_name} 对话" if model_name else "新对话"
            
            # 创建新会话
            conv_id = self.conversation_manager.create_conversation(title)
            self.conversation_manager.current_conversation_id = conv_id
            self.load_conversations()
            self.select_conversation_by_id(conv_id)
            self.status_label.config(text=f"✅ 已创建新会话：{title}")
        
        message = self.message_entry.get(1.0, tk.END).strip()
        if not message:
            return
        
        # 清空输入框
        self.message_entry.delete(1.0, tk.END)
        
        # 添加用户消息
        conv_id = self.conversation_manager.current_conversation_id
        self.conversation_manager.add_message(conv_id, "user", message)
        
        # 显示用户消息
        self.add_message_to_display("user", message)
        
        # 准备 AI 请求
        messages = []
        for msg in self.conversation_manager.get_conversation_messages(conv_id):
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        # 显示正在思考
        self.status_label.config(text="🤔 AI 正在思考中...")
        
        # 在新线程中发送请求
        def ai_request():
            def callback(success, response):
                self.root.after(0, lambda: self.handle_ai_response(success, response, conv_id))
            
            self.ai_client.chat(messages, callback)
        
        thread = threading.Thread(target=ai_request)
        thread.daemon = True
        thread.start()
    
    def handle_ai_response(self, success, response, conv_id):
        """处理 AI 响应"""
        if success:
            self.conversation_manager.add_message(conv_id, "assistant", response)
            self.add_message_to_display("assistant", response)
            self.status_label.config(text="✅ 消息发送成功")
        else:
            self.add_message_to_display("system", f"❌ 错误：{response}")
            self.status_label.config(text="❌ 消息发送失败")
    
    def add_message_to_display(self, role, content):
        """添加消息到显示区域"""
        self.chat_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if role == "user":
            self.chat_display.insert(tk.END, f"👤 用户 ({timestamp}):\n", "user_header")
            self.chat_display.insert(tk.END, f"{content}\n\n", "user_message")
        elif role == "assistant":
            self.chat_display.insert(tk.END, f"🤖 助手 ({timestamp}):\n", "ai_header")
            self.chat_display.insert(tk.END, f"{content}\n\n", "ai_message")
        else:  # system
            self.chat_display.insert(tk.END, f"⚠️ 系统 ({timestamp}):\n", "system_header")
            self.chat_display.insert(tk.END, f"{content}\n\n", "system_message")
        
        # 配置样式
        self.chat_display.tag_config("system_header", foreground="red", font=('Microsoft YaHei', 10, 'bold'))
        self.chat_display.tag_config("system_message", foreground="red", font=('Microsoft YaHei', 10))
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def clear_current_conversation(self):
        """清空当前对话"""
        if not self.conversation_manager.current_conversation_id:
            messagebox.showwarning("警告", "请先选择一个会话")
            return
        
        if messagebox.askyesno("确认", "确定要清空当前对话的所有消息吗？"):
            conv_id = self.conversation_manager.current_conversation_id
            self.conversation_manager.conversations[conv_id]["messages"] = []
            self.conversation_manager.save_conversations()
            self.load_conversation_messages(conv_id)
            self.status_label.config(text="🧹 已清空当前对话")
    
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
            self.ai_client = AIClient(self.config)  # 重新创建客户端
            self.status_label.config(text="✅ 配置已保存")
        except ValueError as e:
            messagebox.showerror("错误", f"配置值格式错误：{e}")
    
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
    
    def run(self):
        """运行应用"""
        self.root.mainloop()
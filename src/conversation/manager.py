#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话管理模块
"""

import json
import os
from datetime import datetime
from typing import Dict, List


class ConversationManager:
    """对话管理类"""
    
    def __init__(self):
        # 创建 config 目录
        self.config_dir = "config"
        os.makedirs(self.config_dir, exist_ok=True)
        self.data_file = os.path.join(self.config_dir, "chat_data.json")
        self.conversations = self.load_conversations()
        self.current_conversation_id = None
    
    def load_conversations(self) -> Dict:
        """加载对话数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载对话数据失败：{e}")
        return {}
    
    def save_conversations(self):
        """保存对话数据"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.conversations, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存对话数据失败：{e}")
    
    def create_conversation(self, title: str) -> str:
        """创建新对话"""
        conversation_id = str(datetime.now().timestamp())
        self.conversations[conversation_id] = {
            "title": title,
            "created_at": datetime.now().isoformat(),
            "messages": []
        }
        self.save_conversations()
        return conversation_id
    
    def delete_conversation(self, conversation_id: str):
        """删除对话"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            self.save_conversations()
    
    def add_message(self, conversation_id: str, role: str, content: str):
        """添加消息到对话"""
        if conversation_id in self.conversations:
            self.conversations[conversation_id]["messages"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
            self.save_conversations()
    
    def get_conversation_messages(self, conversation_id: str) -> List[Dict]:
        """获取对话消息"""
        if conversation_id in self.conversations:
            return self.conversations[conversation_id]["messages"]
        return []
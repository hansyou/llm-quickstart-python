#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 配置管理模块
"""

import json
import os
from typing import Dict


class AIConfig:
    """AI 配置管理类"""
    
    def __init__(self):
        # 创建 config 目录
        self.config_dir = "config"
        os.makedirs(self.config_dir, exist_ok=True)
        self.config_file = os.path.join(self.config_dir, "ai_config.json")
        self.default_config = {
            "api_base": "https://api.deepseek.com",
            "api_key": "",
            "model": "deepseek-chat",
            "max_tokens": 2000,
            "temperature": 0.7
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return {**self.default_config, **json.load(f)}
            except Exception as e:
                print(f"加载配置失败：{e}")
        return self.default_config.copy()
    
    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置失败：{e}")
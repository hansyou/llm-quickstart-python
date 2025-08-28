#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 客户端模块
"""

import requests
from typing import Dict, List, Optional


class AIClient:
    """AI 客户端类"""
    
    def __init__(self, config):
        self.config = config
    
    def chat(self, messages: List[Dict], callback=None) -> Optional[str]:
        """发送聊天请求"""
        try:
            headers = {
                "Authorization": f"Bearer {self.config.config['api_key']}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.config.config["model"],
                "messages": messages,
                "max_tokens": self.config.config["max_tokens"],
                "temperature": self.config.config["temperature"]
            }
            
            response = requests.post(
                f"{self.config.config['api_base']}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if callback:
                    callback(True, result["choices"][0]["message"]["content"])
                return result["choices"][0]["message"]["content"]
            else:
                error_msg = f"API 请求失败：{response.status_code} - {response.text}"
                if callback:
                    callback(False, error_msg)
                return None
                
        except Exception as e:
            error_msg = f"请求异常：{str(e)}"
            if callback:
                callback(False, error_msg)
            return None
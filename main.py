#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 大模型对话应用
支持 OpenAI 兼容 API 接入，提供会话管理和对话功能
"""

from src.app.chat_app import ChatApp


def main():
    """主函数"""
    app = ChatApp()
    app.run()


if __name__ == "__main__":
    main()
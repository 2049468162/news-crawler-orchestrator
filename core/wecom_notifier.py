#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
企业微信通知模块
WeChat Work Notifier Module

负责将新爬取的文章推送到企业微信
"""

import requests
import json
import time
from typing import Dict, Any, Optional
from core.log_manager import get_log_manager
from core.config_manager import get_config_manager


class WeComNotifier:
    """
    企业微信通知器
    
    通过Webhook推送新文章到企业微信群
    """
    
    def __init__(self):
        """初始化企业微信通知器"""
        self.log_manager = get_log_manager()
        self.config_manager = get_config_manager()
        

        self.webhook_url = self._get_webhook_url()
        

        self.enabled = self._is_enabled()
        
        if self.enabled and self.webhook_url:
            self.log_manager.info(
                "企业微信通知器初始化成功",
                "total",
                "企业微信"
            )
        elif self.enabled and not self.webhook_url:
            self.log_manager.warn(
                "企业微信通知已启用，但未配置Webhook地址",
                "total",
                "企业微信"
            )
        else:
            self.log_manager.info(
                "企业微信通知已禁用",
                "total",
                "企业微信"
            )
    
    def _get_webhook_url(self) -> Optional[str]:
        """
        获取Webhook地址
        
        Returns:
            Webhook地址
        """
        config = self.config_manager.load_config()
        return config.get("wecom_webhook_url", "")
    
    def _is_enabled(self) -> bool:
        """
        检查是否启用企业微信推送
        
        Returns:
            是否启用
        """
        config = self.config_manager.load_config()
        return config.get("wecom_enabled", False)
    
    def send_article(self, task_name: str, title: str, url: str) -> bool:
        """
        推送文章到企业微信
        
        Args:
            task_name: 任务名称（新闻源）
            title: 文章标题
            url: 文章链接
            
        Returns:
            是否推送成功
        """

        if not self.enabled:
            return False
        

        if not self.webhook_url:
            self.log_manager.warn(
                "未配置企业微信Webhook地址，无法推送",
                task_name,
                "企业微信"
            )
            return False
        
        try:

            content = self._build_message(task_name, title, url)
            

            response = requests.post(
                self.webhook_url,
                json=content,
                timeout=10
            )
            

            if response.status_code == 200:
                result = response.json()
                if result.get("errcode") == 0:
                    self.log_manager.info(
                        f"推送成功：{title[:30]}...",
                        task_name,
                        "企业微信"
                    )
                    return True
                else:
                    error_msg = result.get("errmsg", "未知错误")
                    self.log_manager.error(
                        f"推送失败：{error_msg}",
                        task_name,
                        "企业微信"
                    )
                    return False
            else:
                self.log_manager.error(
                    f"推送失败，HTTP状态码：{response.status_code}",
                    task_name,
                    "企业微信"
                )
                return False
                
        except requests.exceptions.Timeout:
            self.log_manager.error(
                "推送超时",
                task_name,
                "企业微信"
            )
            return False
            
        except requests.exceptions.RequestException as e:
            self.log_manager.error(
                f"推送异常：{e}",
                task_name,
                "企业微信"
            )
            return False
            
        except Exception as e:
            self.log_manager.error(
                f"推送失败：{e}",
                task_name,
                "企业微信",
                exc_info=True
            )
            return False
    
    def _build_message(self, task_name: str, title: str, url: str) -> Dict[str, Any]:
        """
        构建企业微信消息
        
        Args:
            task_name: 任务名称
            title: 文章标题
            url: 文章链接
            
        Returns:
            消息字典
        """

        content = f"""**📰 新文章推送**
        
**来源：**{task_name}
**标题：**{title}
**链接：**[点击查看]({url})
**时间：**{time.strftime('%Y-%m-%d %H:%M:%S')}"""
        
        return {
            "msgtype": "markdown",
            "markdown": {
                "content": content
            }
        }
    
    def send_text(self, task_name: str, text: str) -> bool:
        """
        发送纯文本消息
        
        Args:
            task_name: 任务名称
            text: 文本内容
            
        Returns:
            是否发送成功
        """
        if not self.enabled or not self.webhook_url:
            return False
        
        try:
            content = {
                "msgtype": "text",
                "text": {
                    "content": f"[{task_name}] {text}"
                }
            }
            
            response = requests.post(
                self.webhook_url,
                json=content,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("errcode") == 0
            
            return False
            
        except Exception as e:
            self.log_manager.error(
                f"发送文本消息失败：{e}",
                task_name,
                "企业微信"
            )
            return False
    
    def test_connection(self) -> tuple[bool, str]:
        """
        测试企业微信连接
        
        Returns:
            (是否成功, 消息)
        """
        if not self.webhook_url:
            return False, "未配置Webhook地址"
        
        try:
            content = {
                "msgtype": "text",
                "text": {
                    "content": "企业微信推送测试 - 连接正常"
                }
            }
            
            response = requests.post(
                self.webhook_url,
                json=content,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("errcode") == 0:
                    return True, "连接测试成功"
                else:
                    return False, f"连接失败：{result.get('errmsg', '未知错误')}"
            else:
                return False, f"HTTP错误：{response.status_code}"
                
        except Exception as e:
            return False, f"连接异常：{e}"



_notifier_instance: Optional[WeComNotifier] = None


def get_wecom_notifier() -> WeComNotifier:
    """
    获取企业微信通知器单例
    
    Returns:
        WeComNotifier实例
    """
    global _notifier_instance
    if _notifier_instance is None:
        _notifier_instance = WeComNotifier()
    return _notifier_instance

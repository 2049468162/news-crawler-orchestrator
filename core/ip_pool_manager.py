#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
IP池管理模块
IP Pool Manager Module

负责IP池的加载、分配、切换和管理
支持IP地址和API两种方式
"""

import requests
import threading
from typing import List, Optional, Dict
import random
from core.log_manager import get_log_manager


class IPPoolManager:
    """
    IP池管理器类
    
    功能：
    1. 从配置加载IP池
    2. 为爬虫任务分配IP
    3. 处理IP切换请求
    4. 检测IP有效性
    5. 支持本地IP兜底
    """
    
    def __init__(self, ip_list: List[str], max_switch: int = 3):
        """
        初始化IP池管理器
        
        Args:
            ip_list: IP地址列表（可包含API地址）
            max_switch: 最大切换次数
        """
        self.ip_list = ip_list
        self.max_switch = max_switch
        self._lock = threading.Lock()
        self._ip_usage = {}
        self._task_ip_map = {}
        self._task_switch_count = {}
        self.log_manager = get_log_manager()
        

        self._parse_ip_pool()
    
    def _parse_ip_pool(self):
        """解析IP池，区分IP地址和API地址"""
        self.parsed_ips = []
        self.api_urls = []
        
        for item in self.ip_list:
            item = item.strip()
            if not item:
                continue
            

            if item.startswith('http://') or item.startswith('https://'):
                self.api_urls.append(item)
            else:
                self.parsed_ips.append(item)
        

        if self.api_urls:
            self._fetch_ips_from_api()
        

        if self.parsed_ips:
            self.log_manager.info(
                f"IP池初始化完成，共 {len(self.parsed_ips)} 个IP地址",
                "total",
                "IP池管理"
            )
        else:
            self.log_manager.warn(
                "IP池为空，将使用本地/服务器IP",
                "total",
                "IP池管理"
            )
    
    def _fetch_ips_from_api(self):
        """从API获取IP地址"""
        for api_url in self.api_urls:
            try:
                response = requests.get(api_url, timeout=10)
                if response.status_code == 200:



                    content = response.text.strip()
                    

                    try:
                        import json
                        data = json.loads(content)

                        if isinstance(data, dict):
                            ip = data.get('ip') or data.get('data') or data.get('proxy')
                        elif isinstance(data, list):
                            ip = data[0] if data else None
                        else:
                            ip = None
                        
                        if ip:
                            self.parsed_ips.append(ip)
                            self.log_manager.info(
                                f"从API获取IP成功：{ip}",
                                "total",
                                "IP池管理"
                            )
                    except json.JSONDecodeError:

                        if self._is_valid_ip_format(content):
                            self.parsed_ips.append(content)
                            self.log_manager.info(
                                f"从API获取IP成功：{content}",
                                "total",
                                "IP池管理"
                            )
                
            except Exception as e:
                self.log_manager.error(
                    f"从API获取IP失败：{api_url}，错误：{e}",
                    "total",
                    "IP池管理"
                )
    
    def _is_valid_ip_format(self, ip: str) -> bool:
        """
        检查IP格式是否有效
        
        Args:
            ip: IP地址字符串
            
        Returns:
            是否有效
        """

        parts = ip.split('.')
        if len(parts) != 4:
            return False
        
        try:
            for part in parts:
                num = int(part)
                if num < 0 or num > 255:
                    return False
            return True
        except ValueError:
            return False
    
    def allocate_ip(self, task_name: str, strategy: str = "sequential") -> str:
        """
        为任务分配IP
        
        Args:
            task_name: 任务名称
            strategy: 分配策略（sequential顺序/random随机）
            
        Returns:
            分配的IP地址
        """
        with self._lock:

            if not self.parsed_ips:
                self._task_ip_map[task_name] = "本地IP"
                self._task_switch_count[task_name] = 0
                return "本地IP"
            

            if strategy == "random":
                ip = random.choice(self.parsed_ips)
            else:

                if not self._ip_usage:
                    ip = self.parsed_ips[0]
                else:
                    ip = min(self.parsed_ips, 
                            key=lambda x: self._ip_usage.get(x, 0))
            

            self._task_ip_map[task_name] = ip
            self._ip_usage[ip] = self._ip_usage.get(ip, 0) + 1
            self._task_switch_count[task_name] = 0
            
            return ip
    
    def switch_ip(self, task_name: str) -> Optional[str]:
        """
        为任务切换IP
        
        Args:
            task_name: 任务名称
            
        Returns:
            新的IP地址，如果无法切换则返回None
        """
        with self._lock:

            current_count = self._task_switch_count.get(task_name, 0)
            if current_count >= self.max_switch:
                self.log_manager.error(
                    f"任务 {task_name} 已达到最大IP切换次数（{self.max_switch}次）",
                    task_name,
                    "IP切换"
                )
                return None
            

            if not self.parsed_ips:
                self.log_manager.warn(
                    f"任务 {task_name} 无法切换IP：IP池为空",
                    task_name,
                    "IP切换"
                )
                return None
            

            current_ip = self._task_ip_map.get(task_name, "本地IP")
            

            available_ips = [ip for ip in self.parsed_ips if ip != current_ip]
            
            if not available_ips:

                self.log_manager.warn(
                    f"任务 {task_name} 无法切换IP：IP池中只有一个IP",
                    task_name,
                    "IP切换"
                )
                return None
            

            new_ip = min(available_ips, 
                        key=lambda x: self._ip_usage.get(x, 0))
            

            self._task_ip_map[task_name] = new_ip
            self._ip_usage[new_ip] = self._ip_usage.get(new_ip, 0) + 1
            self._task_switch_count[task_name] = current_count + 1
            

            self.log_manager.log_ip_switch(
                task_name,
                current_ip,
                new_ip,
                "任务异常",
                self._task_switch_count[task_name]
            )
            
            return new_ip
    
    def get_current_ip(self, task_name: str) -> str:
        """
        获取任务当前使用的IP
        
        Args:
            task_name: 任务名称
            
        Returns:
            当前IP地址
        """
        with self._lock:
            return self._task_ip_map.get(task_name, "本地IP")
    
    def get_switch_count(self, task_name: str) -> int:
        """
        获取任务的IP切换次数
        
        Args:
            task_name: 任务名称
            
        Returns:
            切换次数
        """
        with self._lock:
            return self._task_switch_count.get(task_name, 0)
    
    def can_switch(self, task_name: str) -> bool:
        """
        检查任务是否还能切换IP
        
        Args:
            task_name: 任务名称
            
        Returns:
            是否还能切换
        """
        with self._lock:
            current_count = self._task_switch_count.get(task_name, 0)
            return current_count < self.max_switch and len(self.parsed_ips) > 1
    
    def release_ip(self, task_name: str):
        """
        释放任务占用的IP
        
        Args:
            task_name: 任务名称
        """
        with self._lock:
            if task_name in self._task_ip_map:
                ip = self._task_ip_map[task_name]
                if ip in self._ip_usage:
                    self._ip_usage[ip] = max(0, self._ip_usage[ip] - 1)
                del self._task_ip_map[task_name]
            
            if task_name in self._task_switch_count:
                del self._task_switch_count[task_name]
    
    def get_pool_status(self) -> Dict:
        """
        获取IP池状态
        
        Returns:
            状态字典
        """
        with self._lock:
            return {
                "total_ips": len(self.parsed_ips),
                "api_urls": len(self.api_urls),
                "active_tasks": len(self._task_ip_map),
                "ip_usage": self._ip_usage.copy(),
                "task_ip_map": self._task_ip_map.copy(),
                "task_switch_count": self._task_switch_count.copy()
            }

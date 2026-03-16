#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
配置管理模块
Configuration Manager Module

负责共享配置文件的读写、初始化和校验
为GUI和CLI提供统一的配置管理接口
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
import threading


class ConfigManager:
    """
    配置管理器类
    
    功能：
    1. 加载和保存共享配置文件
    2. 初始化默认配置
    3. 校验配置参数有效性
    4. 提供线程安全的配置读写
    """
    

    CONFIG_DIR = "config"
    CONFIG_FILE = "shared_config.json"
    CONFIG_PATH = os.path.join(CONFIG_DIR, CONFIG_FILE)
    

    DEFAULT_CONFIG = {
        "task_interval": 500,
        "selected_tasks": [
            "川观新闻",
            "新华社新闻",
            "财新新闻",
            "上观新闻",
            "时刻新闻",
            "封面新闻",
            "顶端新闻",
            "海报新闻",
            "湖北新闻",
            "九派新闻",
            "百度时评"
        ],
        "ip_pool_list": [],
        "max_ip_switch": 3,
        "last_run_status": "stopped",
        "last_run_time": "",
        "task_loop_interval": 60,
        "wecom_enabled": False,
        "wecom_webhook_url": ""
    }
    

    ALL_TASKS = [
        "川观新闻",
        "新华社新闻",
        "财新新闻",
        "上观新闻",
        "时刻新闻",
        "封面新闻",
        "顶端新闻",
        "海报新闻",
        "湖北新闻",
        "九派新闻",
        "百度时评"
    ]
    

    MIN_INTERVAL = 100
    MAX_INTERVAL = 86400000
    
    def __init__(self):
        """初始化配置管理器"""
        self._config: Dict[str, Any] = {}
        self._lock = threading.RLock()
        self._ensure_config_dir()
        self.load_config()
    
    def _ensure_config_dir(self):
        """确保配置目录存在"""
        Path(self.CONFIG_DIR).mkdir(parents=True, exist_ok=True)
    
    def load_config(self) -> Dict[str, Any]:
        """
        加载配置文件
        
        Returns:
            配置字典
        """
        with self._lock:
            if not os.path.exists(self.CONFIG_PATH):

                self._config = self.DEFAULT_CONFIG.copy()
                self.save_config()
                return self._config
            
            try:
                with open(self.CONFIG_PATH, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
                

                if not self._validate_config(self._config):

                    self._config = self.DEFAULT_CONFIG.copy()
                    self.save_config()
                
                return self._config
                
            except (json.JSONDecodeError, IOError) as e:

                print(f"警告：配置文件损坏，已恢复为默认配置。错误：{e}")
                self._config = self.DEFAULT_CONFIG.copy()
                self.save_config()
                return self._config
    
    def save_config(self) -> bool:
        """
        保存配置到文件
        
        Returns:
            是否保存成功
        """
        with self._lock:
            try:
                with open(self.CONFIG_PATH, 'w', encoding='utf-8') as f:
                    json.dump(self._config, f, ensure_ascii=False, indent=2)
                return True
            except IOError as e:
                print(f"错误：保存配置文件失败。错误：{e}")
                return False
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置项键名
            default: 默认值
            
        Returns:
            配置项值
        """
        with self._lock:
            return self._config.get(key, default)
    
    def set_config(self, key: str, value: Any, save: bool = True) -> bool:
        """
        设置配置项
        
        Args:
            key: 配置项键名
            value: 配置项值
            save: 是否立即保存到文件
            
        Returns:
            是否设置成功
        """
        with self._lock:
            self._config[key] = value
            if save:
                return self.save_config()
            return True
    
    def get_all_config(self) -> Dict[str, Any]:
        """
        获取所有配置
        
        Returns:
            配置字典的副本
        """
        with self._lock:
            return self._config.copy()
    
    def update_config(self, config_dict: Dict[str, Any], save: bool = True) -> bool:
        """
        批量更新配置
        
        Args:
            config_dict: 配置字典
            save: 是否立即保存到文件
            
        Returns:
            是否更新成功
        """
        with self._lock:
            self._config.update(config_dict)
            if save:
                return self.save_config()
            return True
    
    def _validate_config(self, config: Dict[str, Any]) -> bool:
        """
        校验配置有效性
        
        Args:
            config: 配置字典
            
        Returns:
            是否有效
        """

        required_keys = ["task_interval", "selected_tasks", "ip_pool_list", 
                        "max_ip_switch", "last_run_status", "last_run_time"]
        
        for key in required_keys:
            if key not in config:
                return False
        

        if not isinstance(config["task_interval"], (int, float)):
            return False
        if not isinstance(config["selected_tasks"], list):
            return False
        if not isinstance(config["ip_pool_list"], list):
            return False
        
        return True
    
    def validate_interval(self, interval: int) -> tuple[bool, str]:
        """
        校验运行间隔是否有效
        
        Args:
            interval: 运行间隔（毫秒）
            
        Returns:
            (是否有效, 错误信息)
        """
        if not isinstance(interval, (int, float)):
            return False, "运行间隔必须是数字"
        
        if interval < self.MIN_INTERVAL:
            return False, f"运行间隔不能小于 {self.MIN_INTERVAL} 毫秒"
        
        if interval > self.MAX_INTERVAL:
            return False, f"运行间隔不能大于 {self.MAX_INTERVAL} 毫秒"
        
        return True, ""
    
    def validate_tasks(self, tasks: List[str]) -> tuple[bool, str]:
        """
        校验任务列表是否有效
        
        Args:
            tasks: 任务名称列表
            
        Returns:
            (是否有效, 错误信息)
        """
        if not tasks:
            return False, "任务列表不能为空"
        
        if not isinstance(tasks, list):
            return False, "任务列表必须是列表类型"
        
        invalid_tasks = []
        for task in tasks:
            if task not in self.ALL_TASKS:
                invalid_tasks.append(task)
        
        if invalid_tasks:
            return False, f"包含无效任务：{', '.join(invalid_tasks)}"
        
        return True, ""
        
        return True
    
    def get_task_interval(self) -> int:
        """获取任务启动间隔（毫秒）"""
        return self.get_config("task_interval", 500)
    
    def set_task_interval(self, interval: int) -> bool:
        """设置任务启动间隔（毫秒）"""
        if not self.validate_interval(interval):
            return False
        return self.set_config("task_interval", interval)
    
    def get_selected_tasks(self) -> List[str]:
        """获取已勾选的任务列表"""
        return self.get_config("selected_tasks", [])
    
    def set_selected_tasks(self, tasks: List[str]) -> bool:
        """设置已勾选的任务列表"""
        if not self.validate_tasks(tasks):
            return False
        return self.set_config("selected_tasks", tasks)
    
    def get_ip_pool(self) -> List[str]:
        """获取IP池列表"""
        return self.get_config("ip_pool_list", [])
    
    def set_ip_pool(self, ip_list: List[str]) -> bool:
        """设置IP池列表"""
        return self.set_config("ip_pool_list", ip_list)
    
    def get_max_ip_switch(self) -> int:
        """获取最大IP切换次数"""
        return self.get_config("max_ip_switch", 3)
    
    def get_last_run_status(self) -> str:
        """获取上次运行状态"""
        return self.get_config("last_run_status", "stopped")
    
    def set_last_run_status(self, status: str) -> bool:
        """设置上次运行状态"""
        return self.set_config("last_run_status", status)
    
    def get_last_run_time(self) -> str:
        """获取上次运行时间"""
        return self.get_config("last_run_time", "")
    
    def set_last_run_time(self, time_str: str) -> bool:
        """设置上次运行时间"""
        return self.set_config("last_run_time", time_str)
    
    def reset_to_default(self) -> bool:
        """
        重置为默认配置
        
        Returns:
            是否重置成功
        """
        with self._lock:
            self._config = self.DEFAULT_CONFIG.copy()
            return self.save_config()



_config_manager_instance: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """
    获取配置管理器单例
    
    Returns:
        配置管理器实例
    """
    global _config_manager_instance
    if _config_manager_instance is None:
        _config_manager_instance = ConfigManager()
    return _config_manager_instance

'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""配置管理器模块"""
import json
import os
from typing import Any, Optional


class ConfigManager:
    """配置管理器，负责加载和管理系统配置参数"""
    
    DEFAULT_CONFIG = {
        "api_base_url": "https://hbrbapi.hubeidaily.net",
        "api_endpoint": "/amc/client/listContentByColumn",
        "column_id": "1481",
        "request_interval": 0.5,
        "cycle_interval": 60,
        "output_file": "donghu_comments.json",
        "hash_file": "article_hashes.json",
        "log_level": "INFO"
    }
    
    def __init__(self, config_path: str = "config.json"):
        """
        初始化配置管理器
        
        参数:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self.load_config()
    
    def load_config(self) -> dict:
        """
        加载配置文件，如果不存在则创建默认配置
        
        返回:
            配置字典
        """
        if not os.path.exists(self.config_path):

            self._create_default_config()
            return self.DEFAULT_CONFIG.copy()
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)

                merged_config = self.DEFAULT_CONFIG.copy()
                merged_config.update(config)
                return merged_config
        except (json.JSONDecodeError, IOError) as e:
            print(f"警告：配置文件加载失败 ({e})，使用默认配置")
            return self.DEFAULT_CONFIG.copy()
    
    def _create_default_config(self):
        """创建默认配置文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.DEFAULT_CONFIG, f, ensure_ascii=False, indent=2)
            print(f"已创建默认配置文件: {self.config_path}")
        except IOError as e:
            print(f"警告：无法创建配置文件 ({e})")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项的值
        
        参数:
            key: 配置项键名
            default: 默认值
            
        返回:
            配置项的值，如果不存在则返回默认值
        """
        return self.config.get(key, default)

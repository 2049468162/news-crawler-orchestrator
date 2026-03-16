'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""配置管理器模块"""
import json
import os
from typing import Dict, Any


class ConfigManager:
    """配置管理器：加载、验证和提供配置参数访问"""
    
    def __init__(self, config_path: str):
        """
        从指定路径加载配置文件
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            return config
        except json.JSONDecodeError as e:
            raise ValueError(f"配置文件JSON格式无效: {e}")
    
    def get_api_url(self) -> str:
        """返回API端点URL"""
        return self.config.get('api_url', 'https://cbgcapi.scol.com.cn/getOtherChannels')
    
    def get_headers(self) -> Dict[str, str]:
        """返回HTTP请求头字典"""
        return self.config.get('headers', {})
    
    def get_form_data(self) -> Dict[str, Any]:
        """返回表单数据参数"""
        return self.config.get('form_data', {})
    
    def get_polling_interval(self) -> float:
        """返回轮询间隔（秒），默认0.5"""
        return self.config.get('polling_interval', 0.5)
    
    def get_output_file(self) -> str:
        """返回输出JSON文件路径"""
        return self.config.get('output_file', 'articles.json')
    
    def get_log_level(self) -> str:
        """返回日志级别，默认INFO"""
        return self.config.get('log_level', 'INFO')

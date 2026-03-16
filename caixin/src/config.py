'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
配置管理模块

负责加载和管理系统配置参数。
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class Config:
    """配置数据类"""

    api_base_url: str = "https://mappv5.caixin.com"
    channel_id: int = 6
    channel_name: str = "政经"
    page_size: int = 20
    page_num: int = 1
    

    storage_path: str = "data/articles.json"
    

    crawl_interval: float = 300
    

    log_level: str = "INFO"
    log_file: str = "logs/crawler.log"
    

    retry_times: int = 3
    retry_delay: int = 5
    

    timeout: int = 30
    

    max_consecutive_failures: int = 5
    
    def to_dict(self):
        """转换为字典"""
        return {
            'api_base_url': self.api_base_url,
            'channel_id': self.channel_id,
            'channel_name': self.channel_name,
            'page_size': self.page_size,
            'page_num': self.page_num,
            'storage_path': self.storage_path,
            'crawl_interval': self.crawl_interval,
            'log_level': self.log_level,
            'log_file': self.log_file,
            'retry_times': self.retry_times,
            'retry_delay': self.retry_delay,
            'timeout': self.timeout,
            'max_consecutive_failures': self.max_consecutive_failures
        }


def load_config(config_path: str = "config.json") -> Config:
    """
    加载配置文件
    
    参数:
        config_path: 配置文件路径
        
    返回:
        Config: 配置对象
        
    说明:
        - 如果配置文件不存在，使用默认配置
        - 如果配置参数无效，使用默认值并记录警告
    """
    config = Config()
    
    config_file = Path(config_path)
    

    if not config_file.exists():
        logger.warning(f"配置文件 {config_path} 不存在，使用默认配置")
        return config
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        

        config.api_base_url = _validate_string(
            config_data.get('api_base_url', config.api_base_url),
            'api_base_url',
            config.api_base_url
        )
        
        config.channel_id = _validate_positive_int(
            config_data.get('channel_id', config.channel_id),
            'channel_id',
            config.channel_id
        )
        
        config.channel_name = _validate_string(
            config_data.get('channel_name', config.channel_name),
            'channel_name',
            config.channel_name
        )
        
        config.page_size = _validate_positive_int(
            config_data.get('page_size', config.page_size),
            'page_size',
            config.page_size
        )
        
        config.page_num = _validate_positive_int(
            config_data.get('page_num', config.page_num),
            'page_num',
            config.page_num
        )
        
        config.storage_path = _validate_string(
            config_data.get('storage_path', config.storage_path),
            'storage_path',
            config.storage_path
        )
        
        config.crawl_interval = _validate_positive_number(
            config_data.get('crawl_interval', config.crawl_interval),
            'crawl_interval',
            config.crawl_interval
        )
        
        config.log_level = _validate_log_level(
            config_data.get('log_level', config.log_level),
            config.log_level
        )
        
        config.log_file = _validate_string(
            config_data.get('log_file', config.log_file),
            'log_file',
            config.log_file
        )
        
        config.retry_times = _validate_positive_int(
            config_data.get('retry_times', config.retry_times),
            'retry_times',
            config.retry_times
        )
        
        config.retry_delay = _validate_positive_int(
            config_data.get('retry_delay', config.retry_delay),
            'retry_delay',
            config.retry_delay
        )
        
        config.timeout = _validate_positive_int(
            config_data.get('timeout', config.timeout),
            'timeout',
            config.timeout
        )
        
        config.max_consecutive_failures = _validate_positive_int(
            config_data.get('max_consecutive_failures', config.max_consecutive_failures),
            'max_consecutive_failures',
            config.max_consecutive_failures
        )
        
        logger.info(f"成功加载配置文件: {config_path}")
        
    except json.JSONDecodeError as e:
        logger.error(f"配置文件 {config_path} JSON解析失败: {e}，使用默认配置")
    except Exception as e:
        logger.error(f"加载配置文件 {config_path} 时发生错误: {e}，使用默认配置")
    
    return config


def _validate_string(value, param_name: str, default: str) -> str:
    """验证字符串参数"""
    if not isinstance(value, str) or not value.strip():
        logger.warning(f"配置参数 {param_name} 无效: {value}，使用默认值: {default}")
        return default
    return value


def _validate_positive_int(value, param_name: str, default: int) -> int:
    """验证正整数参数"""
    try:
        int_value = int(value)
        if int_value <= 0:
            raise ValueError("必须是正整数")
        return int_value
    except (ValueError, TypeError) as e:
        logger.warning(f"配置参数 {param_name} 无效: {value}，使用默认值: {default}")
        return default


def _validate_positive_number(value, param_name: str, default: float) -> float:
    """验证正数参数（支持浮点数）"""
    try:
        float_value = float(value)
        if float_value <= 0:
            raise ValueError("必须是正数")
        return float_value
    except (ValueError, TypeError) as e:
        logger.warning(f"配置参数 {param_name} 无效: {value}，使用默认值: {default}")
        return default


def _validate_log_level(value, default: str) -> str:
    """验证日志级别参数"""
    valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    if not isinstance(value, str) or value.upper() not in valid_levels:
        logger.warning(f"配置参数 log_level 无效: {value}，使用默认值: {default}")
        return default
    return value.upper()


def setup_logging(config: Config):
    """
    设置日志配置
    
    参数:
        config: 配置对象
    """

    log_file_path = Path(config.log_file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)
    

    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    

    log_level = getattr(logging, config.log_level, logging.INFO)
    

    logging.basicConfig(
        level=log_level,
        format=log_format,
        datefmt=date_format,
        handlers=[

            logging.StreamHandler(),

            logging.FileHandler(config.log_file, encoding='utf-8')
        ]
    )
    
    logger.info(f"日志系统已初始化，级别: {config.log_level}，文件: {config.log_file}")

'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""日志记录器模块"""
import logging
import sys
from datetime import datetime


class ChineseLogger:
    """中文日志记录器，提供统一的中文日志输出接口"""
    
    def __init__(self, name: str = "东湖评论爬虫", level: str = "INFO"):
        """
        初始化日志记录器
        
        参数:
            name: 日志记录器名称
            level: 日志级别（DEBUG, INFO, WARNING, ERROR）
        """
        self.name = name
        self.logger = logging.getLogger(name)
        

        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR
        }
        self.logger.setLevel(level_map.get(level, logging.INFO))
        

        if not self.logger.handlers:

            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            

            formatter = logging.Formatter(
                '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            

            self.logger.addHandler(console_handler)
    
    def info(self, message: str):
        """
        输出信息级别日志
        
        参数:
            message: 日志消息
        """
        self.logger.info(message)
    
    def debug(self, message: str):
        """
        输出调试级别日志
        
        参数:
            message: 日志消息
        """
        self.logger.debug(message)
    
    def warning(self, message: str):
        """
        输出警告级别日志
        
        参数:
            message: 日志消息
        """
        self.logger.warning(message)
    
    def error(self, message: str, exc_info: bool = False):
        """
        输出错误级别日志
        
        参数:
            message: 日志消息
            exc_info: 是否包含异常堆栈信息
        """
        self.logger.error(message, exc_info=exc_info)

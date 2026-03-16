'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
日志记录器模块 - 输出中文运行日志
"""
import logging
import sys
from datetime import datetime


class CrawlerLogger:
    """爬虫日志记录器"""
    
    def __init__(self, name: str = "海报时评爬虫"):
        """
        初始化日志记录器
        
        参数:
            name: 日志记录器名称
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        

        if not self.logger.handlers:

            formatter = logging.Formatter(
                '[%(asctime)s] [海报时评] [%(levelname)s] %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            

            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
            

            file_handler = logging.FileHandler(
                'crawler.log',
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str) -> None:
        """输出信息级别日志"""
        self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """输出警告级别日志"""
        self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """输出错误级别日志"""
        self.logger.error(message)
    
    def debug(self, message: str) -> None:
        """输出调试级别日志"""
        self.logger.debug(message)

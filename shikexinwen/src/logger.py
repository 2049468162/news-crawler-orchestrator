'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
日志记录器模块

提供统一的中文日志输出功能
"""

from datetime import datetime


class Logger:
    """日志记录器类，提供不同级别的中文日志输出"""
    
    @staticmethod
    def info(message: str) -> None:
        """
        输出信息日志
        
        参数:
            message: 日志消息
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [信息] {message}")
    
    @staticmethod
    def success(message: str) -> None:
        """
        输出成功日志
        
        参数:
            message: 日志消息
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [成功] {message}")
    
    @staticmethod
    def warning(message: str) -> None:
        """
        输出警告日志
        
        参数:
            message: 日志消息
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [警告] {message}")
    
    @staticmethod
    def error(message: str) -> None:
        """
        输出错误日志
        
        参数:
            message: 日志消息
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [错误] {message}")

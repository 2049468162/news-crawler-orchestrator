'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
中文日志记录器模块

提供ChineseLogger类用于输出带时间戳的中文日志信息。
所有输出使用UTF-8编码，确保中文字符正确显示。
"""

import sys
from datetime import datetime
from typing import Optional


class ChineseLogger:
    """
    中文日志记录器
    
    提供静态方法用于输出不同级别的日志信息。
    所有日志都包含时间戳，格式为 YYYY-MM-DD HH:MM:SS。
    输出使用UTF-8编码，确保中文字符正确显示。
    """
    
    @staticmethod
    def _get_timestamp() -> str:
        """
        获取当前时间戳字符串
        
        Returns:
            格式化的时间戳字符串，格式为 YYYY-MM-DD HH:MM:SS
        """
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def _print_utf8(message: str) -> None:
        """
        使用UTF-8编码输出消息
        
        Args:
            message: 要输出的消息
        """

        try:
            print(message, flush=True)
        except UnicodeEncodeError:

            sys.stdout.buffer.write((message + '\n').encode('utf-8'))
            sys.stdout.buffer.flush()
    
    @staticmethod
    def info(message: str) -> None:
        """
        输出信息级别的日志
        
        格式: [时间戳] [INFO] 消息内容
        
        Args:
            message: 日志消息内容
        """
        timestamp = ChineseLogger._get_timestamp()
        log_message = f"[{timestamp}] [INFO] {message}"
        ChineseLogger._print_utf8(log_message)
    
    @staticmethod
    def error(message: str, exception: Optional[Exception] = None) -> None:
        """
        输出错误级别的日志
        
        格式: [时间戳] [ERROR] 消息内容
        如果提供了异常对象，会在下一行输出异常信息。
        
        Args:
            message: 日志消息内容
            exception: 可选的异常对象，如果提供会输出异常详情
        """
        timestamp = ChineseLogger._get_timestamp()
        log_message = f"[{timestamp}] [ERROR] {message}"
        
        if exception is not None:

            exception_info = f"{type(exception).__name__}: {str(exception)}"
            log_message += f"\n  异常详情: {exception_info}"
        
        ChineseLogger._print_utf8(log_message)
    
    @staticmethod
    def success(message: str) -> None:
        """
        输出成功级别的日志
        
        格式: [时间戳] [SUCCESS] 消息内容
        
        Args:
            message: 日志消息内容
        """
        timestamp = ChineseLogger._get_timestamp()
        log_message = f"[{timestamp}] [SUCCESS] {message}"
        ChineseLogger._print_utf8(log_message)

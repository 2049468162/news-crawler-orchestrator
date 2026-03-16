'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
速率限制器模块

提供RateLimiter类用于控制HTTP请求频率，确保每次请求间隔至少0.5秒。
"""

import time
from typing import Optional


class RateLimiter:
    """
    速率限制器，用于控制请求频率
    
    确保每次请求之间至少间隔指定的延迟时间（默认0.5秒）。
    第一次请求无需等待，后续请求会根据上次请求时间自动等待。
    
    Attributes:
        delay: 请求之间的最小间隔时间（秒）
        last_request_time: 上次请求的时间戳（Unix时间）
    """
    
    def __init__(self, delay_seconds: float = 0.5):
        """
        初始化速率限制器
        
        Args:
            delay_seconds: 请求之间的最小间隔时间（秒），默认0.5秒
        """
        self.delay = delay_seconds
        self.last_request_time: Optional[float] = None
    
    def wait_if_needed(self) -> None:
        """
        如果距离上次请求不足指定延迟时间，则等待
        
        第一次调用时（last_request_time为None）不会等待。
        后续调用会检查距离上次请求的时间，如果不足delay秒，则等待剩余时间。
        等待完成后，更新last_request_time为当前时间。
        """
        current_time = time.time()
        

        if self.last_request_time is None:
            self.last_request_time = current_time
            return
        

        elapsed = current_time - self.last_request_time
        

        if elapsed < self.delay:
            wait_time = self.delay - elapsed
            time.sleep(wait_time)
        

        self.last_request_time = time.time()

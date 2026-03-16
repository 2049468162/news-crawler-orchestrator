'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""请求限速器模块"""
import time


class RateLimiter:
    """请求限速器，控制API请求频率"""
    
    def __init__(self, interval: float):
        """
        初始化请求限速器
        
        参数:
            interval: 两次请求之间的最小间隔（秒）
        """
        self.interval = interval
        self.last_request_time = 0
    
    def wait(self):
        """
        等待直到可以发送下一次请求
        如果距离上次请求不足interval秒，则等待剩余时间
        """
        current_time = time.time()
        elapsed = current_time - self.last_request_time
        
        if elapsed < self.interval:
            wait_time = self.interval - elapsed
            time.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    def reset(self):
        """重置计时器，允许立即发送请求"""
        self.last_request_time = 0

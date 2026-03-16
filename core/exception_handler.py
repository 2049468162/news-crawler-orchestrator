#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
异常处理模块
Exception Handler Module

负责全局异常捕获、爬虫异常处理、IP切换触发、单任务容错
确保单任务异常不影响其他任务和主线程
"""

import traceback
from typing import Callable, Optional, Any
from enum import Enum
from core.log_manager import get_log_manager
from core.ip_pool_manager import IPPoolManager


class ExceptionLevel(Enum):
    """异常级别枚举"""
    FATAL = "FATAL"
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


class ExceptionType(Enum):
    """异常类型枚举"""
    NETWORK = "NETWORK"
    REQUEST = "REQUEST"
    PARSE = "PARSE"
    FILE_IO = "FILE_IO"
    CONFIG = "CONFIG"
    THREAD = "THREAD"
    UNKNOWN = "UNKNOWN"


class ExceptionHandler:
    """
    异常处理器类
    
    功能：
    1. 捕获和分类异常
    2. 根据异常类型决定处理策略
    3. 触发IP切换
    4. 记录异常日志
    5. 实现单任务容错
    """
    
    def __init__(self, ip_pool_manager: Optional[IPPoolManager] = None):
        """
        初始化异常处理器
        
        Args:
            ip_pool_manager: IP池管理器实例
        """
        self.ip_pool_manager = ip_pool_manager
        self.log_manager = get_log_manager()
        self._exception_callbacks = {}
    
    def classify_exception(self, exception: Exception) -> ExceptionType:
        """
        分类异常类型
        
        Args:
            exception: 异常对象
            
        Returns:
            异常类型
        """
        exception_name = type(exception).__name__
        

        if any(name in exception_name for name in 
               ['ConnectionError', 'Timeout', 'URLError', 'HTTPError']):
            return ExceptionType.NETWORK
        

        if any(name in exception_name for name in 
               ['RequestException', 'TooManyRedirects', 'InvalidURL']):
            return ExceptionType.REQUEST
        

        if any(name in exception_name for name in 
               ['JSONDecodeError', 'ParseError', 'ValueError', 'KeyError']):
            return ExceptionType.PARSE
        

        if any(name in exception_name for name in 
               ['IOError', 'FileNotFoundError', 'PermissionError']):
            return ExceptionType.FILE_IO
        

        if any(name in exception_name for name in 
               ['ConfigError', 'AttributeError']):
            return ExceptionType.CONFIG
        

        if any(name in exception_name for name in 
               ['ThreadError', 'RuntimeError']):
            return ExceptionType.THREAD
        

        return ExceptionType.UNKNOWN
    
    def get_exception_level(self, exception_type: ExceptionType) -> ExceptionLevel:
        """
        获取异常级别
        
        Args:
            exception_type: 异常类型
            
        Returns:
            异常级别
        """

        if exception_type in [ExceptionType.THREAD, ExceptionType.CONFIG]:
            return ExceptionLevel.FATAL
        

        if exception_type in [ExceptionType.NETWORK, ExceptionType.REQUEST, 
                             ExceptionType.FILE_IO]:
            return ExceptionLevel.ERROR
        

        if exception_type == ExceptionType.PARSE:
            return ExceptionLevel.WARNING
        

        return ExceptionLevel.ERROR
    
    def should_switch_ip(self, exception_type: ExceptionType) -> bool:
        """
        判断是否应该切换IP
        
        Args:
            exception_type: 异常类型
            
        Returns:
            是否应该切换IP
        """

        return exception_type in [ExceptionType.NETWORK, ExceptionType.REQUEST]
    
    def handle_exception(self, exception: Exception, task_name: str, 
                        context: str = "") -> bool:
        """
        处理异常
        
        Args:
            exception: 异常对象
            task_name: 任务名称
            context: 异常上下文
            
        Returns:
            是否应该重试任务
        """

        exception_type = self.classify_exception(exception)
        exception_level = self.get_exception_level(exception_type)
        

        self._log_exception(exception, task_name, exception_type, 
                           exception_level, context)
        

        if self.should_switch_ip(exception_type):
            return self._handle_ip_switch(task_name, exception)
        

        if exception_type == ExceptionType.PARSE:

            self.log_manager.warn(
                f"数据解析异常，将重试：{str(exception)}",
                task_name,
                "异常处理"
            )
            return True
        
        elif exception_type == ExceptionType.FILE_IO:

            self.log_manager.error(
                f"文件操作异常：{str(exception)}",
                task_name,
                "异常处理"
            )
            return False
        
        elif exception_level == ExceptionLevel.FATAL:

            self.log_manager.fatal(
                f"致命异常，停止任务：{str(exception)}",
                task_name,
                "异常处理",
                exc_info=True
            )
            return False
        

        return False
    
    def _handle_ip_switch(self, task_name: str, exception: Exception) -> bool:
        """
        处理IP切换
        
        Args:
            task_name: 任务名称
            exception: 异常对象
            
        Returns:
            是否应该重试任务
        """
        if not self.ip_pool_manager:
            self.log_manager.error(
                f"无法切换IP：IP池管理器未初始化",
                task_name,
                "IP切换"
            )
            return False
        

        if not self.ip_pool_manager.can_switch(task_name):
            switch_count = self.ip_pool_manager.get_switch_count(task_name)
            self.log_manager.fatal(
                f"已达到最大IP切换次数（{switch_count}次），停止任务",
                task_name,
                "IP切换"
            )
            return False
        

        new_ip = self.ip_pool_manager.switch_ip(task_name)
        
        if new_ip:
            self.log_manager.info(
                f"IP切换成功，新IP：{new_ip}，将重试任务",
                task_name,
                "IP切换"
            )
            return True
        else:
            self.log_manager.error(
                f"IP切换失败，停止任务",
                task_name,
                "IP切换"
            )
            return False
    
    def _log_exception(self, exception: Exception, task_name: str,
                      exception_type: ExceptionType, exception_level: ExceptionLevel,
                      context: str = ""):
        """
        记录异常日志
        
        Args:
            exception: 异常对象
            task_name: 任务名称
            exception_type: 异常类型
            exception_level: 异常级别
            context: 异常上下文
        """

        message = f"[{exception_type.value}] {type(exception).__name__}: {str(exception)}"
        if context:
            message = f"{context} - {message}"
        

        if exception_level == ExceptionLevel.FATAL:
            self.log_manager.fatal(message, task_name, "异常处理", exc_info=True)
        elif exception_level == ExceptionLevel.ERROR:
            self.log_manager.error(message, task_name, "异常处理", exc_info=True)
        elif exception_level == ExceptionLevel.WARNING:
            self.log_manager.warn(message, task_name, "异常处理")
        else:
            self.log_manager.info(message, task_name, "异常处理")
    
    def register_callback(self, exception_type: ExceptionType, 
                         callback: Callable[[Exception, str], Any]):
        """
        注册异常回调函数
        
        Args:
            exception_type: 异常类型
            callback: 回调函数
        """
        self._exception_callbacks[exception_type] = callback
    
    def safe_execute(self, func: Callable, task_name: str, 
                    *args, **kwargs) -> Optional[Any]:
        """
        安全执行函数，捕获并处理异常
        
        Args:
            func: 要执行的函数
            task_name: 任务名称
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数返回值，如果异常则返回None
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            self.handle_exception(e, task_name, f"执行函数 {func.__name__}")
            return None
    
    def with_retry(self, func: Callable, task_name: str, max_retries: int = 3,
                  *args, **kwargs) -> Optional[Any]:
        """
        带重试的函数执行
        
        Args:
            func: 要执行的函数
            task_name: 任务名称
            max_retries: 最大重试次数
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数返回值，如果失败则返回None
        """
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                should_retry = self.handle_exception(
                    e, task_name, 
                    f"执行函数 {func.__name__}（尝试 {attempt + 1}/{max_retries}）"
                )
                
                if not should_retry or attempt == max_retries - 1:
                    self.log_manager.error(
                        f"函数执行失败，已重试 {attempt + 1} 次",
                        task_name,
                        "重试机制"
                    )
                    return None
        
        return None


def create_exception_handler(ip_pool_manager: Optional[IPPoolManager] = None) -> ExceptionHandler:
    """
    创建异常处理器实例
    
    Args:
        ip_pool_manager: IP池管理器实例
        
    Returns:
        异常处理器实例
    """
    return ExceptionHandler(ip_pool_manager)

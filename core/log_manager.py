#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
日志管理模块
Log Manager Module

实现企业标准的日志记录功能
支持总日志和11个爬虫独立日志的输出、存储、滚动
"""

import logging
import os
from pathlib import Path
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from typing import Optional
import threading
from datetime import datetime


class LogManager:
    """
    日志管理器类
    
    功能：
    1. 创建总运行日志和11个爬虫独立日志
    2. 实现企业标准日志格式
    3. 支持日志滚动（按大小和时间）
    4. 线程安全的日志写入
    5. 多端输出（文件、控制台）
    """
    

    LOG_DIR = "log"
    

    TOTAL_LOG_FILE = "total_run.log"
    

    LOG_LEVELS = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARN": logging.WARNING,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "FATAL": logging.CRITICAL,
        "CRITICAL": logging.CRITICAL
    }
    

    LOG_FORMAT = "[%(asctime)s] | %(levelname)s | %(name)s | %(threadName)s | %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    

    MAX_BYTES = 100 * 1024 * 1024
    BACKUP_COUNT = 10
    

    CRAWLER_NAMES = [
        "川观新闻",
        "新华社新闻",
        "财新新闻",
        "上观新闻",
        "时刻新闻",
        "封面新闻",
        "顶端新闻",
        "海报新闻",
        "湖北新闻",
        "九派新闻",
        "百度时评"
    ]
    
    def __init__(self, log_level: str = "INFO", enable_console: bool = True):
        """
        初始化日志管理器
        
        Args:
            log_level: 日志级别
            enable_console: 是否启用控制台输出
        """
        self.log_level = self.LOG_LEVELS.get(log_level.upper(), logging.INFO)
        self.enable_console = enable_console
        self._lock = threading.Lock()
        self._loggers = {}
        

        self._ensure_log_dir()
        

        self._create_total_logger()
        

        self._create_crawler_loggers()
    
    def _ensure_log_dir(self):
        """确保日志目录存在"""
        Path(self.LOG_DIR).mkdir(parents=True, exist_ok=True)
    
    def _create_formatter(self) -> logging.Formatter:
        """
        创建日志格式化器
        
        Returns:
            日志格式化器
        """
        return logging.Formatter(self.LOG_FORMAT, self.DATE_FORMAT)
    
    def _create_file_handler(self, log_file: str) -> RotatingFileHandler:
        """
        创建文件处理器（支持日志滚动）
        
        Args:
            log_file: 日志文件名
            
        Returns:
            文件处理器
        """
        log_path = os.path.join(self.LOG_DIR, log_file)
        handler = RotatingFileHandler(
            log_path,
            maxBytes=self.MAX_BYTES,
            backupCount=self.BACKUP_COUNT,
            encoding='utf-8'
        )
        handler.setFormatter(self._create_formatter())
        handler.setLevel(self.log_level)
        return handler
    
    def _create_console_handler(self) -> logging.StreamHandler:
        """
        创建控制台处理器
        
        Returns:
            控制台处理器
        """
        handler = logging.StreamHandler()
        handler.setFormatter(self._create_formatter())
        handler.setLevel(self.log_level)
        return handler
    
    def _create_logger(self, name: str, log_file: str) -> logging.Logger:
        """
        创建日志记录器
        
        Args:
            name: 日志记录器名称
            log_file: 日志文件名
            
        Returns:
            日志记录器
        """
        logger = logging.getLogger(name)
        logger.setLevel(self.log_level)
        logger.propagate = False
        

        logger.handlers.clear()
        

        logger.addHandler(self._create_file_handler(log_file))
        

        if self.enable_console:
            logger.addHandler(self._create_console_handler())
        
        return logger
    
    def _create_total_logger(self):
        """创建总日志记录器"""
        self._loggers["total"] = self._create_logger("总日志", self.TOTAL_LOG_FILE)
    
    def _create_crawler_loggers(self):
        """创建11个爬虫独立日志记录器"""
        for crawler_name in self.CRAWLER_NAMES:
            log_file = f"{crawler_name}.log"
            self._loggers[crawler_name] = self._create_logger(crawler_name, log_file)
    
    def get_logger(self, name: str = "total") -> logging.Logger:
        """
        获取日志记录器
        
        Args:
            name: 日志记录器名称（"total"或爬虫名称）
            
        Returns:
            日志记录器
        """
        with self._lock:
            return self._loggers.get(name, self._loggers["total"])
    
    def log(self, level: str, message: str, logger_name: str = "total", 
            module: str = "", exc_info: bool = False):
        """
        记录日志
        
        Args:
            level: 日志级别
            message: 日志消息
            logger_name: 日志记录器名称
            module: 模块名称
            exc_info: 是否包含异常信息
        """
        logger = self.get_logger(logger_name)
        log_level = self.LOG_LEVELS.get(level.upper(), logging.INFO)
        

        if module:
            message = f"[{module}] {message}"
        
        logger.log(log_level, message, exc_info=exc_info)
    
    def debug(self, message: str, logger_name: str = "total", module: str = ""):
        """记录DEBUG级别日志"""
        self.log("DEBUG", message, logger_name, module)
    
    def info(self, message: str, logger_name: str = "total", module: str = ""):
        """记录INFO级别日志"""
        self.log("INFO", message, logger_name, module)
    
    def warn(self, message: str, logger_name: str = "total", module: str = ""):
        """记录WARN级别日志"""
        self.log("WARN", message, logger_name, module)
    
    def warning(self, message: str, logger_name: str = "total", module: str = ""):
        """记录WARNING级别日志"""
        self.log("WARNING", message, logger_name, module)
    
    def error(self, message: str, logger_name: str = "total", module: str = "", 
              exc_info: bool = False):
        """记录ERROR级别日志"""
        self.log("ERROR", message, logger_name, module, exc_info)
    
    def fatal(self, message: str, logger_name: str = "total", module: str = "", 
              exc_info: bool = False):
        """记录FATAL级别日志"""
        self.log("FATAL", message, logger_name, module, exc_info)
    
    def critical(self, message: str, logger_name: str = "total", module: str = "", 
                 exc_info: bool = False):
        """记录CRITICAL级别日志"""
        self.log("CRITICAL", message, logger_name, module, exc_info)
    
    def log_to_both(self, level: str, message: str, crawler_name: str, module: str = "", exc_info: bool = False):
        """
        同时记录到总日志和爬虫独立日志
        
        Args:
            level: 日志级别
            message: 日志消息
            crawler_name: 爬虫名称
            module: 模块名称
            exc_info: 是否包含异常信息
        """

        self.log(level, message, "total", module or crawler_name, exc_info)
        

        if crawler_name in self.CRAWLER_NAMES:
            self.log(level, message, crawler_name, module, exc_info)
    
    def log_task_start(self, crawler_name: str, ip: str = "本地IP"):
        """
        记录任务启动日志
        
        Args:
            crawler_name: 爬虫名称
            ip: 绑定的IP地址
        """
        message = f"任务启动成功，绑定IP：{ip}"
        self.log_to_both("INFO", message, crawler_name, "任务启动")
    
    def log_task_stop(self, crawler_name: str, reason: str = "正常停止"):
        """
        记录任务停止日志
        
        Args:
            crawler_name: 爬虫名称
            reason: 停止原因
        """
        message = f"任务已停止，原因：{reason}"
        self.log_to_both("INFO", message, crawler_name, "任务停止")
    
    def log_ip_switch(self, crawler_name: str, old_ip: str, new_ip: str, 
                      reason: str, switch_count: int):
        """
        记录IP切换日志
        
        Args:
            crawler_name: 爬虫名称
            old_ip: 原IP
            new_ip: 新IP
            reason: 切换原因
            switch_count: 切换次数
        """
        message = f"IP切换：{old_ip} -> {new_ip}，原因：{reason}，切换次数：{switch_count}/3"
        self.log_to_both("INFO", message, crawler_name, "IP切换")
    
    def log_exception(self, crawler_name: str, exception: Exception, 
                     context: str = ""):
        """
        记录异常日志
        
        Args:
            crawler_name: 爬虫名称
            exception: 异常对象
            context: 异常上下文
        """
        message = f"异常发生：{type(exception).__name__}: {str(exception)}"
        if context:
            message = f"{context} - {message}"
        self.log_to_both("ERROR", message, crawler_name, "异常处理", exc_info=True)
    
    def log_data_save(self, crawler_name: str, count: int):
        """
        记录数据保存日志
        
        Args:
            crawler_name: 爬虫名称
            count: 保存的数据条数
        """
        message = f"数据已保存，本次新增 {count} 条"
        self.log_to_both("INFO", message, crawler_name, "数据保存")
    
    def set_log_level(self, level: str):
        """
        设置日志级别
        
        Args:
            level: 日志级别
        """
        self.log_level = self.LOG_LEVELS.get(level.upper(), logging.INFO)
        

        with self._lock:
            for logger in self._loggers.values():
                logger.setLevel(self.log_level)
                for handler in logger.handlers:
                    handler.setLevel(self.log_level)



_log_manager_instance: Optional[LogManager] = None


def get_log_manager() -> LogManager:
    """
    获取日志管理器单例
    
    Returns:
        日志管理器实例
    """
    global _log_manager_instance
    if _log_manager_instance is None:
        _log_manager_instance = LogManager()
    return _log_manager_instance

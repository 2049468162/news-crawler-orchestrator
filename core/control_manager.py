#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
启停控制模块
Control Manager Module

实现任务的全局启停控制
为GUI和CLI提供统一的启停指令处理逻辑
确保任务启动/停止的一致性和安全性
"""

import time
import threading
from typing import Dict, Any, Optional, List, Callable
from enum import Enum
from core.config_manager import get_config_manager
from core.log_manager import get_log_manager
from core.task_scheduler import get_task_scheduler, TaskStatus
from core.exception_handler import ExceptionHandler


class ControlStatus(Enum):
    """控制状态枚举"""
    IDLE = "idle"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"


class ControlManager:
    """
    启停控制管理器
    
    单例模式，提供统一的启停控制接口
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化启停控制管理器"""
        if hasattr(self, '_initialized'):
            return
        
        self._initialized = True
        self.config_manager = get_config_manager()
        self.log_manager = get_log_manager()
        self.task_scheduler = get_task_scheduler()
        self.exception_handler = ExceptionHandler()
        

        from core.concurrent_executor import ExecutorFactory
        executor_factory = ExecutorFactory(self.exception_handler)
        self.task_scheduler.set_executor_factory(
            lambda task_name, stop_event: executor_factory.create_executor(
                task_name, stop_event
            )
        )
        

        self._status = ControlStatus.IDLE
        self._status_lock = threading.Lock()
        

        self._start_time: Optional[float] = None
        

        self._status_callbacks: List[Callable] = []
        

        self._monitor_thread: Optional[threading.Thread] = None
        self._monitor_stop_event = threading.Event()
        
        self.log_manager.debug(
            "启停控制管理器初始化完成",
            "total",
            "启停控制"
        )
    
    def get_status(self) -> ControlStatus:
        """
        获取当前控制状态
        
        Returns:
            控制状态
        """
        with self._status_lock:
            return self._status
    
    def _set_status(self, status: ControlStatus):
        """
        设置控制状态
        
        Args:
            status: 新状态
        """
        with self._status_lock:
            old_status = self._status
            self._status = status
            
            self.log_manager.debug(
                f"控制状态变更：{old_status.value} -> {status.value}",
                "total",
                "启停控制"
            )
            

            self._trigger_status_callbacks(status)
    
    def register_status_callback(self, callback: Callable):
        """
        注册状态变更回调
        
        Args:
            callback: 回调函数，接收ControlStatus参数
        """
        if callback not in self._status_callbacks:
            self._status_callbacks.append(callback)
            self.log_manager.debug(
                f"注册状态回调：{callback.__name__}",
                "total",
                "启停控制"
            )
    
    def _trigger_status_callbacks(self, status: ControlStatus):
        """
        触发状态回调
        
        Args:
            status: 当前状态
        """
        for callback in self._status_callbacks:
            try:
                callback(status)
            except Exception as e:
                self.log_manager.error(
                    f"状态回调执行失败：{callback.__name__}，错误：{e}",
                    "total",
                    "启停控制"
                )
    
    def validate_start(self) -> tuple[bool, str]:
        """
        启动前校验
        
        Returns:
            (是否通过, 错误信息)
        """
        try:

            if self._status != ControlStatus.IDLE:
                return False, f"当前状态为 {self._status.value}，无法启动"
            

            config = self.config_manager.load_config()
            

            interval = config.get("task_interval", 500)
            is_valid, msg = self.config_manager.validate_interval(interval)
            if not is_valid:
                return False, f"运行间隔无效：{msg}"
            

            selected_tasks = config.get("selected_tasks", [])
            is_valid, msg = self.config_manager.validate_tasks(selected_tasks)
            if not is_valid:
                return False, f"任务列表无效：{msg}"
            
            if not selected_tasks:
                return False, "未勾选任何任务，无法启动"
            

            import os
            log_dir = "log"
            if not os.path.exists(log_dir):
                try:
                    os.makedirs(log_dir, exist_ok=True)
                except Exception as e:
                    return False, f"无法创建日志目录：{e}"
            

            crawlers_dir = "crawlers"
            if not os.path.exists(crawlers_dir):
                return False, f"爬虫目录不存在：{crawlers_dir}"
            
            for task_name in selected_tasks:
                task_dir = os.path.join(crawlers_dir, task_name)
                if not os.path.exists(task_dir):
                    return False, f"爬虫子目录不存在：{task_dir}"
            

            return True, ""
            
        except Exception as e:
            self.log_manager.error(
                f"启动前校验异常：{e}",
                "total",
                "启停控制",
                exc_info=True
            )
            return False, f"校验异常：{e}"
    
    def start_control(self) -> tuple[bool, str]:
        """
        启动控制
        
        Returns:
            (是否成功, 消息)
        """
        try:

            is_valid, error_msg = self.validate_start()
            if not is_valid:
                self.log_manager.warn(
                    f"启动前校验失败：{error_msg}",
                    "total",
                    "启停控制"
                )
                return False, error_msg
            

            self._set_status(ControlStatus.STARTING)
            

            self._start_time = time.time()
            

            config = self.config_manager.load_config()
            selected_tasks = config.get("selected_tasks", [])
            interval = config.get("task_interval", 500)
            

            self.log_manager.info(
                f"开始启动任务，共 {len(selected_tasks)} 个任务，运行间隔 {interval} 毫秒",
                "total",
                "启停控制"
            )
            

            success = self.task_scheduler.start_tasks()
            
            if success:

                self._set_status(ControlStatus.RUNNING)
                

                self.config_manager.set_config("last_run_status", "running")
                self.config_manager.set_config(
                    "last_run_time",
                    time.strftime("%Y-%m-%d %H:%M:%S")
                )
                self.config_manager.save_config()
                
                self.log_manager.info(
                    "任务启动成功",
                    "total",
                    "启停控制"
                )
                

                self._start_status_monitor()
                
                return True, "任务启动成功"
            else:

                self._set_status(ControlStatus.IDLE)
                self._start_time = None
                
                error_msg = "任务启动失败"
                self.log_manager.error(
                    error_msg,
                    "total",
                    "启停控制"
                )
                
                return False, error_msg
                
        except Exception as e:

            self._set_status(ControlStatus.IDLE)
            self._start_time = None
            
            error_msg = f"启动控制异常：{e}"
            self.log_manager.error(
                error_msg,
                "total",
                "启停控制",
                exc_info=True
            )
            
            return False, error_msg
    
    def stop_control(self, wait: bool = True, timeout: float = 10.0) -> tuple[bool, str]:
        """
        停止控制
        
        Args:
            wait: 是否等待所有任务停止
            timeout: 等待超时时间（秒）
            
        Returns:
            (是否成功, 消息)
        """
        try:

            if self._status not in [ControlStatus.RUNNING, ControlStatus.STARTING]:
                return False, f"当前状态为 {self._status.value}，无法停止"
            

            if self._monitor_thread and self._monitor_thread.is_alive():
                self._monitor_stop_event.set()
                self._monitor_thread.join(timeout=1.0)
            

            self._set_status(ControlStatus.STOPPING)
            

            self.log_manager.info(
                "开始停止所有任务...",
                "total",
                "启停控制"
            )
            

            self.task_scheduler.stop_tasks(wait=wait, timeout=timeout)
            

            run_duration = 0
            if self._start_time:
                run_duration = time.time() - self._start_time
            

            all_status = self.task_scheduler.get_all_tasks_status()
            success_count = sum(
                1 for status in all_status.values()
                if status in [TaskStatus.COMPLETED, TaskStatus.STOPPED]
            )
            failed_count = sum(
                1 for status in all_status.values()
                if status == TaskStatus.FAILED
            )
            

            self._set_status(ControlStatus.STOPPED)
            

            self.config_manager.set_config("last_run_status", "stopped")
            self.config_manager.save_config()
            

            self.log_manager.info(
                f"所有任务已停止，运行时长：{run_duration:.2f}秒，"
                f"成功：{success_count}个，失败：{failed_count}个",
                "total",
                "启停控制"
            )
            

            self._set_status(ControlStatus.IDLE)
            self._start_time = None
            
            return True, "任务停止成功"
            
        except Exception as e:

            error_msg = f"停止控制异常：{e}"
            self.log_manager.error(
                error_msg,
                "total",
                "启停控制",
                exc_info=True
            )
            

            self._set_status(ControlStatus.IDLE)
            self._start_time = None
            
            return False, error_msg
    
    def get_run_duration(self) -> float:
        """
        获取运行时长（秒）
        
        Returns:
            运行时长
        """
        if self._start_time and self._status == ControlStatus.RUNNING:
            return time.time() - self._start_time
        return 0.0
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取运行统计信息
        
        Returns:
            统计信息字典
        """
        all_status = self.task_scheduler.get_all_tasks_status()
        
        return {
            "control_status": self._status.value,
            "run_duration": self.get_run_duration(),
            "start_time": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.localtime(self._start_time)
            ) if self._start_time else None,
            "total_tasks": len(all_status),
            "running_tasks": sum(
                1 for status in all_status.values()
                if status == TaskStatus.RUNNING
            ),
            "completed_tasks": sum(
                1 for status in all_status.values()
                if status == TaskStatus.COMPLETED
            ),
            "failed_tasks": sum(
                1 for status in all_status.values()
                if status == TaskStatus.FAILED
            ),
            "stopped_tasks": sum(
                1 for status in all_status.values()
                if status == TaskStatus.STOPPED
            )
        }
    
    def is_running(self) -> bool:
        """
        检查是否正在运行
        
        Returns:
            是否运行中
        """
        return self._status == ControlStatus.RUNNING
    
    def can_start(self) -> bool:
        """
        检查是否可以启动
        
        Returns:
            是否可以启动
        """
        return self._status == ControlStatus.IDLE
    
    def can_stop(self) -> bool:
        """
        检查是否可以停止
        
        Returns:
            是否可以停止
        """
        return self._status in [ControlStatus.RUNNING, ControlStatus.STARTING]
    
    def _start_status_monitor(self):
        """启动状态监控线程"""
        self._monitor_stop_event.clear()
        self._monitor_thread = threading.Thread(
            target=self._monitor_task_status,
            name="StatusMonitor",
            daemon=True
        )
        self._monitor_thread.start()
    
    def _monitor_task_status(self):
        """监控任务状态"""
        while not self._monitor_stop_event.is_set():
            time.sleep(2)
            

            if self._status != ControlStatus.RUNNING:
                break
            

            all_status = self.task_scheduler.get_all_tasks_status()
            
            if not all_status:
                continue
            

            running_count = sum(
                1 for status in all_status.values()
                if status == TaskStatus.RUNNING
            )
            

            if running_count == 0:
                self.log_manager.info(
                    "所有任务已完成或失败，自动停止",
                    "total",
                    "启停控制"
                )

                self.stop_control(wait=False)
                break



def get_control_manager() -> ControlManager:
    """
    获取启停控制管理器单例
    
    Returns:
        ControlManager实例
    """
    return ControlManager()

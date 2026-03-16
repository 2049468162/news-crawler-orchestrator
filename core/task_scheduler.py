#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
任务调度模块
Task Scheduler Module

负责任务的勾选过滤、运行间隔调度、执行单元管理
是连接界面层和执行层的桥梁
"""

import time
import threading
from typing import List, Dict, Callable, Optional
from enum import Enum
from core.config_manager import get_config_manager
from core.log_manager import get_log_manager


class TaskStatus(Enum):
    """任务状态枚举"""
    NOT_STARTED = "未启动"
    QUEUED = "排队中"
    STARTING = "启动中"
    RUNNING = "运行中"
    PAUSED = "已暂停"
    STOPPING = "停止中"
    STOPPED = "已停止"
    FAILED = "失败"
    COMPLETED = "完成"


class TaskInfo:
    """任务信息类"""
    
    def __init__(self, name: str):
        """
        初始化任务信息
        
        Args:
            name: 任务名称
        """
        self.name = name
        self.status = TaskStatus.NOT_STARTED
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.error_message: str = ""
        self.thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
    
    def get_runtime(self) -> float:
        """
        获取运行时长（秒）
        
        Returns:
            运行时长
        """
        if self.start_time is None:
            return 0.0
        
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time


class TaskScheduler:
    """
    任务调度器类
    
    功能：
    1. 管理任务列表和状态
    2. 按间隔启动任务
    3. 监控任务运行状态
    4. 处理任务启停指令
    5. 实现异常隔离
    """
    
    def __init__(self):
        """初始化任务调度器"""
        self.config_manager = get_config_manager()
        self.log_manager = get_log_manager()
        
        self._tasks: Dict[str, TaskInfo] = {}
        self._lock = threading.Lock()
        self._is_running = False
        self._executor_factory: Optional[Callable] = None
        self._status_callback: Optional[Callable] = None
    
    def set_executor_factory(self, factory: Callable):
        """
        设置执行器工厂函数
        
        Args:
            factory: 执行器工厂函数，接收任务名称，返回执行器实例
        """
        self._executor_factory = factory
    
    def set_status_callback(self, callback: Callable):
        """
        设置状态回调函数
        
        Args:
            callback: 状态回调函数，接收任务名称和状态
        """
        self._status_callback = callback
    
    def _notify_status_change(self, task_name: str, status: TaskStatus):
        """
        通知状态变化
        
        Args:
            task_name: 任务名称
            status: 新状态
        """
        if self._status_callback:
            try:
                self._status_callback(task_name, status)
            except Exception as e:
                self.log_manager.error(
                    f"状态回调函数执行失败：{e}",
                    "total",
                    "任务调度"
                )
    
    def start_tasks(self) -> bool:
        """
        启动所有勾选的任务
        
        Returns:
            是否启动成功
        """
        with self._lock:
            if self._is_running:
                self.log_manager.warn(
                    "任务已在运行中，无法重复启动",
                    "total",
                    "任务调度"
                )
                return False
            

            selected_tasks = self.config_manager.get_selected_tasks()
            
            if not selected_tasks:
                self.log_manager.warn(
                    "未勾选任何任务，无法启动",
                    "total",
                    "任务调度"
                )
                return False
            

            interval = self.config_manager.get_task_interval()
            

            self.log_manager.info(
                f"开始启动任务，共 {len(selected_tasks)} 个任务，间隔 {interval} 毫秒",
                "total",
                "任务调度"
            )
            

            for task_name in selected_tasks:
                self._tasks[task_name] = TaskInfo(task_name)
            

            self._is_running = True
            

            starter_thread = threading.Thread(
                target=self._start_tasks_with_interval,
                args=(selected_tasks, interval),
                name="TaskStarter",
                daemon=True
            )
            starter_thread.start()
            
            return True
    
    def _start_tasks_with_interval(self, tasks: List[str], interval_ms: int):
        """
        按间隔启动任务
        
        Args:
            tasks: 任务列表
            interval_ms: 间隔时间（毫秒）
        """
        interval_sec = interval_ms / 1000.0
        
        for i, task_name in enumerate(tasks):

            if not self._is_running:
                break
            

            if i > 0:
                time.sleep(interval_sec)
            

            self._start_single_task(task_name)
    
    def _start_single_task(self, task_name: str):
        """
        启动单个任务
        
        Args:
            task_name: 任务名称
        """
        task_info = self._tasks.get(task_name)
        if not task_info:
            return
        

        task_info.status = TaskStatus.STARTING
        self._notify_status_change(task_name, TaskStatus.STARTING)
        

        self.log_manager.info(
            f"正在启动任务：{task_name}",
            task_name,
            "任务调度"
        )
        

        if not self._executor_factory:
            self.log_manager.error(
                f"执行器工厂未设置，无法启动任务：{task_name}",
                task_name,
                "任务调度"
            )
            task_info.status = TaskStatus.FAILED
            task_info.error_message = "执行器工厂未设置"
            self._notify_status_change(task_name, TaskStatus.FAILED)
            return
        
        try:

            executor = self._executor_factory(task_name, task_info.stop_event)
            thread = threading.Thread(
                target=self._run_task,
                args=(task_name, executor),
                name=f"Task-{task_name}",
                daemon=True
            )
            
            task_info.thread = thread
            task_info.start_time = time.time()
            thread.start()
            

            task_info.status = TaskStatus.RUNNING
            self._notify_status_change(task_name, TaskStatus.RUNNING)
            
            self.log_manager.info(
                f"任务启动成功：{task_name}",
                task_name,
                "任务调度"
            )
            
        except Exception as e:
            self.log_manager.error(
                f"任务启动失败：{task_name}，错误：{e}",
                task_name,
                "任务调度",
                exc_info=True
            )
            task_info.status = TaskStatus.FAILED
            task_info.error_message = str(e)
            self._notify_status_change(task_name, TaskStatus.FAILED)
    
    def _run_task(self, task_name: str, executor):
        """
        运行任务（循环模式）
        
        Args:
            task_name: 任务名称
            executor: 执行器实例
        """
        task_info = self._tasks.get(task_name)
        if not task_info:
            return
        

        config = self.config_manager.load_config()
        loop_interval = config.get("task_loop_interval", 60)
        
        self.log_manager.info(
            f"任务进入循环模式，间隔：{loop_interval}秒",
            task_name,
            "任务调度"
        )
        

        while not task_info.stop_event.is_set():
            try:

                self.log_manager.info(
                    f"开始执行任务循环",
                    task_name,
                    "任务调度"
                )
                
                executor.run()
                
                self.log_manager.info(
                    f"任务循环执行完成，等待{loop_interval}秒后继续",
                    task_name,
                    "任务调度"
                )
                

                for _ in range(loop_interval):
                    if task_info.stop_event.is_set():
                        break
                    time.sleep(1)
                
            except Exception as e:

                self.log_manager.error(
                    f"任务执行异常：{e}，等待{loop_interval}秒后重试",
                    task_name,
                    "任务调度",
                    exc_info=True
                )
                

                for _ in range(loop_interval):
                    if task_info.stop_event.is_set():
                        break
                    time.sleep(1)
        

        task_info.status = TaskStatus.STOPPED
        task_info.end_time = time.time()
        self._notify_status_change(task_name, TaskStatus.STOPPED)
        
        self.log_manager.info(
            f"任务已停止：{task_name}，总运行时长：{task_info.get_runtime():.2f}秒",
            task_name,
            "任务调度"
        )
    
    def stop_tasks(self, wait: bool = True, timeout: float = 5.0):
        """
        停止所有任务
        
        Args:
            wait: 是否等待任务停止
            timeout: 等待超时时间（秒）
        """
        with self._lock:
            if not self._is_running:
                return
            
            self.log_manager.info(
                "正在停止所有任务...",
                "total",
                "任务调度"
            )
            

            self._is_running = False
            

            for task_name, task_info in self._tasks.items():
                if task_info.status == TaskStatus.RUNNING:
                    task_info.stop_event.set()
                    task_info.status = TaskStatus.STOPPING
                    self._notify_status_change(task_name, TaskStatus.STOPPING)
            

            if wait:
                for task_name, task_info in self._tasks.items():
                    if task_info.thread and task_info.thread.is_alive():
                        task_info.thread.join(timeout=timeout)
                        
                        if task_info.status == TaskStatus.STOPPING:
                            task_info.status = TaskStatus.STOPPED
                            task_info.end_time = time.time()
                            self._notify_status_change(task_name, TaskStatus.STOPPED)
            
            self.log_manager.info(
                "所有任务已停止",
                "total",
                "任务调度"
            )
    
    def get_task_status(self, task_name: str) -> Optional[TaskStatus]:
        """
        获取任务状态
        
        Args:
            task_name: 任务名称
            
        Returns:
            任务状态
        """
        task_info = self._tasks.get(task_name)
        return task_info.status if task_info else None
    
    def get_all_tasks_status(self) -> Dict[str, TaskStatus]:
        """
        获取所有任务状态
        
        Returns:
            任务状态字典
        """
        return {name: info.status for name, info in self._tasks.items()}
    
    def is_running(self) -> bool:
        """
        检查是否有任务在运行
        
        Returns:
            是否运行中
        """
        return self._is_running
    
    def get_task_info(self, task_name: str) -> Optional[TaskInfo]:
        """
        获取任务信息
        
        Args:
            task_name: 任务名称
            
        Returns:
            任务信息
        """
        return self._tasks.get(task_name)
    
    def clear_tasks(self):
        """清空任务列表"""
        with self._lock:
            self._tasks.clear()



def get_task_scheduler() -> TaskScheduler:
    """
    获取任务调度器单例
    
    Returns:
        TaskScheduler实例
    """
    return TaskScheduler()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
并发执行模块
Concurrent Executor Module

实现11个爬虫任务的并发运行
基于多线程+线程池，支持异步回调
保障爬虫独立运行能力
"""

import os
import json
import time
import hashlib
import threading
from typing import Dict, Any, Optional, Callable, List
from pathlib import Path
from abc import ABC, abstractmethod
from core.log_manager import get_log_manager
from core.exception_handler import ExceptionHandler
from core.crawler_adapter import get_crawler_adapter
from core.wecom_notifier import get_wecom_notifier


class CrawlerExecutor(ABC):
    """
    爬虫执行器基类
    
    所有爬虫执行器必须继承此类并实现run方法
    """
    
    def __init__(self, task_name: str, stop_event: threading.Event,
                 ip_address: str = "本地IP"):
        """
        初始化爬虫执行器
        
        Args:
            task_name: 任务名称
            stop_event: 停止事件
            ip_address: 绑定的IP地址
        """
        self.task_name = task_name
        self.stop_event = stop_event
        self.ip_address = ip_address
        self.log_manager = get_log_manager()
        self.wecom_notifier = get_wecom_notifier()
        

        self.crawler_dir = os.path.join("crawlers", task_name)
        self.config_file = os.path.join(self.crawler_dir, "config.json")
        self.data_file = os.path.join(self.crawler_dir, "data.json")
        

        self.crawler_config = self._load_crawler_config()
        

        self.crawled_data = []
        

        self.pushed_hashes = set()
        self._load_pushed_hashes()
    
    def _load_crawler_config(self) -> Dict[str, Any]:
        """
        加载爬虫自身配置文件
        
        Returns:
            配置字典
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.log_manager.debug(
                        f"加载爬虫配置成功：{self.config_file}",
                        self.task_name,
                        "配置加载"
                    )
                    return config
            else:
                self.log_manager.warn(
                    f"爬虫配置文件不存在：{self.config_file}，使用默认配置",
                    self.task_name,
                    "配置加载"
                )
                return {}
        except Exception as e:
            self.log_manager.error(
                f"加载爬虫配置失败：{e}",
                self.task_name,
                "配置加载"
            )
            return {}
    
    def _load_existing_data(self) -> list:
        """
        加载已存在的数据
        
        Returns:
            数据列表
        """
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.log_manager.debug(
                            f"加载已有数据 {len(data)} 条",
                            self.task_name,
                            "数据加载"
                        )
                        return data
            return []
        except Exception as e:
            self.log_manager.error(
                f"加载已有数据失败：{e}",
                self.task_name,
                "数据加载"
            )
            return []
    
    def _save_data(self, new_data: list) -> bool:
        """
        保存数据到文件
        
        Args:
            new_data: 新数据列表
            
        Returns:
            是否保存成功
        """
        try:

            Path(self.crawler_dir).mkdir(parents=True, exist_ok=True)
            

            existing_data = self._load_existing_data()
            

            all_data = existing_data + new_data
            

            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
            
            self.log_manager.log_data_save(self.task_name, len(new_data))
            return True
            
        except Exception as e:
            self.log_manager.error(
                f"保存数据失败：{e}",
                self.task_name,
                "数据保存",
                exc_info=True
            )
            return False
    
    def should_stop(self) -> bool:
        """
        检查是否应该停止
        
        Returns:
            是否应该停止
        """
        return self.stop_event.is_set()
    
    def _load_pushed_hashes(self):
        """加载已推送的文章哈希"""
        hash_file = os.path.join(self.crawler_dir, "pushed_hashes.json")
        try:
            if os.path.exists(hash_file):
                with open(hash_file, 'r', encoding='utf-8') as f:
                    hashes = json.load(f)
                    self.pushed_hashes = set(hashes)
                    self.log_manager.debug(
                        f"加载已推送哈希 {len(self.pushed_hashes)} 条",
                        self.task_name,
                        "推送管理"
                    )
        except Exception as e:
            self.log_manager.error(
                f"加载已推送哈希失败：{e}",
                self.task_name,
                "推送管理"
            )
    
    def _save_pushed_hashes(self):
        """保存已推送的文章哈希"""
        hash_file = os.path.join(self.crawler_dir, "pushed_hashes.json")
        try:

            Path(self.crawler_dir).mkdir(parents=True, exist_ok=True)
            

            hashes_list = list(self.pushed_hashes)
            if len(hashes_list) > 1000:
                hashes_list = hashes_list[-1000:]
                self.pushed_hashes = set(hashes_list)
            
            with open(hash_file, 'w', encoding='utf-8') as f:
                json.dump(hashes_list, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            self.log_manager.error(
                f"保存已推送哈希失败：{e}",
                self.task_name,
                "推送管理"
            )
    
    def _get_article_hash(self, title: str, url: str) -> str:
        """
        生成文章唯一标识
        
        Args:
            title: 文章标题
            url: 文章链接
            
        Returns:
            MD5哈希值
        """
        unique_str = f"{title}|{url}"
        return hashlib.md5(unique_str.encode()).hexdigest()
    
    def _push_new_articles(self, new_articles: List[Dict[str, Any]]):
        """
        推送新文章到企业微信
        
        Args:
            new_articles: 新文章列表
        """
        if not new_articles:
            return
        
        pushed_count = 0
        for article in new_articles:
            try:

                title = article.get("title", "")
                url = article.get("url", "") or article.get("link", "")
                
                if not title or not url:
                    continue
                

                article_hash = self._get_article_hash(title, url)
                

                if article_hash in self.pushed_hashes:
                    continue
                

                if self.wecom_notifier.send_article(self.task_name, title, url):

                    self.pushed_hashes.add(article_hash)
                    pushed_count += 1
                    

                    time.sleep(0.5)
                    
            except Exception as e:
                self.log_manager.error(
                    f"推送文章失败：{e}",
                    self.task_name,
                    "推送管理"
                )
        
        if pushed_count > 0:
            self.log_manager.info(
                f"成功推送 {pushed_count} 篇新文章",
                self.task_name,
                "推送管理"
            )

            self._save_pushed_hashes()
    
    @abstractmethod
    def run(self):
        """
        执行爬虫任务（子类必须实现）
        """
        pass


class GenericCrawlerExecutor(CrawlerExecutor):
    """
    通用爬虫执行器
    
    用于执行现有的爬虫脚本
    """
    
    def __init__(self, task_name: str, stop_event: threading.Event,
                 ip_address: str = "本地IP", crawler_module=None):
        """
        初始化通用爬虫执行器
        
        Args:
            task_name: 任务名称
            stop_event: 停止事件
            ip_address: 绑定的IP地址
            crawler_module: 爬虫模块（可选）
        """
        super().__init__(task_name, stop_event, ip_address)
        self.crawler_module = crawler_module
        

        try:
            self.crawler_adapter = get_crawler_adapter(task_name)
            self.log_manager.debug(
                f"爬虫适配器创建成功",
                task_name,
                "任务执行"
            )
        except Exception as e:
            self.log_manager.warn(
                f"爬虫适配器创建失败：{e}，将使用默认逻辑",
                task_name,
                "任务执行"
            )
            self.crawler_adapter = None
    
    def run(self):
        """执行爬虫任务"""
        self.log_manager.log_task_start(self.task_name, self.ip_address)
        

        data_file_mtime_before = None
        if os.path.exists(self.data_file):
            data_file_mtime_before = os.path.getmtime(self.data_file)
        
        try:

            if self.crawler_adapter:
                self.log_manager.info(
                    f"使用爬虫适配器执行任务",
                    self.task_name,
                    "任务执行"
                )
                

                success, output = self.crawler_adapter.run_as_subprocess(timeout=300)
                
                if success:
                    self.log_manager.info(
                        f"爬虫执行成功",
                        self.task_name,
                        "任务执行"
                    )
                else:
                    self.log_manager.error(
                        f"爬虫执行失败：{output}",
                        self.task_name,
                        "任务执行"
                    )
                    raise Exception(f"爬虫执行失败：{output}")
            

            elif self.crawler_module and hasattr(self.crawler_module, 'main'):
                self.log_manager.info(
                    f"开始执行爬虫模块",
                    self.task_name,
                    "任务执行"
                )
                

                self.crawler_module.main()
                
            else:

                self._default_crawl_logic()
            

            self._check_and_push_new_data(data_file_mtime_before)
            

            self.log_manager.info(
                f"任务执行完成",
                self.task_name,
                "任务执行"
            )
            
        except Exception as e:
            self.log_manager.log_exception(self.task_name, e, "任务执行")
            raise
    
    def _check_and_push_new_data(self, mtime_before: Optional[float]):
        """
        检查并推送新数据
        
        Args:
            mtime_before: 执行前的数据文件修改时间
        """
        try:

            if not os.path.exists(self.data_file):
                return
            
            mtime_after = os.path.getmtime(self.data_file)
            

            if mtime_before and mtime_after <= mtime_before:
                self.log_manager.debug(
                    "数据文件未更新，无新数据",
                    self.task_name,
                    "推送管理"
                )
                return
            

            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            

            articles = []
            if isinstance(data, list):
                articles = data
            elif isinstance(data, dict):

                articles = (data.get("articles") or 
                           data.get("data") or 
                           data.get("items") or 
                           data.get("list") or [])
            
            if not articles:
                self.log_manager.debug(
                    "数据文件中没有文章",
                    self.task_name,
                    "推送管理"
                )
                return
            

            if mtime_before is None:
                self.log_manager.info(
                    f"首次运行，只推送最新的5篇文章",
                    self.task_name,
                    "推送管理"
                )
                articles = articles[-5:] if len(articles) > 5 else articles
            

            self._push_new_articles(articles)
            
        except Exception as e:
            self.log_manager.error(
                f"检查新数据失败：{e}",
                self.task_name,
                "推送管理",
                exc_info=True
            )
    
    def _default_crawl_logic(self):
        """
        默认的爬取逻辑（示例）
        实际使用时应该调用具体的爬虫脚本
        """
        self.log_manager.info(
            f"执行默认爬取逻辑（示例）",
            self.task_name,
            "任务执行"
        )
        

        crawl_count = 0
        max_crawl = 10
        
        while not self.should_stop() and crawl_count < max_crawl:
            try:

                self.log_manager.info(
                    f"正在爬取数据（第 {crawl_count + 1} 次）",
                    self.task_name,
                    "数据爬取"
                )
                


                sample_data = {
                    "title": f"测试文章 {crawl_count + 1}",
                    "url": f"https://example.com/article/{crawl_count + 1}",
                    "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "source": self.task_name
                }
                

                self._save_data([sample_data])
                
                crawl_count += 1
                

                time.sleep(2)
                
            except Exception as e:
                self.log_manager.error(
                    f"爬取数据失败：{e}",
                    self.task_name,
                    "数据爬取"
                )
                break


class ExecutorFactory:
    """
    执行器工厂类
    
    负责创建爬虫执行器实例
    """
    
    def __init__(self, exception_handler: Optional[ExceptionHandler] = None):
        """
        初始化执行器工厂
        
        Args:
            exception_handler: 异常处理器
        """
        self.exception_handler = exception_handler
        self.log_manager = get_log_manager()
        self._crawler_modules = {}
    
    def register_crawler_module(self, task_name: str, module):
        """
        注册爬虫模块
        
        Args:
            task_name: 任务名称
            module: 爬虫模块
        """
        self._crawler_modules[task_name] = module
        self.log_manager.debug(
            f"注册爬虫模块：{task_name}",
            "total",
            "执行器工厂"
        )
    
    def create_executor(self, task_name: str, stop_event: threading.Event,
                       ip_address: str = "本地IP") -> CrawlerExecutor:
        """
        创建爬虫执行器
        
        Args:
            task_name: 任务名称
            stop_event: 停止事件
            ip_address: 绑定的IP地址
            
        Returns:
            爬虫执行器实例
        """

        crawler_module = self._crawler_modules.get(task_name)
        

        executor = GenericCrawlerExecutor(
            task_name,
            stop_event,
            ip_address,
            crawler_module
        )
        
        self.log_manager.debug(
            f"创建执行器：{task_name}，IP：{ip_address}",
            task_name,
            "执行器工厂"
        )
        
        return executor


class ExecutorPool:
    """
    执行器线程池
    
    管理多个爬虫执行器的并发执行
    """
    
    def __init__(self, max_workers: int = 11):
        """
        初始化执行器线程池
        
        Args:
            max_workers: 最大工作线程数
        """
        self.max_workers = max_workers
        self.log_manager = get_log_manager()
        self._executors: Dict[str, CrawlerExecutor] = {}
        self._threads: Dict[str, threading.Thread] = {}
        self._lock = threading.Lock()
    
    def submit(self, task_name: str, executor: CrawlerExecutor) -> bool:
        """
        提交执行器到线程池
        
        Args:
            task_name: 任务名称
            executor: 执行器实例
            
        Returns:
            是否提交成功
        """
        with self._lock:
            if len(self._executors) >= self.max_workers:
                self.log_manager.warn(
                    f"线程池已满（{self.max_workers}），无法提交任务：{task_name}",
                    "total",
                    "执行器线程池"
                )
                return False
            

            thread = threading.Thread(
                target=self._run_executor,
                args=(task_name, executor),
                name=f"Executor-{task_name}",
                daemon=True
            )
            
            self._executors[task_name] = executor
            self._threads[task_name] = thread
            

            thread.start()
            
            self.log_manager.info(
                f"提交任务到线程池：{task_name}",
                task_name,
                "执行器线程池"
            )
            
            return True
    
    def _run_executor(self, task_name: str, executor: CrawlerExecutor):
        """
        运行执行器
        
        Args:
            task_name: 任务名称
            executor: 执行器实例
        """
        try:
            executor.run()
        except Exception as e:
            self.log_manager.error(
                f"执行器运行异常：{e}",
                task_name,
                "执行器线程池",
                exc_info=True
            )
        finally:

            with self._lock:
                if task_name in self._executors:
                    del self._executors[task_name]
                if task_name in self._threads:
                    del self._threads[task_name]
    
    def get_active_count(self) -> int:
        """
        获取活跃的执行器数量
        
        Returns:
            活跃数量
        """
        with self._lock:
            return len(self._executors)
    
    def is_task_running(self, task_name: str) -> bool:
        """
        检查任务是否在运行
        
        Args:
            task_name: 任务名称
            
        Returns:
            是否运行中
        """
        with self._lock:
            return task_name in self._executors
    
    def shutdown(self, wait: bool = True, timeout: float = 10.0):
        """
        关闭线程池
        
        Args:
            wait: 是否等待所有线程结束
            timeout: 等待超时时间（秒）
        """
        self.log_manager.info(
            "正在关闭执行器线程池...",
            "total",
            "执行器线程池"
        )
        
        if wait:
            with self._lock:
                threads = list(self._threads.values())
            

            for thread in threads:
                if thread.is_alive():
                    thread.join(timeout=timeout)
        
        with self._lock:
            self._executors.clear()
            self._threads.clear()
        
        self.log_manager.info(
            "执行器线程池已关闭",
            "total",
            "执行器线程池"
        )

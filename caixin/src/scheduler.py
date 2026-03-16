'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
任务调度器模块

管理爬虫的定时执行。
"""

import time
import logging
import threading
from typing import Optional

logger = logging.getLogger(__name__)


class Scheduler:
    """任务调度器，管理爬虫的定期执行"""
    
    def __init__(self, crawler, interval_seconds: float):
        """
        初始化调度器
        
        参数:
            crawler: 爬虫实例
            interval_seconds: 执行间隔（秒）
        """
        self.crawler = crawler
        self.interval_seconds = interval_seconds
        self.channel_name = crawler.channel_name
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self.consecutive_failures = 0
        self.max_consecutive_failures = 5
        
        logger.info(f"[{self.channel_name}] 调度器已初始化，间隔时间: {interval_seconds}秒")
    
    def start(self):
        """启动调度器，开始定期执行爬取任务"""
        if self._running:
            logger.warning(f"[{self.channel_name}] 调度器已在运行中")
            return
        
        self._running = True
        self._stop_event.clear()
        

        self._thread = threading.Thread(target=self._run_loop, daemon=False)
        self._thread.start()
        
        logger.info(f"[{self.channel_name}] 调度器已启动")
    
    def _run_loop(self):
        """调度循环"""

        logger.info(f"[{self.channel_name}] 执行初始爬取任务...")
        self._execute_task()
        

        while self._running and not self._stop_event.is_set():

            if self._stop_event.wait(timeout=self.interval_seconds):

                break
            
            if self._running:
                self._execute_task()
    
    def _execute_task(self):
        """执行一次爬取任务"""
        try:
            start_time = time.time()
            logger.info(f"[{self.channel_name}] 开始定时爬取任务...")
            
            result = self.crawler.crawl_once()
            
            elapsed = time.time() - start_time
            
            if result.success:
                self.consecutive_failures = 0
                logger.info(f"[{self.channel_name}] 定时爬取任务成功完成，耗时 {elapsed:.2f}秒: "
                           f"获取 {result.total_fetched} 篇，新增 {result.new_articles} 篇，重复 "
                           f"{result.duplicates} 篇")
            else:
                self.consecutive_failures += 1
                logger.error(f"[{self.channel_name}] 定时爬取任务失败（连续失败次数: {self.consecutive_failures}）")
                

                if self.consecutive_failures >= self.max_consecutive_failures:
                    logger.critical(f"[{self.channel_name}] 已达到最大连续失败次数 ({self.max_consecutive_failures})，"
                                  f"发送警告通知...")
                    self._send_alert()
        
        except Exception as e:
            self.consecutive_failures += 1
            logger.error(f"[{self.channel_name}] 执行定时任务时出错: {e}", exc_info=True)
            
            if self.consecutive_failures >= self.max_consecutive_failures:
                logger.critical(f"[{self.channel_name}] 已达到最大连续失败次数 ({self.max_consecutive_failures})，"
                              f"发送警告通知...")
                self._send_alert()
    
    def _send_alert(self):
        """发送警告通知"""

        logger.warning(f"[{self.channel_name}] 警告: 爬虫已连续失败 {self.consecutive_failures} 次！")
    
    def stop(self):
        """停止调度器"""
        if not self._running:
            logger.warning(f"[{self.channel_name}] 调度器未在运行")
            return
        
        logger.info(f"[{self.channel_name}] 正在停止调度器...")
        self._running = False
        self._stop_event.set()
        

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=10)
        
        logger.info(f"[{self.channel_name}] 调度器已停止")
    
    def is_running(self) -> bool:
        """
        检查调度器是否正在运行
        
        返回:
            bool: True表示正在运行，False表示已停止
        """
        return self._running

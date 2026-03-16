'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
调度器模块 - 控制持续运行和轮次调度
"""
import time
import signal
import sys
from src.crawler import Crawler
from src.config import Config


class Scheduler:
    """调度器"""
    
    def __init__(self, crawler: Crawler, config: Config):
        """
        初始化调度器
        
        参数:
            crawler: 爬虫协调器实例
            config: 配置对象
        """
        self.crawler = crawler
        self.config = config
        self.running = False
        

        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """
        信号处理器（处理Ctrl+C）
        
        参数:
            signum: 信号编号
            frame: 当前栈帧
        """
        if not self.running:

            return
        
        self.crawler.logger.info("接收到停止信号，正在优雅退出...")
        self.stop()
    
    def start(self) -> None:
        """启动持续运行模式"""
        self.running = True
        self.crawler.logger.info("调度器启动，开始持续运行模式")
        
        round_num = 0
        
        while self.running:
            try:
                round_num += 1
                self.crawler.logger.info(f"========== 第{round_num}轮爬取开始 ==========")
                

                start_time = time.time()
                new_articles = self.crawler.crawl_round()
                end_time = time.time()
                
                elapsed_time = end_time - start_time
                self.crawler.logger.info(
                    f"========== 第{round_num}轮爬取完成 =========="
                )
                self.crawler.logger.info(
                    f"本轮统计: 新文章{new_articles}篇，耗时{elapsed_time:.2f}秒"
                )
                

                if self.running and self.config.ROUND_INTERVAL > 0:
                    self.crawler.logger.info(
                        f"等待{self.config.ROUND_INTERVAL}秒后开始下一轮..."
                    )

                    wait_time = 0
                    while wait_time < self.config.ROUND_INTERVAL and self.running:
                        time.sleep(min(1, self.config.ROUND_INTERVAL - wait_time))
                        wait_time += 1
                
            except KeyboardInterrupt:

                break
            except Exception as e:

                self.crawler.logger.error(
                    f"第{round_num}轮爬取发生异常: {type(e).__name__}: {e}"
                )
                self.crawler.logger.info("系统将继续运行...")
                

                if self.running and self.config.ROUND_INTERVAL > 0:
                    time.sleep(self.config.ROUND_INTERVAL)
        
        self.crawler.logger.info("调度器已停止")
    
    def stop(self) -> None:
        """停止运行"""
        self.running = False
        self.crawler.logger.info("调度器停止信号已发送")

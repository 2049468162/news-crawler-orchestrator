'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""爬虫控制器模块"""
import signal
import time
import sys
from src.config_manager import ConfigManager
from src.logger import ChineseLogger
from src.api_client import APIClient
from src.data_processor import DataProcessor
from src.deduplicator import Deduplicator
from src.data_storage import DataStorage
from src.rate_limiter import RateLimiter


class CrawlerController:
    """爬虫控制器，协调所有组件，实现主要业务逻辑"""
    
    def __init__(self, config: ConfigManager):
        """
        初始化爬虫控制器
        
        参数:
            config: 配置管理器实例
        """
        self.config = config
        self.running = True
        

        self.logger = ChineseLogger(
            name="东湖评论爬虫",
            level=config.get("log_level", "INFO")
        )
        

        self.api_client = APIClient(
            base_url=config.get("api_base_url"),
            endpoint=config.get("api_endpoint")
        )
        

        self.data_processor = DataProcessor(logger=self.logger)
        

        self.deduplicator = Deduplicator(
            hash_file=config.get("hash_file")
        )
        

        self.data_storage = DataStorage(
            output_file=config.get("output_file")
        )
        

        self.rate_limiter = RateLimiter(
            interval=config.get("request_interval", 0.5)
        )
        

        signal.signal(signal.SIGINT, self._handle_interrupt)
    
    def run(self):
        """
        启动爬虫主循环
        持续运行直到用户中断（Ctrl+C）
        每次请求间隔0.5秒
        """
        self.logger.info("开始爬取东湖评论数据")
        
        try:
            while self.running:
                try:

                    new_count = self.fetch_and_process()
                    

                    if new_count > 0:
                        self.logger.info(f"本次爬取完成，新增 {new_count} 条文章")
                    
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    self.logger.error(f"发生错误：{str(e)}", exc_info=True)

                    self._interruptible_sleep(self.rate_limiter.interval)
        except KeyboardInterrupt:
            pass
        finally:

            self.logger.info("正在保存数据...")
            self.deduplicator.save_hashes()
            self.logger.info("爬虫已停止")
    
    def _interruptible_sleep(self, seconds: float):
        """
        可中断的sleep，每0.5秒检查一次running状态
        
        参数:
            seconds: 睡眠时间（秒）
        """
        end_time = time.time() + seconds
        while time.time() < end_time and self.running:
            remaining = end_time - time.time()
            if remaining > 0:
                time.sleep(min(0.5, remaining))
    
    def fetch_and_process(self) -> int:
        """
        执行一次完整的数据获取和处理流程
        
        返回:
            本次保存的新文章数量
        """

        self.rate_limiter.wait()
        

        search_keyword = self.config.get("search_keyword")
        
        try:

            self.logger.debug(f"正在请求API，关键词：{search_keyword}")
            response_data = self.api_client.fetch_articles(search_keyword, page_no=0, page_size=100)
            self.logger.debug("API请求成功")
        except Exception as e:
            self.logger.error(f"API请求失败：{str(e)}")
            import traceback
            self.logger.debug(f"详细错误：\n{traceback.format_exc()}")
            return 0
        

        try:
            articles = self.data_processor.parse_response(response_data)
            self.logger.debug(f"解析到 {len(articles)} 篇文章")
        except Exception as e:
            self.logger.error(f"数据解析失败：{str(e)}")
            import traceback
            self.logger.debug(f"详细错误：\n{traceback.format_exc()}")
            return 0
        

        new_count = 0
        
        for article in articles:

            url_hash = self.deduplicator.calculate_hash(article.url)
            article.url_hash = url_hash
            

            if self.deduplicator.is_duplicate(url_hash):
                continue
            

            self.deduplicator.add_hash(url_hash)
            

            try:
                self.data_storage.save_articles([article])
                self.logger.info(f"发现新文章：{article.title}")
                new_count += 1
            except Exception as e:
                self.logger.error(f"保存文章失败：{str(e)}", exc_info=True)
        
        return new_count
    
    def _handle_interrupt(self, signum, frame):
        """处理中断信号（Ctrl+C）"""
        self.logger.info("收到停止信号，正在优雅退出...")
        self.running = False

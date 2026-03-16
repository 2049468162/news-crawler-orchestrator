'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""监控器模块"""
import time
import logging
from typing import Dict, Any, List
from src.config_manager import ConfigManager
from src.api_client import APIClient
from src.hash_manager import HashManager
from src.storage_manager import StorageManager


class Monitor:
    """监控器：协调整个监控流程"""
    
    def __init__(self, config: ConfigManager):
        """
        初始化监控器及所有子组件
        
        Args:
            config: ConfigManager实例
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        

        self.api_client = APIClient(config)
        self.hash_manager = HashManager()
        self.storage_manager = StorageManager(config.get_output_file())
        

        self.is_running = False
        

        existing_articles = self.storage_manager.load_existing_articles()
        self.hash_manager.load_existing_hashes(existing_articles)
        self.logger.info(f"加载了 {self.hash_manager.get_hash_count()} 个现有哈希值")
    
    def start(self):
        """启动监控循环"""
        self.is_running = True
        polling_interval = self.config.get_polling_interval()
        
        self.logger.info(f"监控器启动，轮询间隔: {polling_interval}秒")
        
        try:
            while self.is_running:
                self._poll_once()
                time.sleep(polling_interval)
        except KeyboardInterrupt:
            self.logger.info("收到中断信号，停止监控")
            self.stop()

    
    def stop(self):
        """优雅地停止监控"""
        self.is_running = False
        self.logger.info("监控器已停止")
    
    def _poll_once(self):
        """执行单次轮询周期"""
        try:

            articles = self.api_client.fetch_articles()
            
            if articles is None:
                self.logger.warning("获取文章失败，将在下一个间隔重试")
                return
            

            self._process_articles(articles)
            
        except Exception as e:
            self.logger.error(f"轮询过程中发生错误: {e}")
    
    def _process_articles(self, articles: List[Dict[str, Any]]):
        """
        处理获取的文章列表
        
        Args:
            articles: 文章列表
        """
        for article in articles:
            try:
                self._handle_article(article)
            except Exception as e:
                self.logger.error(f"处理文章时发生错误: {e}")
    
    def _handle_article(self, article: Dict[str, Any]):
        """
        处理单个文章（哈希、去重、存储）
        
        Args:
            article: 文章字典
        """

        hash_value = self.hash_manager.compute_hash(article)
        

        if self.hash_manager.is_duplicate(hash_value):
            self.logger.debug(
                f"检测到重复文章: {article.get('news_title', 'N/A')} "
                f"(哈希: {hash_value[:8]}...)"
            )
            return
        

        try:
            self.storage_manager.save_article(article, hash_value)
            self.hash_manager.add_hash(hash_value)
            self.logger.info(
                f"存储新文章: {article.get('news_title', 'N/A')[:50]}... "
                f"(点赞: {article.get('praise_count', 0)}, "
                f"评论: {article.get('reply_count', 0)})"
            )
        except Exception as e:
            self.logger.error(f"存储文章失败: {e}")

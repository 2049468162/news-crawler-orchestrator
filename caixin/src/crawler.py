'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
爬虫核心逻辑模块

协调各组件完成爬取任务。
"""

import time
import logging
from typing import Dict, Any
from src.api_client import APIClient
from src.extractor import ArticleExtractor, CrawlResult
from src.deduplicator import Deduplicator
from src.storage import JSONStorage

logger = logging.getLogger(__name__)


class Crawler:
    """爬虫核心类，协调各组件完成爬取任务"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化爬虫
        
        参数:
            config: 配置字典
        """
        self.config = config
        self.channel_name = config.get('channel_name', '未知频道')
        

        self.api_client = APIClient(
            base_url=config.get('api_base_url', 'https://mappv5.caixin.com'),
            timeout=config.get('timeout', 30),
            retry_times=config.get('retry_times', 3),
            retry_delay=config.get('retry_delay', 5)
        )
        
        self.deduplicator = Deduplicator()
        self.extractor = ArticleExtractor(hash_generator=self.deduplicator)
        
        storage_path = config.get('storage_path', 'data/articles.json')
        self.storage = JSONStorage(storage_path)
        

        self._load_existing_hashes()
        
        logger.info(f"[{self.channel_name}] 爬虫初始化成功")
    
    def _load_existing_hashes(self):
        """从存储加载已存在的哈希值"""
        try:
            existing_articles = self.storage.load_articles()
            for article in existing_articles:
                self.deduplicator.add_hash(article.hash)
            logger.info(f"[{self.channel_name}] 已加载 {len(existing_articles)} 篇现有文章")
        except Exception as e:
            logger.error(f"[{self.channel_name}] 加载现有文章失败: {e}")
    
    def crawl_once(self) -> CrawlResult:
        """
        执行一次爬取任务
        
        返回:
            CrawlResult: 包含爬取统计信息的结果对象
        """
        start_time = time.time()
        timestamp = int(start_time)
        errors = []
        
        logger.info(f"[{self.channel_name}] 开始爬取任务...")
        
        try:

            channel_id = self.config.get('channel_id', 6)
            page_size = self.config.get('page_size', 20)
            page_num = self.config.get('page_num', 1)
            
            logger.info(f"[{self.channel_name}] 正在获取文章: channel_id={channel_id}, page_size={page_size}, page_num={page_num}")
            
            api_response = self.api_client.fetch_article_list(
                channel_id=channel_id,
                page_size=page_size,
                page_num=page_num
            )
            

            articles = self.extractor.extract_articles(api_response)
            total_fetched = len(articles)
            
            logger.info(f"[{self.channel_name}] 从API响应中提取了 {total_fetched} 篇文章")
            

            new_articles = []
            duplicates = 0
            
            for article in articles:
                if self.deduplicator.is_duplicate(article.hash):
                    duplicates += 1
                    logger.debug(f"[{self.channel_name}] 重复文章: {article.url}")
                else:
                    new_articles.append(article)
                    self.deduplicator.add_hash(article.hash)
            
            logger.info(f"[{self.channel_name}] 发现 {len(new_articles)} 篇新文章，{duplicates} 篇重复")
            

            if new_articles:
                self.storage.append_articles(new_articles)
                logger.info(f"[{self.channel_name}] 已保存 {len(new_articles)} 篇新文章到存储")
            

            result = CrawlResult(
                success=True,
                total_fetched=total_fetched,
                new_articles=len(new_articles),
                duplicates=duplicates,
                errors=errors,
                timestamp=timestamp
            )
            
            elapsed = time.time() - start_time
            logger.info(f"[{self.channel_name}] 爬取任务成功完成，耗时 {elapsed:.2f}秒: "
                       f"获取 {total_fetched} 篇，新增 {len(new_articles)} 篇，重复 {duplicates} 篇")
            
            return result
            
        except Exception as e:

            error_msg = f"{type(e).__name__}: {str(e)}"
            errors.append(error_msg)
            logger.error(f"[{self.channel_name}] 爬取任务失败: {error_msg}", exc_info=True)
            
            result = CrawlResult(
                success=False,
                total_fetched=0,
                new_articles=0,
                duplicates=0,
                errors=errors,
                timestamp=timestamp
            )
            
            return result
    
    def shutdown(self):
        """优雅关闭爬虫"""
        logger.info(f"[{self.channel_name}] 正在关闭爬虫...")
        try:
            self.api_client.close()
            logger.info(f"[{self.channel_name}] 爬虫关闭完成")
        except Exception as e:
            logger.error(f"[{self.channel_name}] 关闭时出错: {e}")

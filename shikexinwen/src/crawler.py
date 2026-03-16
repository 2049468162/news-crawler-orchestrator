'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
爬虫主控制器模块

协调所有组件，控制爬取流程
"""

import time
import signal
import sys
from typing import Optional
from api_client import APIClient
from article_extractor import ArticleExtractor
from deduplicator import Deduplicator
from storage import StorageModule
from logger import Logger


class Crawler:
    """爬虫主控制器类，协调所有组件"""
    
    def __init__(self, api_url: str, storage_path: str):
        """
        初始化爬虫
        
        参数:
            api_url: API地址
            storage_path: 数据存储路径
        """
        self.api_client = APIClient(api_url)
        self.deduplicator = Deduplicator()
        self.storage = StorageModule(storage_path)
        self.logger = Logger()
        self.running = True
        

        signal.signal(signal.SIGINT, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """
        处理中断信号
        
        参数:
            signum: 信号编号
            frame: 当前栈帧
        """
        self.logger.info("收到中断信号，正在优雅退出...")
        self.running = False
    
    def run(self) -> None:
        """启动爬虫，持续运行直到用户中断"""
        self.logger.info("爬虫启动，开始爬取数据...")
        
        datetime_param = None
        new_articles_count = 0
        duplicate_count = 0
        
        try:
            while self.running:

                result = self._crawl_once(datetime_param)
                
                if result:
                    datetime_param = result['next_datetime']
                    new_articles_count += result['new_count']
                    duplicate_count += result['duplicate_count']
                    

                    self.logger.info(
                        f"本轮爬取: 新文章 {result['new_count']} 篇, "
                        f"重复 {result['duplicate_count']} 篇 | "
                        f"累计: 新文章 {new_articles_count} 篇, 重复 {duplicate_count} 篇"
                    )
                

                if self.running:
                    time.sleep(0.5)
        
        except Exception as e:
            self.logger.error(f"爬虫运行时发生错误: {e}")
        
        finally:
            self.logger.success(f"爬虫已停止。共爬取 {new_articles_count} 篇新文章，跳过 {duplicate_count} 篇重复文章。")
    
    def _crawl_once(self, datetime: Optional[str] = None) -> Optional[dict]:
        """
        执行一次爬取
        
        参数:
            datetime: 分页参数
            
        返回:
            包含统计信息的字典，如果失败返回None
        """
        try:

            response_data = self.api_client.fetch_articles(datetime)
            

            if not response_data:
                self.logger.warning("API返回空数据")
                return None
            

            articles = ArticleExtractor.extract_articles(response_data)
            
            if not articles:
                self.logger.info("本轮没有获取到新文章")
                return {
                    'next_datetime': datetime,
                    'new_count': 0,
                    'duplicate_count': 0
                }
            

            new_count = 0
            duplicate_count = 0
            last_occurs_time = None
            
            for article in articles:
                url = article.get('shareUrl', '')
                

                if self.deduplicator.is_duplicate(url):
                    duplicate_count += 1
                    continue
                

                if self.storage.save_article(article):
                    self.deduplicator.add(url)
                    new_count += 1
                    self.logger.success(f"保存文章: {article.get('title', '未知标题')}")
                else:
                    self.logger.error(f"保存失败: {article.get('title', '未知标题')}")
                

                last_occurs_time = article.get('occursTime')
            

            return {
                'next_datetime': last_occurs_time,
                'new_count': new_count,
                'duplicate_count': duplicate_count
            }
        
        except Exception as e:
            self.logger.error(f"爬取过程中发生错误: {e}")
            return None

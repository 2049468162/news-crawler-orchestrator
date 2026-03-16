'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
主控制器模块
"""

import time
import logging

from src.api_client import APIClient
from src.parser import DataParser
from src.deduplication import DeduplicationManager
from src.storage import StorageManager


class CrawlerController:
    """
    爬虫主控制器
    
    协调各组件，实现持续爬取循环
    """
    
    def __init__(self,
                 api_client: APIClient,
                 data_parser: DataParser,
                 dedup_manager: DeduplicationManager,
                 storage_manager: StorageManager,
                 logger: logging.Logger):
        """
        初始化控制器，注入所有依赖组件
        
        参数:
            api_client: API客户端
            data_parser: 数据解析器
            dedup_manager: 去重管理器
            storage_manager: 存储管理器
            logger: 日志记录器
        """
        self.api_client = api_client
        self.data_parser = data_parser
        self.dedup_manager = dedup_manager
        self.storage_manager = storage_manager
        self.logger = logger
        self.request_count = 0
    
    def crawl_once(self) -> None:
        """
        执行一次完整的爬取周期
        """
        try:
            self.request_count += 1
            

            self.logger.info(f"正在请求九派时评第{self.request_count}次")
            response_data = self.api_client.fetch_articles("九派时评", page=0)
            
            if not response_data:
                self.logger.warning("未获取到数据")
                return
            

            articles = self.data_parser.parse_response(response_data)
            self.logger.info(f"解析到{len(articles)}篇文章")
            
            if not articles:
                self.logger.warning("没有解析到有效文章")
                return
            

            new_articles, new_count, dup_count = self.dedup_manager.filter_duplicates(articles)
            self.logger.info(f"发现{new_count}篇新文章，{dup_count}篇重复")
            

            if new_articles:
                self.storage_manager.save_articles(new_articles)
            
        except Exception as e:
            self.logger.error(f"爬取过程发生错误：{str(e)}")
    
    def run(self) -> None:
        """
        启动持续爬取循环
        """
        self.logger.info("开始爬取九派时评数据")
        
        try:
            while True:

                self.crawl_once()
                

                time.sleep(0.5)
                
        except KeyboardInterrupt:
            self.logger.info("收到退出信号，程序停止")
        except Exception as e:
            self.logger.error(f"程序异常退出：{str(e)}")

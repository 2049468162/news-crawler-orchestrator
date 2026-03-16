'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
爬虫引擎模块
Crawler Engine Module

实现核心爬虫逻辑，包括文章数据解析和栏目爬取功能。
Implements core crawler logic, including article data parsing and column crawling functionality.
"""

from typing import List, Optional, Dict, Any
from src.models import Article, ColumnConfig
from src.api_client import APIClient
from src.storage import StorageManager
from src.logger import ChineseLogger


class CrawlerEngine:
    """
    爬虫引擎
    Crawler Engine
    
    负责协调API客户端和存储管理器，实现完整的爬取流程。
    Coordinates API client and storage manager to implement complete crawling workflow.
    
    Attributes:
        api_client: API客户端实例
                    API client instance
        storage: 存储管理器实例
                 Storage manager instance
    """
    
    def __init__(self, api_client: APIClient, storage: StorageManager):
        """
        初始化CrawlerEngine
        Initialize CrawlerEngine
        
        Args:
            api_client: API客户端实例
                       API client instance
            storage: 存储管理器实例
                    Storage manager instance
        """
        self.api_client = api_client
        self.storage = storage
    
    def parse_articles(self, response_data: Dict[str, Any], source: str) -> List[Article]:
        """
        解析API响应为Article列表
        Parse API response to Article list
        
        从API响应的data.returnData字段中提取文章数据，并转换为Article对象列表。
        Extract article data from data.returnData field in API response and convert to Article objects.
        
        Args:
            response_data: API响应的完整JSON数据
                          Complete JSON data from API response
            source: 来源栏目名称
                   Source column name
        
        Returns:
            Article对象列表，如果解析失败或无数据则返回空列表
            List of Article objects, returns empty list if parsing fails or no data
        
        Examples:
            >>> engine = CrawlerEngine(api_client, storage)
            >>> response = {
            ...     "code": 0,
            ...     "data": {
            ...         "returnData": [
            ...             {
            ...                 "n_title": "测试标题",
            ...                 "encode_id": "ABC123",
            ...                 "n_create_time": "2026-01-29 10:00:00"
            ...             }
            ...         ]
            ...     }
            ... }
            >>> articles = engine.parse_articles(response, "测试栏目")
            >>> len(articles)
            1
        """
        articles = []
        
        try:


            if not isinstance(response_data, dict):
                ChineseLogger.error(f"响应数据格式错误：期望字典，得到 {type(response_data).__name__}")
                return articles
            


            if response_data.get('code') != 0:
                ChineseLogger.error(
                    f"API返回错误代码: {response_data.get('code')}, "
                    f"消息: {response_data.get('msg', 'Unknown')}"
                )
                return articles
            


            data = response_data.get('data')
            if not isinstance(data, dict):
                ChineseLogger.error("响应中缺少data字段或格式错误")
                return articles
            


            return_data = data.get('returnData')
            if not isinstance(return_data, list):
                ChineseLogger.error("响应中缺少returnData字段或格式错误")
                return articles
            


            if not return_data:
                ChineseLogger.info(f"{source} 当前页无数据")
                return articles
            


            for item in return_data:
                try:
                    article = Article.from_api_response(item, source)
                    articles.append(article)
                except (KeyError, ValueError) as e:


                    ChineseLogger.error(
                        f"解析文章失败: {str(e)}, 数据: {item.get('n_title', 'Unknown')}",
                        e
                    )
                    continue
            
            ChineseLogger.info(f"成功解析 {len(articles)} 篇文章来自 {source}")
        
        except Exception as e:
            ChineseLogger.error(f"解析响应数据时发生未预期的错误: {str(e)}", e)
        
        return articles
    
    def crawl_column(self, column: ColumnConfig, max_pages: int = 5) -> int:
        """
        爬取指定栏目
        Crawl specified column
        
        从第1页开始逐页爬取指定栏目的文章数据，直到达到最大页数或无更多数据。
        Crawl article data from specified column page by page starting from page 1,
        until reaching max pages or no more data.
        
        Args:
            column: 栏目配置对象
                   Column configuration object
            max_pages: 最大爬取页数，默认5
                      Maximum pages to crawl, default 5
        
        Returns:
            成功保存的新文章数量
            Number of new articles successfully saved
        
        Examples:
            >>> engine = CrawlerEngine(api_client, storage)
            >>> column = ColumnConfig("测试栏目", "123456", "https://api.example.com")
            >>> count = engine.crawl_column(column, max_pages=3)
            >>> count >= 0
            True
        """
        ChineseLogger.info(f"开始爬取栏目: {column.name} (target={column.target_id})")
        
        total_new_articles = 0
        


        for page in range(1, max_pages + 1):
            try:
                ChineseLogger.info(f"正在爬取 {column.name} 第 {page}/{max_pages} 页")
                


                response_data = self.api_client.fetch_articles(column, page)
                


                if response_data is None:
                    ChineseLogger.error(f"{column.name} 第 {page} 页请求失败，跳过")
                    continue
                


                articles = self.parse_articles(response_data, column.name)
                


                if not articles:
                    ChineseLogger.info(f"{column.name} 第 {page} 页无数据，可能已到达最后一页")
                    break
                


                saved_count = self.storage.save_articles_batch(articles)
                total_new_articles += saved_count
                


                duplicate_count = len(articles) - saved_count
                ChineseLogger.success(
                    f"{column.name} 第 {page} 页: "
                    f"获取 {len(articles)} 篇, "
                    f"新增 {saved_count} 篇, "
                    f"重复 {duplicate_count} 篇"
                )
                


                data = response_data.get('data', {})
                current_page = data.get('currentPage', page)
                total_page = data.get('totalPage', 0)
                
                if current_page >= total_page:
                    ChineseLogger.info(f"{column.name} 已到达最后一页 ({current_page}/{total_page})")
                    break
            
            except Exception as e:


                ChineseLogger.error(
                    f"{column.name} 第 {page} 页爬取时发生错误: {str(e)}",
                    e
                )


                continue
        
        ChineseLogger.success(
            f"完成爬取栏目: {column.name}, 共新增 {total_new_articles} 篇文章"
        )
        
        return total_new_articles
    
    def crawl_column_once(self, column: ColumnConfig, size: int = 10) -> int:
        """
        爬取指定栏目一次（仅第1页）
        Crawl specified column once (only page 1)
        
        获取指定栏目的第1页数据，用于持续循环爬取模式。
        Fetch page 1 data from specified column, for continuous loop crawling mode.
        
        Args:
            column: 栏目配置对象
                   Column configuration object
            size: 每页文章数量，默认10
                  Number of articles per page, default 10
        
        Returns:
            成功保存的新文章数量
            Number of new articles successfully saved
        """
        try:
            ChineseLogger.info(f"正在爬取栏目: {column.name} (获取最新 {size} 条)")
            


            response_data = self.api_client.fetch_articles(column, page=1, size=size)
            


            if response_data is None:
                ChineseLogger.error(f"{column.name} 请求失败")
                return 0
            


            articles = self.parse_articles(response_data, column.name)
            


            if not articles:
                ChineseLogger.info(f"{column.name} 当前无新数据")
                return 0
            


            saved_count = self.storage.save_articles_batch(articles)
            


            duplicate_count = len(articles) - saved_count
            ChineseLogger.success(
                f"{column.name}: "
                f"获取 {len(articles)} 篇, "
                f"新增 {saved_count} 篇, "
                f"重复 {duplicate_count} 篇"
            )
            
            return saved_count
        
        except Exception as e:


            ChineseLogger.error(
                f"{column.name} 爬取时发生错误: {str(e)}",
                e
            )
            return 0

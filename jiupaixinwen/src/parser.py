'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
数据解析器模块
"""

import logging
from typing import List, Optional

from src.models import Article
from src.deduplication import DeduplicationManager


class DataParser:
    """
    数据解析器
    
    负责解析API返回的JSON数据，提取文章信息
    """
    
    def __init__(self, logger: logging.Logger):
        """
        初始化数据解析器
        
        参数:
            logger: 日志记录器
        """
        self.logger = logger
        self.dedup_manager = DeduplicationManager()
    
    @staticmethod
    def extract_article_info(article_data: dict) -> Optional[Article]:
        """
        从单篇文章数据中提取信息
        
        参数:
            article_data: 单篇文章的字典数据
            
        返回:
            Article对象，如果必需字段缺失返回None
        """
        try:

            title = article_data.get('title')
            if not title:
                return None
            

            url = article_data.get('url') or article_data.get('surl')
            if not url:
                return None
            

            time = article_data.get('time')
            if not time:
                return None
            

            dedup_manager = DeduplicationManager()
            url_hash = dedup_manager.calculate_hash(url)
            

            return Article(
                title=title,
                url=url,
                time=time,
                url_hash=url_hash
            )
        except Exception as e:

            return None
    
    def parse_response(self, response_data: dict) -> List[Article]:
        """
        解析API响应数据
        
        参数:
            response_data: API返回的字典数据
            
        返回:
            Article对象列表
        """
        articles = []
        skipped_count = 0
        
        try:

            if response_data.get('ret') != 0:
                self.logger.error(f"API返回错误：ret={response_data.get('ret')}")
                return articles
            


            sec_list = response_data.get('secList', [])
            
            if not sec_list:
                self.logger.warning("响应中没有找到secList字段")
                return articles
            

            for sec in sec_list:
                news_list = sec.get('newsList', [])
                

                for article_data in news_list:
                    article = self.extract_article_info(article_data)
                    if article:
                        articles.append(article)
                    else:
                        skipped_count += 1
            

            if skipped_count > 0:
                self.logger.warning(f"跳过{skipped_count}篇无效文章：缺少必需字段")
            
        except Exception as e:
            self.logger.error(f"JSON解析失败：{str(e)}")
            return []
        
        return articles

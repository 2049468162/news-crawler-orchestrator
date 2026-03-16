'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
文章提取器模块

从API响应中提取和转换文章数据
"""

from datetime import datetime
from typing import Dict, List, Any


class ArticleExtractor:
    """文章提取器类，负责从API响应中提取文章信息"""
    
    @staticmethod
    def extract_articles(response_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        从响应数据中提取文章列表
        
        参数:
            response_data: API响应的字典数据
            
        返回:
            文章字典列表，每个字典包含: title, shareUrl, occursTime, contentId, crawledAt
        """

        data = response_data.get('data', {})
        

        digest_list = data.get('digestList', [])
        

        if not digest_list:
            return []
        

        articles = []
        current_time = ArticleExtractor.format_timestamp(int(datetime.now().timestamp() * 1000))
        
        for item in digest_list:
            article = {
                'title': item.get('title', '未知标题'),
                'shareUrl': item.get('shareUrl', ''),
                'occursTime': ArticleExtractor.format_timestamp(item.get('occursTime', 0)),
                'contentId': str(item.get('contentId', '')),
                'crawledAt': current_time
            }
            articles.append(article)
        
        return articles
    
    @staticmethod
    def format_timestamp(timestamp: int) -> str:
        """
        将时间戳转换为可读格式
        
        参数:
            timestamp: Unix时间戳(毫秒)
            
        返回:
            格式化的日期时间字符串，格式: "YYYY-MM-DD HH:MM:SS"
        """
        try:

            timestamp_seconds = timestamp / 1000

            dt = datetime.fromtimestamp(timestamp_seconds)

            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except (ValueError, OSError):

            return "1970-01-01 00:00:00"

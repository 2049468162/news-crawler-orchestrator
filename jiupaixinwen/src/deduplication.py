'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
去重管理器模块
"""

import hashlib
from typing import List, Tuple, Set

from src.models import Article


class DeduplicationManager:
    """
    去重管理器
    
    使用URL的MD5哈希值进行去重检查
    """
    
    def __init__(self):
        """初始化去重管理器，创建哈希值集合"""
        self._url_hashes: Set[str] = set()
    
    def calculate_hash(self, url: str) -> str:
        """
        计算URL的MD5哈希值
        
        参数:
            url: 文章URL
            
        返回:
            32位小写MD5哈希字符串
        """

        url_bytes = url.encode('utf-8')

        md5_hash = hashlib.md5(url_bytes)

        return md5_hash.hexdigest()
    
    def is_duplicate(self, url_hash: str) -> bool:
        """
        检查URL哈希是否已存在
        
        参数:
            url_hash: URL的MD5哈希值
            
        返回:
            True表示重复，False表示新文章
        """
        return url_hash in self._url_hashes
    
    def add_hash(self, url_hash: str) -> None:
        """
        将URL哈希添加到集合
        
        参数:
            url_hash: URL的MD5哈希值
        """
        self._url_hashes.add(url_hash)
    
    def filter_duplicates(self, articles: List[Article]) -> Tuple[List[Article], int, int]:
        """
        过滤重复文章
        
        参数:
            articles: 文章列表
            
        返回:
            (新文章列表, 新文章数量, 重复文章数量)
        """
        new_articles = []
        duplicate_count = 0
        
        for article in articles:
            if self.is_duplicate(article.url_hash):
                duplicate_count += 1
            else:
                new_articles.append(article)
                self.add_hash(article.url_hash)
        
        new_count = len(new_articles)
        return new_articles, new_count, duplicate_count

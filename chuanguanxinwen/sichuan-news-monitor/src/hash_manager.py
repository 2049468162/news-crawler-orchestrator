'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""哈希管理器模块"""
import hashlib
from typing import Dict, Any, List, Set


class HashManager:
    """哈希管理器：计算文章哈希值并管理去重"""
    
    def __init__(self):
        """初始化哈希管理器，创建空的已见哈希集合"""
        self.seen_hashes: Set[str] = set()
    
    def compute_hash(self, article: Dict[str, Any]) -> str:
        """
        计算文章的哈希值
        使用字段: news_id, news_title, happen_time
        
        Args:
            article: 文章字典
            
        Returns:
            十六进制哈希字符串
        """
        news_id = article.get('news_id', '')
        news_title = article.get('news_title', '')
        happen_time = article.get('happen_time', '')
        
        hash_input = f"{news_id}_{news_title}_{happen_time}"
        hash_value = hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
        
        return hash_value
    
    def is_duplicate(self, hash_value: str) -> bool:
        """
        检查哈希值是否已存在
        
        Args:
            hash_value: 哈希值
            
        Returns:
            如果哈希值已存在返回True，否则返回False
        """
        return hash_value in self.seen_hashes
    
    def add_hash(self, hash_value: str):
        """
        将哈希值添加到已见集合
        
        Args:
            hash_value: 哈希值
        """
        self.seen_hashes.add(hash_value)

    
    def load_existing_hashes(self, articles: List[Dict[str, Any]]):
        """
        从现有文章列表加载哈希值
        
        Args:
            articles: 文章列表
        """
        for article in articles:
            if 'hash' in article:
                self.seen_hashes.add(article['hash'])
            else:

                hash_value = self.compute_hash(article)
                self.seen_hashes.add(hash_value)
    
    def get_hash_count(self) -> int:
        """
        返回已见哈希的数量
        
        Returns:
            哈希数量
        """
        return len(self.seen_hashes)

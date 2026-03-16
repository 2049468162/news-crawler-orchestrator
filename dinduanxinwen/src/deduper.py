'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
去重器模块
Deduper Module

实现基于哈希值的URL去重功能。
Implements hash-based URL deduplication functionality.
"""

import hashlib
from typing import Set


class HashDeduper:
    """
    哈希去重器
    Hash Deduper
    
    使用MD5哈希值维护已见URL集合，提供快速去重检查功能。
    Maintains a set of seen URLs using MD5 hashes for fast deduplication checks.
    
    Attributes:
        seen_hashes: 已见URL的哈希值集合
                     Set of hashes for seen URLs
    """
    
    def __init__(self):
        """
        初始化HashDeduper
        Initialize HashDeduper
        
        创建一个空的哈希值集合。
        Creates an empty set of hashes.
        """
        self.seen_hashes: Set[str] = set()
    
    def compute_hash(self, url: str) -> str:
        """
        计算URL的MD5哈希值
        Compute MD5 hash of URL
        
        Args:
            url: 要计算哈希值的URL字符串
                 URL string to compute hash for
        
        Returns:
            32位十六进制MD5哈希字符串
            32-character hexadecimal MD5 hash string
        
        Examples:
            >>> deduper = HashDeduper()
            >>> hash_val = deduper.compute_hash("https://example.com")
            >>> len(hash_val)
            32
        """
        return hashlib.md5(url.encode('utf-8')).hexdigest()
    
    def is_duplicate(self, url: str) -> bool:
        """
        检查URL是否已存在（是否重复）
        Check if URL already exists (is duplicate)
        
        Args:
            url: 要检查的URL字符串
                 URL string to check
        
        Returns:
            如果URL已存在返回True，否则返回False
            True if URL already exists, False otherwise
        
        Examples:
            >>> deduper = HashDeduper()
            >>> deduper.is_duplicate("https://example.com")
            False
            >>> deduper.add_hash("https://example.com")
            >>> deduper.is_duplicate("https://example.com")
            True
        """
        url_hash = self.compute_hash(url)
        return url_hash in self.seen_hashes
    
    def add_hash(self, url: str) -> None:
        """
        添加URL的哈希值到已见集合
        Add URL hash to seen set
        
        Args:
            url: 要添加的URL字符串
                 URL string to add
        
        Examples:
            >>> deduper = HashDeduper()
            >>> deduper.add_hash("https://example.com")
            >>> deduper.is_duplicate("https://example.com")
            True
        """
        url_hash = self.compute_hash(url)
        self.seen_hashes.add(url_hash)

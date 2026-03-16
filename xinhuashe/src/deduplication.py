'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Deduplication utilities for Xinhua Data Extractor.
"""

import hashlib
from typing import Set
from src.models import ArticleRecord


def compute_url_hash(url: str) -> str:
    """Computes a hash value for a URL for deduplication.
    
    Args:
        url: The URL to hash.
        
    Returns:
        Hexadecimal hash string (SHA-256).
    """
    return hashlib.sha256(url.encode('utf-8')).hexdigest()


class ArticleDeduplicator:
    """Manages deduplication of articles based on URL hashes."""
    
    def __init__(self):
        """Initializes with an empty hash set."""
        self._hash_set: Set[str] = set()
    
    def is_duplicate(self, article: ArticleRecord) -> bool:
        """Checks if an article is a duplicate based on its URL.
        
        Args:
            article: The article to check.
            
        Returns:
            True if duplicate, False if unique.
        """
        url_hash = compute_url_hash(article.detailurl)
        return url_hash in self._hash_set
    
    def add_article(self, article: ArticleRecord) -> bool:
        """Adds an article to the deduplication set.
        
        Args:
            article: The article to add.
            
        Returns:
            True if added (unique), False if duplicate.
        """
        url_hash = compute_url_hash(article.detailurl)
        if url_hash in self._hash_set:
            return False
        self._hash_set.add(url_hash)
        return True

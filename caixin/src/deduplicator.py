'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
哈希生成和去重模块

负责为文章URL生成哈希值，并检查文章是否已存在。
"""

import hashlib
import logging
from typing import Set, List
from pathlib import Path
import json

from src.extractor import Article

logger = logging.getLogger(__name__)


class Deduplicator:
    """
    去重器类
    
    使用SHA-256哈希值来检查文章是否已存在。
    """
    
    def __init__(self):
        """初始化去重器，创建空的哈希集合"""
        self._hashes: Set[str] = set()
        logger.debug("去重器已初始化，使用空哈希集")
    
    def generate_hash(self, url: str) -> str:
        """
        为URL生成SHA-256哈希值
        
        参数:
            url: 文章URL
            
        返回:
            str: 64位十六进制哈希字符串
            
        示例:
            >>> dedup = Deduplicator()
            >>> hash_val = dedup.generate_hash("https://example.com/article")
            >>> len(hash_val)
            64
        """

        url_bytes = url.encode('utf-8')
        

        hash_obj = hashlib.sha256(url_bytes)
        

        hash_hex = hash_obj.hexdigest()
        
        logger.debug(f"为URL '{url}' 生成哈希: {hash_hex}")
        return hash_hex
    
    def is_duplicate(self, article_hash: str) -> bool:
        """
        检查文章是否已存在
        
        参数:
            article_hash: 文章的哈希值
            
        返回:
            bool: True表示重复，False表示新文章
            
        示例:
            >>> dedup = Deduplicator()
            >>> hash_val = "abc123"
            >>> dedup.is_duplicate(hash_val)
            False
            >>> dedup.add_hash(hash_val)
            >>> dedup.is_duplicate(hash_val)
            True
        """
        is_dup = article_hash in self._hashes
        
        if is_dup:
            logger.debug(f"哈希 {article_hash} 是重复的")
        else:
            logger.debug(f"哈希 {article_hash} 是新的")
            
        return is_dup
    
    def add_hash(self, article_hash: str):
        """
        将新文章的哈希值添加到集合
        
        参数:
            article_hash: 文章的哈希值
            
        示例:
            >>> dedup = Deduplicator()
            >>> dedup.add_hash("abc123")
            >>> len(dedup._hashes)
            1
        """
        self._hashes.add(article_hash)
        logger.debug(f"已添加哈希 {article_hash} 到去重器（总数: {len(self._hashes)}）")
    
    def load_existing_hashes(self, storage_path: str):
        """
        从存储文件加载已有的哈希值
        
        参数:
            storage_path: JSON存储文件路径
            
        异常:
            FileNotFoundError: 如果文件不存在（会被捕获并记录）
            json.JSONDecodeError: 如果JSON格式无效（会被捕获并记录）
            
        示例:
            >>> dedup = Deduplicator()
            >>> dedup.load_existing_hashes("data/articles.json")
        """
        path = Path(storage_path)
        

        if not path.exists():
            logger.info(f"存储文件 {storage_path} 不存在，从空哈希集开始")
            return
        
        try:

            with open(path, 'r', encoding='utf-8') as f:
                articles_data = json.load(f)
            

            if not isinstance(articles_data, list):
                logger.warning(f"存储文件 {storage_path} 不包含列表，从空哈希集开始")
                return
            

            loaded_count = 0
            for article_dict in articles_data:
                if isinstance(article_dict, dict) and 'hash' in article_dict:
                    self._hashes.add(article_dict['hash'])
                    loaded_count += 1
                else:
                    logger.warning(f"存储文件中的无效文章数据: {article_dict}")
            
            logger.info(f"已从 {storage_path} 加载 {loaded_count} 个现有哈希值")
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from {storage_path}: {e}")
            logger.info("Starting with empty hash set")
        except Exception as e:
            logger.error(f"Unexpected error loading hashes from {storage_path}: {e}")
            logger.info("Starting with empty hash set")
    
    def get_hash_count(self) -> int:
        """
        获取当前存储的哈希值数量
        
        返回:
            int: 哈希值数量
        """
        return len(self._hashes)
    
    def clear(self):
        """清空所有哈希值（主要用于测试）"""
        self._hashes.clear()
        logger.debug("Cleared all hashes from deduplicator")

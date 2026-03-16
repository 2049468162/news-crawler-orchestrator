'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
去重器模块

使用哈希值判断文章是否已被爬取
"""

import hashlib
from typing import Set


class Deduplicator:
    """去重器类，使用URL哈希值进行去重"""
    
    def __init__(self):
        """初始化去重器，创建空的哈希集合"""
        self._seen_hashes: Set[str] = set()
    
    def is_duplicate(self, url: str) -> bool:
        """
        检查URL是否已存在
        
        参数:
            url: 文章URL
            
        返回:
            True表示重复，False表示新文章
        """
        url_hash = self._hash_url(url)
        return url_hash in self._seen_hashes
    
    def add(self, url: str) -> None:
        """
        将URL添加到已知集合
        
        参数:
            url: 文章URL
        """
        url_hash = self._hash_url(url)
        self._seen_hashes.add(url_hash)
    
    def _hash_url(self, url: str) -> str:
        """
        计算URL的哈希值
        
        参数:
            url: 文章URL
            
        返回:
            URL的MD5哈希值(十六进制字符串)
        """

        url_bytes = url.encode('utf-8')

        hash_obj = hashlib.md5(url_bytes)

        return hash_obj.hexdigest()

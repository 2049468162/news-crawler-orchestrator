'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""去重器模块"""
import hashlib
import json
import os
from typing import Set


class Deduplicator:
    """去重器，使用哈希值检测和过滤重复文章"""
    
    def __init__(self, hash_file: str):
        """
        初始化去重器
        
        参数:
            hash_file: 存储哈希值的文件路径
        """
        self.hash_file = hash_file
        self.hashes: Set[str] = self.load_hashes()
    
    def load_hashes(self) -> Set[str]:
        """
        从文件加载已存在的哈希值
        
        返回:
            哈希值集合
        """
        if not os.path.exists(self.hash_file):
            return set()
        
        try:
            with open(self.hash_file, 'r', encoding='utf-8') as f:
                hash_list = json.load(f)
                return set(hash_list)
        except (json.JSONDecodeError, IOError):
            return set()
    
    def calculate_hash(self, url: str) -> str:
        """
        计算URL的哈希值
        
        参数:
            url: 文章URL
            
        返回:
            MD5哈希值（十六进制字符串）
        """
        return hashlib.md5(url.encode('utf-8')).hexdigest()
    
    def is_duplicate(self, url_hash: str) -> bool:
        """
        检查哈希值是否已存在
        
        参数:
            url_hash: URL的哈希值
            
        返回:
            True表示重复，False表示新文章
        """
        return url_hash in self.hashes
    
    def add_hash(self, url_hash: str):
        """
        添加新的哈希值到集合
        
        参数:
            url_hash: URL的哈希值
        """
        self.hashes.add(url_hash)
    
    def save_hashes(self):
        """将哈希值集合保存到文件"""
        try:
            with open(self.hash_file, 'w', encoding='utf-8') as f:
                json.dump(list(self.hashes), f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"警告：无法保存哈希文件 ({e})")

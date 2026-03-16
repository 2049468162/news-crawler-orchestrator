'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
去重器模块 - 使用哈希算法识别重复文章
"""
import hashlib
import json
import os


class Deduplicator:
    """文章去重器"""
    
    def __init__(self, hash_algorithm: str = "sha256"):
        """
        初始化去重器
        
        参数:
            hash_algorithm: 哈希算法（md5或sha256）
        """
        self.hash_algorithm = hash_algorithm.lower()
        if self.hash_algorithm not in ["md5", "sha256"]:
            raise ValueError(f"不支持的哈希算法: {hash_algorithm}，仅支持md5或sha256")
        

        self.known_hashes = set()
    
    def compute_hash(self, url: str) -> str:
        """
        计算URL的哈希值
        
        参数:
            url: 文章URL
        
        返回:
            哈希值字符串
        """

        url_bytes = url.encode('utf-8')
        

        if self.hash_algorithm == "md5":
            hash_obj = hashlib.md5(url_bytes)
        else:
            hash_obj = hashlib.sha256(url_bytes)
        
        return hash_obj.hexdigest()
    
    def is_duplicate(self, url_hash: str) -> bool:
        """
        检查哈希值是否已存在
        
        参数:
            url_hash: URL的哈希值
        
        返回:
            True表示重复，False表示新文章
        """
        return url_hash in self.known_hashes
    
    def add_hash(self, url_hash: str) -> None:
        """
        添加哈希值到已知集合
        
        参数:
            url_hash: URL的哈希值
        """
        self.known_hashes.add(url_hash)
    
    def load_existing_hashes(self, file_path: str) -> None:
        """
        从JSON文件加载已存在的哈希值
        
        参数:
            file_path: JSON文件路径
        """
        if not os.path.exists(file_path):
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        article = json.loads(line)
                        if 'hash' in article:
                            self.known_hashes.add(article['hash'])
                    except json.JSONDecodeError:

                        continue
        except Exception as e:

            pass

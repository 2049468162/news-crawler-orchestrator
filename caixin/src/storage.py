'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
JSON存储模块

负责将文章数据持久化到JSON文件，支持加载、保存和追加操作。
"""

import json
import os
import tempfile
from typing import List
from pathlib import Path
from src.extractor import Article


class JSONStorage:
    """JSON存储管理器"""
    
    def __init__(self, file_path: str):
        """
        初始化存储
        
        参数:
            file_path: JSON文件路径
        """
        self.file_path = file_path
        self._ensure_directory()
    
    def _ensure_directory(self):
        """确保存储目录存在"""
        directory = os.path.dirname(self.file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
    
    def load_articles(self) -> List[Article]:
        """
        从文件加载所有文章
        
        返回:
            List[Article]: 文章列表
        """
        if not os.path.exists(self.file_path):
            return []
        
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return [Article.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, TypeError) as e:

            return []
    
    def save_articles(self, articles: List[Article]):
        """
        保存文章列表到文件（覆盖模式）
        
        参数:
            articles: 要保存的文章列表
        """
        self._ensure_directory()
        

        data = [article.to_dict() for article in articles]
        

        directory = os.path.dirname(self.file_path) or '.'
        fd, temp_path = tempfile.mkstemp(dir=directory, suffix='.json')
        
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            

            os.replace(temp_path, self.file_path)
        except Exception as e:

            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise
    
    def append_articles(self, new_articles: List[Article]):
        """
        追加新文章到文件
        
        参数:
            new_articles: 新文章列表
        """

        existing_articles = self.load_articles()
        

        all_articles = existing_articles + new_articles
        self.save_articles(all_articles)

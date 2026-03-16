'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
存储管理器模块
Storage Manager Module

实现文章数据的JSON存储和去重管理功能。
Implements JSON storage and deduplication management for article data.
"""

import json
import os
from typing import List, Dict, Any
from src.models import Article
from src.deduper import HashDeduper


class StorageManager:
    """
    存储管理器
    Storage Manager
    
    负责将文章数据保存为JSON格式，并集成去重功能。
    Responsible for saving article data in JSON format with integrated deduplication.
    
    Attributes:
        output_file: JSON输出文件路径
                     JSON output file path
        deduper: 哈希去重器实例
                 Hash deduper instance
    """
    
    def __init__(self, output_file: str, deduper: HashDeduper):
        """
        初始化StorageManager
        Initialize StorageManager
        
        Args:
            output_file: JSON输出文件路径
                        JSON output file path
            deduper: 哈希去重器实例
                    Hash deduper instance
        """
        self.output_file = output_file
        self.deduper = deduper
    
    def load_existing_data(self) -> List[Dict[str, Any]]:
        """
        加载现有的JSON数据并初始化去重器
        Load existing JSON data and initialize deduper
        
        如果文件不存在，返回空列表。
        If file doesn't exist, returns empty list.
        
        如果文件存在但格式错误，记录错误并返回空列表。
        If file exists but has invalid format, logs error and returns empty list.
        
        Returns:
            文章数据字典列表
            List of article data dictionaries
        
        Examples:
            >>> deduper = HashDeduper()
            >>> storage = StorageManager("data/articles.json", deduper)
            >>> articles = storage.load_existing_data()
            >>> isinstance(articles, list)
            True
        """


        if not os.path.exists(self.output_file):
            return []
        
        try:


            with open(self.output_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            


            if not isinstance(data, list):
                print(f"警告：JSON文件格式错误，期望列表但得到 {type(data).__name__}")
                return []
            


            for article_dict in data:
                if isinstance(article_dict, dict) and 'url' in article_dict:
                    self.deduper.add_hash(article_dict['url'])
            
            return data
        
        except json.JSONDecodeError as e:
            print(f"错误：无法解析JSON文件 {self.output_file}: {e}")
            return []
        
        except Exception as e:
            print(f"错误：读取文件 {self.output_file} 时发生异常: {e}")
            return []
    
    def save_article(self, article: Article) -> bool:
        """
        保存单篇文章（检查去重）
        Save single article (with deduplication check)
        
        如果文章URL已存在（重复），则跳过保存并返回False。
        If article URL already exists (duplicate), skips saving and returns False.
        
        如果文章是新的，则添加到JSON文件并返回True。
        If article is new, adds to JSON file and returns True.
        
        Args:
            article: 要保存的文章对象
                    Article object to save
        
        Returns:
            如果保存成功返回True，如果是重复文章返回False
            True if saved successfully, False if duplicate article
        
        Examples:
            >>> deduper = HashDeduper()
            >>> storage = StorageManager("data/test.json", deduper)
            >>> article = Article(
            ...     title="测试",
            ...     url="https://example.com/1",
            ...     publish_time="2026-01-29",
            ...     source="测试",
            ...     url_hash="abc123"
            ... )
            >>> storage.save_article(article)
            True
            >>> storage.save_article(article)
            False
        """


        if self.deduper.is_duplicate(article.url):
            return False
        


        existing_data = self.load_existing_data()
        


        existing_data.append(article.to_dict())
        


        try:


            os.makedirs(os.path.dirname(self.output_file) or '.', exist_ok=True)
            


            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)
            


            self.deduper.add_hash(article.url)
            
            return True
        
        except Exception as e:
            print(f"错误：保存文章到 {self.output_file} 时发生异常: {e}")
            return False
    
    def save_articles_batch(self, articles: List[Article]) -> int:
        """
        批量保存文章
        Save articles in batch
        
        遍历文章列表，跳过重复的文章，只保存新文章。
        Iterates through article list, skips duplicates, saves only new articles.
        
        Args:
            articles: 要保存的文章对象列表
                     List of article objects to save
        
        Returns:
            实际保存的文章数量（不包括重复的）
            Number of articles actually saved (excluding duplicates)
        
        Examples:
            >>> deduper = HashDeduper()
            >>> storage = StorageManager("data/test.json", deduper)
            >>> articles = [
            ...     Article("标题1", "https://example.com/1", "2026-01-29", "测试", "hash1"),
            ...     Article("标题2", "https://example.com/2", "2026-01-29", "测试", "hash2")
            ... ]
            >>> storage.save_articles_batch(articles)
            2
        """
        saved_count = 0
        


        existing_data = self.load_existing_data()
        


        new_articles = []
        for article in articles:
            if not self.deduper.is_duplicate(article.url):
                new_articles.append(article)
                self.deduper.add_hash(article.url)
        


        if not new_articles:
            return 0
        


        for article in new_articles:
            existing_data.append(article.to_dict())
        


        try:


            os.makedirs(os.path.dirname(self.output_file) or '.', exist_ok=True)
            


            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, ensure_ascii=False, indent=2)
            
            saved_count = len(new_articles)
        
        except Exception as e:
            print(f"错误：批量保存文章到 {self.output_file} 时发生异常: {e}")
            return 0
        
        return saved_count

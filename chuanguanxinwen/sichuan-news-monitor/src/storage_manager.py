'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""存储管理器模块"""
import json
import os
import tempfile
from typing import Dict, Any, List


class StorageManager:
    """存储管理器：管理文章的JSON持久化"""
    
    def __init__(self, output_file: str):
        """
        初始化存储管理器，指定输出文件路径
        
        Args:
            output_file: 输出文件路径
        """
        self.output_file = output_file
        self.articles: List[Dict[str, Any]] = []
    
    def load_existing_articles(self) -> List[Dict[str, Any]]:
        """
        加载现有文章（如果文件存在）
        
        Returns:
            文章列表，文件不存在时返回空列表
        """
        if not os.path.exists(self.output_file):
            return []
        
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                articles = json.load(f)
                self.articles = articles if isinstance(articles, list) else []
                return self.articles
        except (json.JSONDecodeError, IOError):
            return []
    
    def save_article(self, article: Dict[str, Any], hash_value: str):
        """
        保存单个文章到JSON文件
        
        Args:
            article: 包含所有字段的文章字典
            hash_value: 计算的哈希值
        """

        if not self._validate_article(article):
            raise ValueError("文章缺少必需字段")
        

        import datetime
        

        timestamp_ms = article.get('happen_time', 0)
        readable_time = datetime.datetime.fromtimestamp(
            timestamp_ms / 1000
        ).strftime('%Y-%m-%d %H:%M:%S')
        
        article_with_hash = {
            'title': article.get('news_title', ''),
            'time': readable_time,
            'timestamp': timestamp_ms,
            'comment_count': article.get('reply_count', 0),
            'like_count': article.get('praise_count', 0),
            'hash': hash_value
        }

        

        self.articles.append(article_with_hash)
        

        self._atomic_write(self.articles)
    
    def _atomic_write(self, articles: List[Dict[str, Any]]):
        """
        使用原子操作写入JSON文件
        
        Args:
            articles: 文章列表
        """

        dir_name = os.path.dirname(self.output_file) or '.'
        with tempfile.NamedTemporaryFile(
            mode='w',
            encoding='utf-8',
            dir=dir_name,
            delete=False,
            suffix='.tmp'
        ) as temp_file:
            json.dump(articles, temp_file, ensure_ascii=False, indent=2)
            temp_path = temp_file.name
        

        try:
            os.replace(temp_path, self.output_file)
        except Exception:

            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise
    
    def _validate_article(self, article: Dict[str, Any]) -> bool:
        """
        验证文章包含所有必需字段
        
        Args:
            article: 文章字典
            
        Returns:
            如果包含所有必需字段返回True，否则返回False
        """

        required_fields = ['news_title', 'happen_time']
        
        return all(field in article for field in required_fields)

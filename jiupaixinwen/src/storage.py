'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
存储管理器模块
"""

import json
import logging
from typing import List
from pathlib import Path

from src.models import Article


class StorageManager:
    """
    存储管理器
    
    负责将文章数据保存到JSON文件
    """
    
    def __init__(self, output_file: str = "jiupai_shiping_data.json", logger: logging.Logger = None):
        """
        初始化存储管理器
        
        参数:
            output_file: 输出文件路径
            logger: 日志记录器
        """
        self.output_file = output_file
        self.logger = logger
    
    def load_existing_data(self) -> dict:
        """
        加载现有的JSON数据
        
        返回:
            现有数据字典，如果文件不存在返回空结构
        """
        try:
            if Path(self.output_file).exists():
                with open(self.output_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:

                return {
                    "category": "九派时评",
                    "articles": []
                }
        except Exception as e:
            if self.logger:
                self.logger.error(f"加载现有数据失败：{str(e)}")
            return {
                "category": "九派时评",
                "articles": []
            }
    
    def save_articles(self, articles: List[Article]) -> bool:
        """
        保存文章到JSON文件
        
        参数:
            articles: 要保存的文章列表
            
        返回:
            True表示保存成功，False表示失败
        """
        try:

            data = self.load_existing_data()
            

            for article in articles:
                article_dict = {
                    "title": article.title,
                    "url": article.url,
                    "time": article.time,
                    "url_hash": article.url_hash,
                    "category": article.category
                }
                data["articles"].append(article_dict)
            

            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            if self.logger:
                self.logger.info(f"数据已保存到文件：{self.output_file}")
            
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"文件保存失败：{str(e)}")
            return False

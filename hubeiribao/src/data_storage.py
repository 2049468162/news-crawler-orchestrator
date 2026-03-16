'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""数据存储器模块"""
import json
import os
import shutil
import tempfile
from typing import List, Dict
from src.data_processor import Article


class DataStorage:
    """数据存储器，负责将文章数据持久化到JSON文件"""
    
    def __init__(self, output_file: str):
        """
        初始化数据存储器
        
        参数:
            output_file: 输出JSON文件路径
        """
        self.output_file = output_file
    
    def load_existing_data(self) -> List[Dict]:
        """
        加载现有的JSON数据
        
        返回:
            文章数据列表
        """
        if not os.path.exists(self.output_file):
            return []
        
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    
    def save_articles(self, articles: List[Article]) -> int:
        """
        保存文章列表到JSON文件
        
        参数:
            articles: 要保存的文章列表
            
        返回:
            成功保存的文章数量
            
        异常:
            IOError: 文件写入失败
        """
        if not articles:
            return 0
        

        existing_data = self.load_existing_data()
        

        for article in articles:
            existing_data.append(article.to_dict())
        

        self._atomic_write(existing_data)
        
        return len(articles)
    
    def _atomic_write(self, data: List[Dict]):
        """
        原子写入JSON文件
        使用临时文件+重命名的方式确保数据完整性
        
        参数:
            data: 要写入的数据
        """

        temp_fd, temp_path = tempfile.mkstemp(suffix='.json', text=True)
        
        try:
            with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            

            shutil.move(temp_path, self.output_file)
        except Exception as e:

            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise IOError(f"文件写入失败: {e}")
    
    def backup_file(self):
        """备份当前JSON文件"""
        if os.path.exists(self.output_file):
            backup_path = f"{self.output_file}.backup"
            shutil.copy2(self.output_file, backup_path)

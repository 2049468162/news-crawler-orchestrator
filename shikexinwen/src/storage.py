'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
存储模块

将文章数据持久化到JSON文件
"""

import json
import os
from typing import Dict, List, Any


class StorageModule:
    """存储模块类，负责将数据持久化到JSON文件"""
    
    def __init__(self, filepath: str):
        """
        初始化存储模块
        
        参数:
            filepath: JSON文件路径
        """
        self.filepath = filepath

        directory = os.path.dirname(filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def save_article(self, article: Dict[str, Any]) -> bool:
        """
        保存单篇文章到JSON文件
        
        参数:
            article: 文章数据字典
            
        返回:
            True表示保存成功，False表示失败
        """
        try:

            existing_articles = self.load_existing_articles()
            

            existing_articles.append(article)
            

            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(existing_articles, f, ensure_ascii=False, indent=2)
            
            return True
        except (IOError, OSError) as e:

            print(f"文件写入失败: {e}")
            return False
        except Exception as e:

            print(f"保存文章时发生错误: {e}")
            return False
    
    def load_existing_articles(self) -> List[Dict[str, Any]]:
        """
        加载已存在的文章数据
        
        返回:
            文章列表，如果文件不存在返回空列表
        """

        if not os.path.exists(self.filepath):
            return []
        
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

                if isinstance(data, list):
                    return data
                else:
                    return []
        except json.JSONDecodeError:

            print(f"JSON文件格式错误: {self.filepath}")
            return []
        except (IOError, OSError):

            return []

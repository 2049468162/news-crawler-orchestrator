'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
数据存储器模块 - 将文章数据持久化到JSON文件
"""
import json
import os
import time


class DataStorage:
    """文章数据存储器"""
    
    def __init__(self, file_path: str):
        """
        初始化数据存储器
        
        参数:
            file_path: 输出文件路径
        """
        self.file_path = file_path
        

        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def save_article(self, article: dict) -> bool:
        """
        保存单篇文章到JSON文件
        
        参数:
            article: 文章数据字典，包含title、url、time、hash
        
        返回:
            True表示保存成功，False表示失败
        """
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:

                with open(self.file_path, 'a', encoding='utf-8') as f:
                    json_line = json.dumps(article, ensure_ascii=False)
                    f.write(json_line + '\n')
                return True
            except Exception as e:
                retry_count += 1
                if retry_count >= max_retries:

                    return False

                time.sleep(0.1 * retry_count)
        
        return False
    
    def load_articles(self) -> list:
        """
        从JSON文件加载所有文章
        
        返回:
            文章列表
        """
        if not os.path.exists(self.file_path):
            return []
        
        articles = []
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        article = json.loads(line)
                        articles.append(article)
                    except json.JSONDecodeError:

                        continue
        except Exception as e:

            return []
        
        return articles

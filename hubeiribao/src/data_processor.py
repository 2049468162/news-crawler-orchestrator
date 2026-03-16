'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""数据处理器模块"""
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict


@dataclass
class Article:
    """文章数据类"""
    title: str
    url: str
    publish_time: str
    source: str
    url_hash: str
    
    def to_dict(self) -> Dict:
        """
        转换为字典格式
        
        返回:
            文章数据字典
        """
        return asdict(self)


class DataProcessor:
    """数据处理器，负责解析API响应并提取文章信息"""
    
    def __init__(self, logger=None):
        """
        初始化数据处理器
        
        参数:
            logger: 日志记录器实例（可选）
        """
        self.logger = logger
    
    def parse_response(self, response_data: Dict) -> List[Article]:
        """
        解析API响应数据
        
        参数:
            response_data: API返回的JSON数据
            
        返回:
            文章对象列表
            
        异常:
            KeyError: 响应数据格式不正确
        """
        articles = []
        
        try:
            content_list = response_data["data"]["list"]
        except KeyError as e:
            if self.logger:
                self.logger.error(f"响应数据格式错误，缺少字段: {e}")
            raise
        
        for item in content_list:
            article = self.extract_article(item)
            if article:
                articles.append(article)
        
        return articles
    
    def extract_article(self, item: Dict) -> Optional[Article]:
        """
        从单个文章对象中提取数据
        
        参数:
            item: list中的单个文章对象
            
        返回:
            Article对象，如果必需字段缺失则返回None
        """

        required_fields = ["title", "pcUrl", "publishTime"]
        for field in required_fields:
            if field not in item or not item[field]:
                if self.logger:
                    self.logger.warning(f"文章缺少必需字段 {field}，跳过该文章")
                return None
        

        title = item["title"]
        url = item["pcUrl"]
        publish_time = item["publishTime"]
        source = "东湖评论"
        

        url_hash = ""
        
        return Article(
            title=title,
            url=url,
            publish_time=publish_time,
            source=source,
            url_hash=url_hash
        )

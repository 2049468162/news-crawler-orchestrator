'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
数据模型模块
Data Models Module

定义了爬虫系统的核心数据结构，包括栏目配置和文章数据模型。
Defines core data structures for the crawler system, including column configuration and article data models.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import hashlib


@dataclass
class ColumnConfig:
    """
    栏目配置数据类
    Column Configuration Data Class
    
    存储新闻栏目的配置信息，包括栏目名称、目标ID和API基础URL。
    Stores configuration information for news columns, including column name, target ID, and API base URL.
    
    Attributes:
        name: 栏目名称（豫论场/顶端快评/今豫网言）
              Column name (Yulunchang/Dingduan Kuaiping/Jinyu Wangyan)
        target_id: API target参数，用于标识不同栏目
                   API target parameter to identify different columns
        base_url: API基础URL
                  API base URL
    """
    name: str
    target_id: str
    base_url: str






YULUNCHANG = ColumnConfig(
    name="豫论场",
    target_id="292003",
    base_url="https://swnews.dingxinwen.com/api/user/targetNews"
)


DINGDUAN_KUAIPING = ColumnConfig(
    name="顶端快评",
    target_id="291412",
    base_url="https://swnews.dingxinwen.com/api/user/targetNews"
)


JINYU_WANGYAN = ColumnConfig(
    name="今豫网言",
    target_id="1696451",
    base_url="https://swnews.dingxinwen.com/api/user/targetNews"
)



ALL_COLUMNS = [YULUNCHANG, DINGDUAN_KUAIPING, JINYU_WANGYAN]


@dataclass
class Article:
    """
    文章数据模型
    Article Data Model
    
    表示从新闻栏目抓取的单篇文章数据。
    Represents a single article data crawled from news columns.
    
    Attributes:
        title: 文章标题
               Article title
        url: 文章链接
             Article URL
        publish_time: 发布时间
                      Publish time
        source: 来源栏目
                Source column
        url_hash: URL的MD5哈希值，用于去重
                  MD5 hash of URL for deduplication
    """
    title: str
    url: str
    publish_time: str
    source: str
    url_hash: str
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any], source: str) -> 'Article':
        """
        从API响应数据构建Article对象
        Build Article object from API response data
        
        Args:
            data: API返回的单篇文章数据字典
                  Dictionary of single article data from API response
            source: 来源栏目名称
                    Source column name
        
        Returns:
            Article对象
            Article object
        
        Raises:
            KeyError: 如果缺少必需字段
                      If required fields are missing
            ValueError: 如果字段值无效
                        If field values are invalid
        """


        title = data.get('n_title', '').strip()
        encode_id = data.get('encode_id', '').strip()
        publish_time = data.get('n_create_time', '').strip()
        


        if not title:
            raise ValueError("文章标题不能为空 (Article title cannot be empty)")
        if not encode_id:
            raise ValueError("encode_id不能为空 (encode_id cannot be empty)")
        if not publish_time:
            raise ValueError("发布时间不能为空 (Publish time cannot be empty)")
        


        url = f"https://www.topnews.cn/news/{encode_id}"
        


        url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()
        
        return cls(
            title=title,
            url=url,
            publish_time=publish_time,
            source=source,
            url_hash=url_hash
        )
    
    def to_dict(self) -> Dict[str, str]:
        """
        将Article对象转换为字典，用于JSON序列化
        Convert Article object to dictionary for JSON serialization
        
        Returns:
            包含所有文章字段的字典
            Dictionary containing all article fields
        """
        return {
            'title': self.title,
            'url': self.url,
            'publish_time': self.publish_time,
            'source': self.source,
            'url_hash': self.url_hash
        }

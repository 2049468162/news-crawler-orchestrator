'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
文章数据提取模块

负责从API响应中提取文章数据，并定义Article数据模型和CrawlResult数据模型。
"""

import logging
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


@dataclass
class Article:
    """
    文章数据模型
    
    属性:
        url: 文章URL
        title: 文章标题
        time: 发布时间（Unix时间戳）
        hash: URL的SHA-256哈希值
    """
    url: str
    title: str
    time: int
    hash: str
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        返回:
            dict: 包含文章数据的字典
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Article':
        """
        从字典创建Article实例
        
        参数:
            data: 包含文章数据的字典
            
        返回:
            Article: 文章对象
            
        异常:
            KeyError: 如果字典缺少必需的字段
            TypeError: 如果字段类型不正确
        """
        return cls(
            url=data['url'],
            title=data.get('title', ''),
            time=data['time'],
            hash=data['hash']
        )


@dataclass
class CrawlResult:
    """
    爬取结果数据模型
    
    属性:
        success: 是否成功
        total_fetched: 获取的文章总数
        new_articles: 新增文章数
        duplicates: 重复文章数
        errors: 错误信息列表
        timestamp: 执行时间戳
    """
    success: bool
    total_fetched: int
    new_articles: int
    duplicates: int
    errors: List[str] = field(default_factory=list)
    timestamp: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        返回:
            dict: 包含爬取结果数据的字典
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CrawlResult':
        """
        从字典创建CrawlResult实例
        
        参数:
            data: 包含爬取结果数据的字典
            
        返回:
            CrawlResult: 爬取结果对象
            
        异常:
            KeyError: 如果字典缺少必需的字段
            TypeError: 如果字段类型不正确
        """
        return cls(
            success=data['success'],
            total_fetched=data['total_fetched'],
            new_articles=data['new_articles'],
            duplicates=data['duplicates'],
            errors=data.get('errors', []),
            timestamp=data.get('timestamp', 0)
        )



class ArticleExtractor:
    """文章数据提取器，从API响应中提取文章信息"""
    
    def __init__(self, hash_generator=None):
        """
        初始化提取器
        
        参数:
            hash_generator: 哈希生成器（可选，用于生成文章哈希值）
        """
        self.hash_generator = hash_generator
    
    def extract_articles(self, api_response: Dict[str, Any]) -> List[Article]:
        """
        从API响应中提取文章列表
        
        参数:
            api_response: API返回的JSON数据
            
        返回:
            List[Article]: 文章对象列表
        """
        articles = []
        

        if not isinstance(api_response, dict):
            logger.warning("API响应不是字典类型")
            return articles
        

        data = api_response.get('data', {})
        

        if isinstance(data, dict):

            data = data.get('list', [])
        
        if not isinstance(data, list):
            logger.warning("API响应的 'data.list' 字段不是列表类型")
            return articles
        

        for item in data:
            if not isinstance(item, dict):
                logger.warning(f"文章项不是字典类型: {item}")
                continue
            

            if self._validate_article_data(item):
                try:
                    url = item['web_url']
                    title = item['title']
                    time = int(item['time'])
                    

                    if self.hash_generator:
                        hash_val = self.hash_generator.generate_hash(url)
                    else:

                        import hashlib
                        hash_val = hashlib.sha256(url.encode('utf-8')).hexdigest()
                    
                    article = Article(url=url, title=title, time=time, hash=hash_val)
                    articles.append(article)
                    
                except (KeyError, TypeError, ValueError) as e:
                    logger.warning(f"提取文章数据失败: {e}")
                    continue
        
        logger.info(f"从API响应中提取了 {len(articles)} 篇文章")
        return articles
    
    def _validate_article_data(self, article_dict: Dict[str, Any]) -> bool:
        """
        验证文章数据的完整性
        
        参数:
            article_dict: 文章数据字典
            
        返回:
            bool: True表示数据有效，False表示无效
        """

        if 'web_url' not in article_dict:
            logger.warning("文章缺少 'web_url' 字段")
            return False
        
        if 'title' not in article_dict:
            logger.warning("文章缺少 'title' 字段")
            return False
        
        if 'time' not in article_dict:
            logger.warning("文章缺少 'time' 字段")
            return False
        
        url = article_dict['web_url']
        title = article_dict['title']
        time = article_dict['time']
        

        if not isinstance(url, str):
            logger.warning(f"无效的URL类型: {type(url)}")
            return False
        
        if not (url.startswith('http://') or url.startswith('https://')):
            logger.warning(f"无效的URL格式（必须以 http:// 或 https:// 开头）: {url}")
            return False
        

        if not isinstance(title, str):
            logger.warning(f"无效的标题类型: {type(title)}")
            return False
        
        if not title.strip():
            logger.warning("标题为空")
            return False
        


        if isinstance(time, float):
            logger.warning(f"无效的时间类型（不接受浮点数）: {time}")
            return False
        
        try:
            time_int = int(time)
            if time_int <= 0:
                logger.warning(f"无效的时间值（必须为正数）: {time_int}")
                return False
        except (ValueError, TypeError):
            logger.warning(f"无效的时间格式（无法转换为整数）: {time}")
            return False
        
        return True

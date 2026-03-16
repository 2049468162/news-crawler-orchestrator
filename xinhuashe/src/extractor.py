'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Article extraction utilities for Xinhua Data Extractor.
"""

import logging
from typing import Dict, Optional
from src.models import ArticleRecord

logger = logging.getLogger(__name__)


def extract_article_fields(article_data: Dict) -> Optional[ArticleRecord]:
    """Extracts required fields from an article dictionary.
    
    Args:
        article_data: Dictionary containing article information.
        
    Returns:
        ArticleRecord if all required fields present, None otherwise.
    """
    required_fields = ['detailurl', 'topic', 'releasedate']
    

    for field in required_fields:
        if field not in article_data or article_data[field] is None:
            logger.warning(f"文章数据中缺少必需字段 '{field}'")
            return None
    

    detailurl = str(article_data['detailurl'])
    topic = str(article_data['topic'])
    releasedate = str(article_data['releasedate'])
    

    return ArticleRecord(
        detailurl=detailurl,
        topic=topic,
        releasedate=releasedate
    )

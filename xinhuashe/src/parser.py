'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Response parsing utilities for Xinhua Data Extractor.
"""

import gzip
import json
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def decode_response(content: bytes) -> str:
    """Decodes response content, handling gzip compression if present.
    
    Args:
        content: Raw bytes from response file.
        
    Returns:
        Decoded string content.
        
    Raises:
        ValueError: If content cannot be decoded.
    """

    try:
        decompressed = gzip.decompress(content)
        decoded = decompressed.decode('utf-8')
        logger.debug("成功解压gzip内容")
        return decoded
    except (gzip.BadGzipFile, OSError):

        logger.debug("内容不是gzip压缩，作为纯文本处理")
        pass
    

    try:
        decoded = content.decode('utf-8')
        return decoded
    except UnicodeDecodeError as e:
        logger.error(f"解码内容失败: {e}")
        raise ValueError(f"无法解码内容: {e}")


def parse_json_response(content: str) -> Optional[Dict]:
    """Parses JSON content into a dictionary.
    
    Args:
        content: JSON string content.
        
    Returns:
        Parsed dictionary object, or None if parsing fails.
        
    Raises:
        json.JSONDecodeError: If content is not valid JSON.
    """
    try:

        json_start = content.find('{')
        if json_start == -1:
            logger.error("内容中未找到JSON对象")
            return None
        
        json_content = content[json_start:]
        data = json.loads(json_content)
        logger.debug("成功解析JSON内容")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"JSON解析失败: {e}")
        return None


def extract_news_list(response_data: Dict) -> List[Dict]:
    """Extracts the newsList array from response data.
    
    Args:
        response_data: Parsed response dictionary.
        
    Returns:
        List of article dictionaries, empty list if newsList not found.
    """
    if not response_data:
        return []
    


    data = response_data.get('data', {})
    news_list = data.get('newsList', [])
    
    if not news_list:
        logger.warning("响应数据中未找到newsList")
        return []
    
    logger.debug(f"从newsList中提取了 {len(news_list)} 篇文章")
    return news_list

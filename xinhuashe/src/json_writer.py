'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
JSON output utilities for Xinhua Data Extractor.
"""

import json
import logging
from typing import List
from src.models import ArticleRecord

logger = logging.getLogger(__name__)


def write_json_output(articles: List[ArticleRecord], output_path: str) -> None:
    """Writes article records to a JSON file.
    
    Args:
        articles: List of article records to write.
        output_path: Path to the output JSON file.
        
    Raises:
        IOError: If the file cannot be written.
    """
    try:

        articles_data = [article.to_dict() for article in articles]
        

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(
                articles_data,
                f,
                ensure_ascii=False,
                indent=2
            )
        
        logger.info(f"成功将 {len(articles)} 篇文章写入 {output_path}")
    except Exception as e:
        logger.error(f"写入JSON输出到 {output_path} 时出错: {e}")
        raise IOError(f"无法写入JSON输出: {e}")

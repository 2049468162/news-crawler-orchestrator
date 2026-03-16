'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Main orchestrator for Xinhua Data Extractor.
"""

import logging
from typing import Dict, List
from src.models import ArticleRecord, ProcessingStatistics
from src.file_handler import discover_response_files, read_file_content
from src.parser import decode_response, parse_json_response, extract_news_list
from src.extractor import extract_article_fields
from src.deduplication import ArticleDeduplicator
from src.json_writer import write_json_output

logger = logging.getLogger(__name__)


def process_xinhua_data(
    folder_path: str = "新华社数据",
    output_file: str = "extracted_articles.json"
) -> Dict[str, int]:
    """Main entry point for the data extraction process.
    
    Args:
        folder_path: Path to folder containing response files.
        output_file: Path to output JSON file.
        
    Returns:
        Dictionary with processing statistics:
        {
            "files_processed": int,
            "articles_extracted": int,
            "unique_articles": int
        }
        
    Raises:
        Exception: If critical errors occur during processing.
    """
    logger.info(f"从文件夹开始数据提取: {folder_path}")
    

    stats = ProcessingStatistics()
    deduplicator = ArticleDeduplicator()
    unique_articles: List[ArticleRecord] = []
    
    try:

        response_files = discover_response_files(folder_path)
        logger.info(f"找到 {len(response_files)} 个响应文件")
        

        for file_path in response_files:
            try:
                logger.info(f"正在处理文件: {file_path}")
                

                content = read_file_content(file_path)
                

                decoded_content = decode_response(content)
                

                response_data = parse_json_response(decoded_content)
                if not response_data:
                    logger.warning(f"无法从文件解析JSON: {file_path}")
                    stats.errors_encountered += 1
                    continue
                

                news_list = extract_news_list(response_data)
                

                for article_data in news_list:

                    article = extract_article_fields(article_data)
                    if not article:
                        continue
                    
                    stats.articles_extracted += 1
                    

                    if deduplicator.add_article(article):
                        unique_articles.append(article)
                        stats.unique_articles += 1
                
                stats.files_processed += 1
                
            except Exception as e:
                logger.error(f"处理文件时出错 {file_path}: {e}")
                stats.errors_encountered += 1
                continue
        

        if unique_articles:
            write_json_output(unique_articles, output_file)
            logger.info(f"已将 {len(unique_articles)} 篇文章写入 {output_file}")
        else:
            logger.warning("没有文章可写入")
        

        logger.info("=" * 60)
        logger.info("处理完成")
        logger.info(f"已处理文件数: {stats.files_processed}")
        logger.info(f"已提取文章数: {stats.articles_extracted}")
        logger.info(f"去重后文章数: {stats.unique_articles}")
        logger.info(f"遇到错误数: {stats.errors_encountered}")
        logger.info("=" * 60)
        
        return {
            "files_processed": stats.files_processed,
            "articles_extracted": stats.articles_extracted,
            "unique_articles": stats.unique_articles
        }
        
    except Exception as e:
        logger.error(f"处理过程中发生严重错误: {e}")
        raise

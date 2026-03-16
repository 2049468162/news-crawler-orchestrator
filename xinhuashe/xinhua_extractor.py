#!/usr/bin/env python3
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Xinhua Data Extractor - Main Entry Point

This script extracts article information from Xinhua News response files,
performs URL-based deduplication, and outputs structured JSON data.
"""

import argparse
import logging
import sys
from pathlib import Path
from src.orchestrator import process_xinhua_data


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Main entry point for the Xinhua Data Extractor."""
    parser = argparse.ArgumentParser(
        description='Extract article data from Xinhua News response files'
    )
    parser.add_argument(
        '--folder',
        default='新华社数据',
        help='Path to folder containing response files (default: 新华社数据)'
    )
    parser.add_argument(
        '--output',
        default='extracted_articles.json',
        help='Path to output JSON file (default: extracted_articles.json)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    logger.info("新华社数据提取器启动")
    
    try:

        stats = process_xinhua_data(
            folder_path=args.folder,
            output_file=args.output
        )
        

        print("\n" + "=" * 60)
        print("提取结果汇总")
        print("=" * 60)
        print(f"已处理文件数: {stats['files_processed']}")
        print(f"已提取文章数: {stats['articles_extracted']}")
        print(f"去重后文章数: {stats['unique_articles']}")
        print("=" * 60)
        
        logger.info("新华社数据提取器成功完成")
        return 0
        
    except Exception as e:
        logger.error(f"提取失败: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

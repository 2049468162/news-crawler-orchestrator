#!/usr/bin/env python3
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
新华社数据获取工具 - 完整版

此工具用于从新华社API获取实时数据。

注意：需要有效的签名才能使用！

使用方法:

    python fetch_xinhua.py
    

    python fetch_xinhua.py --pages 10
    

    python fetch_xinhua.py --cid 174 --pages 5
    

    python fetch_xinhua.py --output my_articles.json
    

    python fetch_xinhua.py --verbose

如何获取有效签名:
    1. 使用抓包工具（Charles/Fiddler）捕获新华社APP的请求
    2. 从请求头中复制Signature字段
    3. 运行: python update_signature.py <新签名>
    4. 然后运行此脚本
"""

import argparse
import logging
import sys
import json
from pathlib import Path
from src.fetcher import XinhuaFetcher
from src.json_writer import write_json_output


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def check_config() -> bool:
    """检查配置文件是否存在且有效
    
    Returns:
        配置是否有效
    """
    config_file = Path("config.json")
    
    if not config_file.exists():
        logger.error("配置文件 config.json 不存在")
        logger.info("请先运行: python update_signature.py <签名值>")
        return False
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        signature = config.get("api", {}).get("signature", "")
        if not signature:
            logger.error("配置文件中没有签名")
            logger.info("请运行: python update_signature.py <签名值>")
            return False
        
        sig_updated = config.get("api", {}).get("signature_updated_at", "未知")
        logger.info(f"当前签名更新时间: {sig_updated}")
        
        return True
        
    except Exception as e:
        logger.error(f"读取配置文件失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='新华社数据获取工具 - 从API获取实时数据',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:

  python fetch_xinhua.py
  

  python fetch_xinhua.py --pages 10
  

  python fetch_xinhua.py --cid 174 --pages 5 --output articles.json
  

  python fetch_xinhua.py --verbose

注意:
  此工具需要有效的API签名才能工作。
  
  如何获取签名:
    1. 使用Charles/Fiddler抓包新华社APP
    2. 复制请求头中的Signature字段
    3. 运行: python update_signature.py <签名值>
    4. 然后运行此脚本
        """
    )
    
    parser.add_argument(
        '--cid',
        default='174',
        help='栏目ID (默认: 174 - 新华社半月谈)'
    )
    parser.add_argument(
        '--pages',
        type=int,
        default=5,
        help='获取页数 (默认: 5)'
    )
    parser.add_argument(
        '--page-size',
        type=int,
        default=15,
        help='每页文章数 (默认: 15)'
    )
    parser.add_argument(
        '--output',
        default='fetched_articles.json',
        help='输出文件路径 (默认: fetched_articles.json)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=0.5,
        help='请求间隔秒数 (默认: 0.5)'
    )
    parser.add_argument(
        '--monitor',
        action='store_true',
        help='持续监控模式：获取历史数据后持续监控最新文章'
    )
    parser.add_argument(
        '--interval',
        type=float,
        default=0.5,
        help='监控模式下的检查间隔秒数 (默认: 0.5)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='显示详细日志'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='测试模式：只获取第一页'
    )
    
    args = parser.parse_args()
    

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        logger.info("=" * 60)
        logger.info("新华社数据获取工具")
        logger.info("=" * 60)
        

        if not check_config():
            return 1
        

        fetcher = XinhuaFetcher()
        

        if args.monitor:
            logger.info("启动持续监控模式")
            logger.info(f"  栏目ID: {args.cid}")
            logger.info(f"  初始页数: {min(args.pages, 5)}")
            logger.info(f"  检查间隔: {args.interval}秒")
            logger.info(f"  输出文件: {args.output}")
            logger.info("=" * 60)
            
            fetcher.monitor_latest_news(
                cid=args.cid,
                initial_pages=min(args.pages, 5),
                page_size=args.page_size,
                check_interval=args.interval,
                output_file=args.output
            )
            return 0
        

        if args.test:
            logger.info("测试模式：获取第一页数据")
            articles = fetcher.fetch_column_news(args.cid, 1, args.page_size)
            
            if articles is None:
                logger.error("测试失败：无法获取数据")
                logger.info("\n可能的原因:")
                logger.info("  1. 签名已过期（需要重新抓包获取）")
                logger.info("  2. 网络连接问题")
                logger.info("  3. API参数错误")
                return 1
            
            if articles:
                logger.info(f"测试成功：获取到 {len(articles)} 篇文章")
                logger.info("\n示例文章:")
                for i, article in enumerate(articles[:3], 1):
                    logger.info(f"  {i}. {article.topic}")
                logger.info("\n现在可以运行完整获取:")
                logger.info(f"  python fetch_xinhua.py --pages {args.pages}")
            else:
                logger.warning("测试完成：第一页没有数据")
            
            return 0
        

        logger.info(f"开始获取数据...")
        logger.info(f"  栏目ID: {args.cid}")
        logger.info(f"  页数: {args.pages}")
        logger.info(f"  每页数量: {args.page_size}")
        logger.info(f"  请求间隔: {args.delay}秒")
        logger.info("=" * 60)
        
        articles = fetcher.fetch_multiple_pages(
            cid=args.cid,
            max_pages=args.pages,
            page_size=args.page_size,
            delay=args.delay
        )
        
        if not articles:
            logger.error("未获取到任何数据")
            logger.info("\n可能的原因:")
            logger.info("  1. 签名已过期（需要重新抓包获取）")
            logger.info("  2. 栏目ID不正确")
            logger.info("  3. 网络连接问题")
            logger.info("\n建议:")
            logger.info("  1. 运行测试模式: python fetch_xinhua.py --test")
            logger.info("  2. 更新签名: python update_signature.py <新签名>")
            logger.info("  3. 或使用本地文件模式: python xinhua_extractor.py")
            return 1
        

        write_json_output(articles, args.output)
        
        logger.info("=" * 60)
        logger.info("获取完成！")
        logger.info("=" * 60)
        logger.info(f"总共获取: {len(articles)} 篇文章")
        logger.info(f"输出文件: {args.output}")
        logger.info("=" * 60)
        

        if articles:
            logger.info("\n最新文章:")
            for i, article in enumerate(articles[:5], 1):
                logger.info(f"  {i}. {article.topic}")
                logger.info(f"     {article.detailurl}")
        
        return 0
        
    except KeyboardInterrupt:
        logger.warning("\n用户中断操作")
        return 1
    except Exception as e:
        logger.error(f"执行失败: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

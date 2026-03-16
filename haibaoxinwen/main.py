'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
海报时评爬虫 - 主程序入口
"""
import sys
import argparse
from src.config import Config
from src.crawler import Crawler
from src.scheduler import Scheduler


def main():
    """主函数"""

    parser = argparse.ArgumentParser(description='海报时评爬虫系统')
    parser.add_argument(
        '--output',
        type=str,
        help='输出文件路径（默认: haibao_articles.json）'
    )
    parser.add_argument(
        '--pages',
        type=int,
        help='每轮爬取页数（默认: 5）'
    )
    parser.add_argument(
        '--interval',
        type=int,
        help='轮次间隔时间（秒，默认: 0，持续运行）'
    )
    parser.add_argument(
        '--delay',
        type=float,
        help='请求间隔时间（秒，默认: 0.5）'
    )
    
    args = parser.parse_args()
    

    config = Config()
    

    if args.output:
        config.OUTPUT_FILE = args.output
    if args.pages:
        config.PAGES_PER_ROUND = args.pages
    if args.interval:
        config.ROUND_INTERVAL = args.interval
    if args.delay:
        config.REQUEST_DELAY = args.delay
    

    print("=" * 60)
    print("【海报时评】爬虫系统")
    print("=" * 60)
    print(f"目标URL: {config.BASE_URL}")
    print(f"输出文件: {config.OUTPUT_FILE}")
    print(f"每轮页数: {config.PAGES_PER_ROUND}")
    print(f"请求间隔: {config.REQUEST_DELAY}秒")
    if config.ROUND_INTERVAL > 0:
        print(f"轮次间隔: {config.ROUND_INTERVAL}秒")
    else:
        print(f"运行模式: 持续运行（无间隔）")
    print(f"哈希算法: {config.HASH_ALGORITHM.upper()}")
    print("=" * 60)
    print()
    
    try:

        crawler = Crawler(config)
        

        scheduler = Scheduler(crawler, config)
        

        print("按 Ctrl+C 可以随时停止爬虫")
        print()
        scheduler.start()
        
    except KeyboardInterrupt:
        print("\n程序已被用户中断")
    except Exception as e:
        print(f"\n程序发生错误: {type(e).__name__}: {e}")
        sys.exit(1)
    
    print("\n感谢使用【海报时评】爬虫系统！")


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
新闻爬虫系统主程序
News Crawler System Main Program

持续抓取三个新闻栏目（豫论场、顶端快评、今豫网言）的文章数据。
Continuously crawls article data from three news columns (Yulunchang, Dingduan Kuaiping, Jinyu Wangyan).

使用方法 / Usage:
    python main.py [选项]
    python main.py [options]

选项 / Options:
    --output FILE       指定输出JSON文件路径（默认: data/articles.json）
                        Specify output JSON file path (default: data/articles.json)
    
    --size N            每次请求获取的文章数量（默认: 10）
                        Number of articles to fetch per request (default: 10)
    
    --delay SECONDS     自定义请求间隔时间（秒）（默认: 0.5）
                        Customize request delay in seconds (default: 0.5)
    
    --help, -h          显示帮助信息
                        Show help message

示例 / Examples:


    python main.py
    


    python main.py --output my_articles.json --size 20
    


    python main.py --delay 1.0
"""

import sys
import signal
import argparse
from typing import Optional
from src.models import ALL_COLUMNS
from src.deduper import HashDeduper
from src.storage import StorageManager
from src.rate_limiter import RateLimiter
from src.api_client import APIClient
from src.crawler_engine import CrawlerEngine
from src.logger import ChineseLogger


class CrawlerController:
    """
    爬虫控制器
    Crawler Controller
    
    协调整个爬取流程，管理栏目列表和循环逻辑，处理信号和优雅停止。
    Coordinates the entire crawling process, manages column list and loop logic,
    handles signals and graceful shutdown.
    
    Attributes:
        output_file: JSON输出文件路径
                     JSON output file path
        size: 每次请求获取的文章数量
              Number of articles to fetch per request
        delay: 请求间隔时间（秒）
               Request delay in seconds
        running: 运行状态标志
                 Running status flag
        deduper: 哈希去重器实例
                 Hash deduper instance
        storage: 存储管理器实例
                 Storage manager instance
        rate_limiter: 速率限制器实例
                      Rate limiter instance
        api_client: API客户端实例
                    API client instance
        crawler_engine: 爬虫引擎实例
                        Crawler engine instance
    """
    
    def __init__(self, output_file: str = "data/articles.json", 
                 size: int = 10, delay: float = 0.5):
        """
        初始化爬虫控制器
        Initialize crawler controller
        
        Args:
            output_file: JSON输出文件路径，默认 data/articles.json
                        JSON output file path, default data/articles.json
            size: 每次请求获取的文章数量，默认 10
                  Number of articles to fetch per request, default 10
            delay: 请求间隔时间（秒），默认 0.5
                   Request delay in seconds, default 0.5
        """
        self.output_file = output_file
        self.size = size
        self.delay = delay
        self.running = True
        


        ChineseLogger.info("正在初始化爬虫系统...")
        
        self.deduper = HashDeduper()
        self.storage = StorageManager(output_file, self.deduper)
        self.rate_limiter = RateLimiter(delay)
        self.api_client = APIClient(self.rate_limiter)
        self.crawler_engine = CrawlerEngine(self.api_client, self.storage)
        


        existing_articles = self.storage.load_existing_data()
        ChineseLogger.info(f"已加载 {len(existing_articles)} 篇现有文章")
        


        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        ChineseLogger.success("爬虫系统初始化完成")
    
    def _signal_handler(self, signum: int, frame) -> None:
        """
        信号处理器，用于优雅停止
        Signal handler for graceful shutdown
        
        Args:
            signum: 信号编号
                    Signal number
            frame: 当前栈帧
                   Current stack frame
        """
        signal_name = "SIGINT" if signum == signal.SIGINT else "SIGTERM"
        ChineseLogger.info(f"\n收到停止信号 ({signal_name})，正在优雅停止...")
        self.running = False
    
    def crawl_all_columns(self) -> int:
        """
        爬取所有栏目（每个栏目仅第1页）
        Crawl all columns (only page 1 for each column)
        
        遍历所有预定义的栏目配置，依次爬取每个栏目的第1页数据。
        Iterate through all predefined column configurations and crawl page 1 for each column.
        
        Returns:
            本轮爬取新增的文章总数
            Total number of new articles added in this round
        """
        total_new_articles = 0
        
        for column in ALL_COLUMNS:


            if not self.running:
                ChineseLogger.info("收到停止信号，中断爬取流程")
                break
            
            try:


                new_count = self.crawler_engine.crawl_column_once(column, self.size)
                total_new_articles += new_count
            
            except Exception as e:


                ChineseLogger.error(
                    f"爬取栏目 {column.name} 时发生未预期的错误: {str(e)}",
                    e
                )


                continue
        
        return total_new_articles
    
    def run(self) -> None:
        """
        运行爬虫主循环
        Run crawler main loop
        
        持续循环爬取所有栏目，直到收到停止信号（Ctrl+C 或 SIGTERM）。
        每轮爬取每个栏目的第1页（最新10条数据），完成后立即开始下一轮。
        Continuously loop through all columns until stop signal received (Ctrl+C or SIGTERM).
        Each round crawls page 1 (latest 10 articles) for each column, then immediately starts next round.
        """
        ChineseLogger.info("=" * 60)
        ChineseLogger.info("新闻爬虫系统启动")
        ChineseLogger.info(f"输出文件: {self.output_file}")
        ChineseLogger.info(f"每次获取数量: {self.size} 条")
        ChineseLogger.info(f"请求间隔: {self.delay} 秒")
        ChineseLogger.info("按 Ctrl+C 停止运行")
        ChineseLogger.info("=" * 60)
        
        round_number = 1
        
        try:
            while self.running:
                ChineseLogger.info(f"\n{'=' * 60}")
                ChineseLogger.info(f"开始第 {round_number} 轮爬取")
                ChineseLogger.info(f"{'=' * 60}")
                


                total_new = self.crawl_all_columns()
                


                if not self.running:
                    break
                
                ChineseLogger.success(
                    f"第 {round_number} 轮爬取完成，共新增 {total_new} 篇文章"
                )
                
                round_number += 1
                




        
        except KeyboardInterrupt:


            ChineseLogger.info("\n收到键盘中断，正在停止...")
        
        except Exception as e:


            ChineseLogger.error(f"爬虫运行时发生严重错误: {str(e)}", e)
        
        finally:


            self._cleanup()
    
    def _cleanup(self) -> None:
        """
        清理资源
        Clean up resources
        
        关闭API客户端会话，记录停止信息。
        Close API client session and log shutdown information.
        """
        ChineseLogger.info("\n正在清理资源...")
        
        try:


            self.api_client.close()
        except Exception as e:
            ChineseLogger.error(f"清理资源时发生错误: {str(e)}", e)
        
        ChineseLogger.info("=" * 60)
        ChineseLogger.success("新闻爬虫系统已停止")
        ChineseLogger.info("=" * 60)


def parse_arguments() -> argparse.Namespace:
    """
    解析命令行参数
    Parse command line arguments
    
    Returns:
        解析后的参数命名空间
        Parsed argument namespace
    """
    parser = argparse.ArgumentParser(
        description="新闻爬虫系统 - 持续抓取三个新闻栏目的文章数据",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例 / Examples:
  %(prog)s
      使用默认设置运行
      
  %(prog)s --output my_articles.json --size 20
      指定输出文件和每次获取数量
      
  %(prog)s --delay 1.0
      自定义请求延迟为1秒
        """
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='data/articles.json',
        metavar='FILE',
        help='指定输出JSON文件路径（默认: data/articles.json）'
    )
    
    parser.add_argument(
        '--size',
        type=int,
        default=10,
        metavar='N',
        help='每次请求获取的文章数量（默认: 10）'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=0.5,
        metavar='SECONDS',
        help='自定义请求间隔时间（秒）（默认: 0.5）'
    )
    
    return parser.parse_args()


def validate_arguments(args: argparse.Namespace) -> Optional[str]:
    """
    验证命令行参数
    Validate command line arguments
    
    Args:
        args: 解析后的参数命名空间
              Parsed argument namespace
    
    Returns:
        如果参数有效返回None，否则返回错误消息
        None if arguments are valid, otherwise error message
    """


    if args.size < 1:
        return "错误: --size 必须大于等于 1"
    
    if args.size > 100:
        return "警告: --size 设置过大 (>100)，可能导致单次请求数据过多"
    


    if args.delay < 0:
        return "错误: --delay 必须大于等于 0"
    
    if args.delay < 0.1:
        return "警告: --delay 设置过小 (<0.1秒)，可能对目标服务器造成过大压力"
    


    if not args.output:
        return "错误: --output 不能为空"
    
    return None


def main() -> int:
    """
    主函数
    Main function
    
    解析命令行参数，初始化爬虫控制器，启动爬取流程。
    Parse command line arguments, initialize crawler controller, start crawling process.
    
    Returns:
        退出代码：0表示成功，1表示失败
        Exit code: 0 for success, 1 for failure
    """


    args = parse_arguments()
    


    error_msg = validate_arguments(args)
    if error_msg:
        if error_msg.startswith("错误"):
            print(error_msg, file=sys.stderr)
            return 1
        else:


            print(error_msg)
    
    try:


        controller = CrawlerController(
            output_file=args.output,
            size=args.size,
            delay=args.delay
        )
        


        controller.run()
        
        return 0
    
    except Exception as e:
        ChineseLogger.error(f"程序启动失败: {str(e)}", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())

'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
多频道爬虫主程序

同时监控多个频道（政经、观点等）
"""

import sys
import signal
import logging
import os


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import load_config
from src.crawler import Crawler
from src.scheduler import Scheduler


schedulers = []


def setup_logging(log_level: str = "INFO", log_file: str = "logs/crawler.log"):
    """
    设置日志系统
    
    参数:
        log_level: 日志级别
        log_file: 日志文件路径
    """

    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    

    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    

    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_file, encoding='utf-8')
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"日志系统已初始化，级别: {log_level}，文件: {log_file}")


def signal_handler(signum, frame):
    """
    信号处理函数，用于优雅关闭
    
    参数:
        signum: 信号编号
        frame: 当前栈帧
    """
    global schedulers
    
    logger = logging.getLogger(__name__)
    logger.info(f"收到信号 {signum}，正在优雅关闭所有爬虫...")
    
    for scheduler in schedulers:
        scheduler.stop()
    
    sys.exit(0)


def main():
    """主函数"""
    global schedulers
    
    try:

        config_files = [
            "config.json",
            "config_opinion.json"
        ]
        
        logger = logging.getLogger(__name__)
        

        first_config = load_config(config_files[0])
        setup_logging(first_config.log_level, first_config.log_file)
        
        logger.info("=" * 60)
        logger.info("财新多频道实时爬虫启动中...")
        logger.info("=" * 60)
        

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        logger.info("信号处理器已注册")
        

        for config_file in config_files:
            try:
                logger.info(f"正在加载配置: {config_file}")
                config = load_config(config_file)
                
                logger.info(f"正在初始化 [{config.channel_name}] 爬虫...")
                crawler = Crawler(config.to_dict())
                
                logger.info(f"正在初始化 [{config.channel_name}] 调度器...")
                scheduler = Scheduler(crawler, config.crawl_interval)
                
                logger.info(f"正在启动 [{config.channel_name}] 调度器...")
                scheduler.start()
                
                schedulers.append(scheduler)
                logger.info(f"[{config.channel_name}] 爬虫已启动")
                
            except Exception as e:
                logger.error(f"启动配置 {config_file} 失败: {e}", exc_info=True)
                continue
        
        if not schedulers:
            logger.error("没有成功启动任何爬虫，退出")
            sys.exit(1)
        
        logger.info(f"成功启动 {len(schedulers)} 个爬虫。按 Ctrl+C 停止。")
        

        while any(s.is_running() for s in schedulers):
            import time
            time.sleep(1)
        
    except KeyboardInterrupt:
        logger = logging.getLogger(__name__)
        logger.info("收到键盘中断，正在关闭...")
        for scheduler in schedulers:
            scheduler.stop()
    
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"致命错误: {e}", exc_info=True)
        sys.exit(1)
    
    finally:
        logger = logging.getLogger(__name__)
        logger.info("所有爬虫系统已停止")
        logger.info("=" * 60)


if __name__ == "__main__":
    main()

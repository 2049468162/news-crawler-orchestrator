'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
九派时评爬虫主程序
"""

from src.logger import setup_logger
from src.api_client import APIClient
from src.parser import DataParser
from src.deduplication import DeduplicationManager
from src.storage import StorageManager
from src.controller import CrawlerController


def main():
    """
    主函数：初始化所有组件并启动爬虫
    """

    logger = setup_logger()
    

    api_url = "https://i.news.qq.com/gw/pc_search/result"
    api_client = APIClient(base_url=api_url, timeout=10, logger=logger)
    

    data_parser = DataParser(logger=logger)
    

    dedup_manager = DeduplicationManager()
    

    storage_manager = StorageManager(output_file="jiupai_shiping_data.json", logger=logger)
    

    controller = CrawlerController(
        api_client=api_client,
        data_parser=data_parser,
        dedup_manager=dedup_manager,
        storage_manager=storage_manager,
        logger=logger
    )
    

    controller.run()


if __name__ == "__main__":
    main()

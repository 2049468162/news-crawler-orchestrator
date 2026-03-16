'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
海报时评爬虫 - 使用示例

这个脚本演示如何使用爬虫系统的各个组件
"""
from src.config import Config
from src.crawler import Crawler
from src.scheduler import Scheduler


def example_single_round():
    """示例：执行单轮爬取"""
    print("=" * 60)
    print("示例1：执行单轮爬取")
    print("=" * 60)
    

    config = Config()
    config.OUTPUT_FILE = "example_output.json"
    config.PAGES_PER_ROUND = 2
    

    crawler = Crawler(config)
    

    print(f"\n开始爬取{config.PAGES_PER_ROUND}页...")
    new_articles = crawler.crawl_round()
    
    print(f"\n爬取完成！")
    print(f"新文章数量: {new_articles}")
    print(f"数据已保存到: {config.OUTPUT_FILE}")
    print()


def example_custom_config():
    """示例：使用自定义配置"""
    print("=" * 60)
    print("示例2：使用自定义配置")
    print("=" * 60)
    

    config = Config()
    config.OUTPUT_FILE = "custom_output.json"
    config.PAGES_PER_ROUND = 3
    config.REQUEST_DELAY = 1.0
    config.HASH_ALGORITHM = "md5"
    
    print(f"\n配置信息:")
    print(f"  输出文件: {config.OUTPUT_FILE}")
    print(f"  每轮页数: {config.PAGES_PER_ROUND}")
    print(f"  请求间隔: {config.REQUEST_DELAY}秒")
    print(f"  哈希算法: {config.HASH_ALGORITHM.upper()}")
    print()


def example_continuous_mode():
    """示例：持续运行模式（需要手动停止）"""
    print("=" * 60)
    print("示例3：持续运行模式")
    print("=" * 60)
    print("\n注意：这个示例会持续运行，按Ctrl+C停止")
    print("为了演示，我们将轮次间隔设置为30秒")
    

    config = Config()
    config.OUTPUT_FILE = "continuous_output.json"
    config.PAGES_PER_ROUND = 2
    config.ROUND_INTERVAL = 30
    

    crawler = Crawler(config)
    scheduler = Scheduler(crawler, config)
    




def main():
    """主函数"""
    print("\n【海报时评爬虫】使用示例\n")
    


    

    example_custom_config()
    


    
    print("\n提示：")
    print("1. 取消注释 example_single_round() 来执行单轮爬取")
    print("2. 取消注释 example_continuous_mode() 来启动持续运行模式")
    print("3. 或者直接运行 main.py 来使用完整的爬虫系统")
    print()


if __name__ == "__main__":
    main()

'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""东湖评论爬虫主程序入口"""
import sys
from src.config_manager import ConfigManager
from src.crawler_controller import CrawlerController


def main():
    """主函数"""

    config_path = "config.json"
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    
    config = ConfigManager(config_path)
    

    controller = CrawlerController(config)
    

    try:
        controller.run()
    except KeyboardInterrupt:
        print("\n程序已停止")
    except Exception as e:
        print(f"程序异常退出：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

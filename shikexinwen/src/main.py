'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
程序主入口

启动爬虫系统
"""

from crawler import Crawler


def main():
    """主函数，初始化并启动爬虫"""

    api_url = "https://a.rednet.cn/dispatch"
    

    storage_path = "data/articles.json"
    

    crawler = Crawler(api_url, storage_path)
    

    crawler.run()


if __name__ == "__main__":
    main()

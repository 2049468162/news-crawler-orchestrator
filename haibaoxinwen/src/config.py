'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
配置模块 - 管理所有可配置参数
"""


class Config:
    """爬虫系统配置类"""
    

    BASE_URL = "https://hb.dzwww.com/?cid=21"
    API_URL = "https://hb.dzwww.com/?act=getPCMoreNews&cid=21&currPage={page}"
    

    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Referer": "https://hb.dzwww.com/?cid=21",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    REQUEST_DELAY = 0.5
    REQUEST_TIMEOUT = 10
    MAX_RETRIES = 3
    

    PAGES_PER_ROUND = 5
    ROUND_INTERVAL = 0
    

    OUTPUT_FILE = "haibao_articles.json"
    HASH_ALGORITHM = "sha256"

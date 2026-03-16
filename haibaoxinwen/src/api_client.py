'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
API客户端模块 - 发送HTTP请求并获取文章数据
"""
import requests
import time
from src.config import Config


class APIClient:
    """API客户端"""
    
    def __init__(self, config: Config):
        """
        初始化API客户端
        
        参数:
            config: 配置对象
        """
        self.config = config
    
    def fetch_page(self, page_num: int) -> dict:
        """
        获取指定页码的文章数据
        
        参数:
            page_num: 页码
        
        返回:
            包含文章列表的字典，格式: {"data": [...]}
        
        异常:
            requests.RequestException: 请求失败
            json.JSONDecodeError: JSON解析失败
        """
        url = self.config.API_URL.format(page=page_num)
        
        retry_count = 0
        last_exception = None
        
        while retry_count < self.config.MAX_RETRIES:
            try:
                response = requests.get(
                    url,
                    headers=self.config.HEADERS,
                    timeout=self.config.REQUEST_TIMEOUT
                )
                

                response.raise_for_status()
                

                data = response.json()
                return data
                
            except requests.Timeout as e:
                last_exception = e
                retry_count += 1
                if retry_count < self.config.MAX_RETRIES:

                    time.sleep(retry_count)
            except requests.RequestException as e:
                last_exception = e
                retry_count += 1
                if retry_count < self.config.MAX_RETRIES:
                    time.sleep(retry_count)
        

        if last_exception:
            raise last_exception
        

        raise requests.RequestException("请求失败")

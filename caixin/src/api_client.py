'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
API客户端模块

负责与财新网API通信，获取文章列表数据。
"""

import time
import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)


class APIClient:
    """API客户端，负责发送HTTP请求到财新网API"""
    
    def __init__(self, base_url: str, timeout: int = 30, retry_times: int = 3, retry_delay: int = 5):
        """
        初始化API客户端
        
        参数:
            base_url: API基础URL
            timeout: 请求超时时间（秒）
            retry_times: 重试次数
            retry_delay: 重试延迟（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.retry_times = retry_times
        self.retry_delay = retry_delay
        

        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def _build_url(self, channel_id: int, page_size: int, page_num: int) -> str:
        """
        构造API URL
        
        参数:
            channel_id: 频道ID
            page_size: 每页文章数量
            page_num: 页码
            
        返回:
            str: 完整的API URL
        """

        return f"{self.base_url}/channelv5/list_{channel_id}_{page_size}_{page_num}.json"
    
    def fetch_article_list(self, channel_id: int, page_size: int, page_num: int) -> dict:
        """
        获取文章列表
        
        参数:
            channel_id: 频道ID（例如：6表示某个频道）
            page_size: 每页文章数量
            page_num: 页码
            
        返回:
            dict: API响应的JSON数据
            
        异常:
            requests.RequestException: 网络请求失败
            ValueError: JSON解析失败
        """
        url = self._build_url(channel_id, page_size, page_num)
        
        last_exception = None
        for attempt in range(self.retry_times):
            try:
                logger.info(f"正在从 {url} 获取文章列表（尝试 {attempt + 1}/{self.retry_times}）")
                
                response = self.session.get(url, timeout=self.timeout)
                

                if response.status_code == 200:
                    try:
                        data = response.json()
                        logger.info(f"成功获取文章列表")
                        return data
                    except ValueError as e:
                        logger.error(f"解析JSON响应失败: {e}")
                        raise ValueError(f"Invalid JSON response: {e}")
                
                elif 400 <= response.status_code < 500:

                    logger.error(f"客户端错误 {response.status_code}: {response.text}")
                    raise requests.RequestException(f"HTTP {response.status_code}: {response.text}")
                
                elif 500 <= response.status_code < 600:

                    logger.warning(f"服务器错误 {response.status_code}，将重试")
                    last_exception = requests.RequestException(f"HTTP {response.status_code}")
                
                else:
                    logger.error(f"意外的状态码 {response.status_code}")
                    raise requests.RequestException(f"HTTP {response.status_code}")
            
            except requests.Timeout as e:
                logger.warning(f"请求超时（尝试 {attempt + 1}/{self.retry_times}）: {e}")
                last_exception = e
            
            except requests.ConnectionError as e:
                logger.warning(f"连接错误（尝试 {attempt + 1}/{self.retry_times}）: {e}")
                last_exception = e
            
            except requests.RequestException as e:

                if 'HTTP 4' in str(e):

                    raise
                logger.warning(f"请求失败（尝试 {attempt + 1}/{self.retry_times}）: {e}")
                last_exception = e
            

            if attempt < self.retry_times - 1:
                delay = self.retry_delay * (2 ** attempt)
                logger.info(f"等待 {delay} 秒后重试...")
                time.sleep(delay)
        

        logger.error(f"在 {self.retry_times} 次尝试后获取文章列表失败")
        if last_exception:
            raise last_exception
        raise requests.RequestException("Failed to fetch article list")
    
    def close(self):
        """关闭session"""
        self.session.close()

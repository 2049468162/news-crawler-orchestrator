'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""API客户端模块"""
import hashlib
import time
import requests
from typing import Dict
from urllib.parse import quote


class APIClient:
    """API客户端，负责与湖北日报API进行通信"""
    
    def __init__(self, base_url: str, endpoint: str):
        """
        初始化API客户端
        
        参数:
            base_url: API基础URL
            endpoint: API端点路径
        """
        self.base_url = base_url
        self.endpoint = endpoint
        self.full_url = base_url + endpoint
        self.api_key_cache = None
        self.api_key_time = 0
        self.last_request_time = 0
    
    def _get_api_key(self) -> str:
        """
        获取API Key（用于生成token）
        每次都重新获取，不使用缓存
        
        返回:
            API Key字符串
        """

        api_key_url = f"{self.base_url}/amc/client/getApiKey"
        try:
            response = requests.get(api_key_url, timeout=10)
            if response.status_code == 200:
                json_data = response.json()
                if json_data.get("suc") == 1:
                    return json_data["data"]
        except Exception:
            pass
        

        return "96c29b2c-379a-437c-86a3-a2cd34115ec3"
    
    def _generate_search_token(self, search_keyword: str, timestamp: str) -> str:
        """
        生成搜索API的token
        算法：MD5(apiKey + "taiji.hbrb.amc" + timestamp + keyword)
        
        参数:
            search_keyword: 搜索关键词
            timestamp: 时间戳（毫秒）
            
        返回:
            32位MD5哈希字符串
        """
        api_key = self._get_api_key()
        app_search_token = "taiji.hbrb.amc"
        word = search_keyword if search_keyword else "empty"
        

        token_str = f"{api_key}{app_search_token}{timestamp}{word}"
        

        return hashlib.md5(token_str.encode('utf-8')).hexdigest()
    
    def fetch_articles(self, search_keyword: str, page_no: int = 0, page_size: int = 100) -> Dict:
        """
        搜索文章列表
        
        参数:
            search_keyword: 搜索关键词（如"东湖评论"）
            page_no: 页码（从0开始）
            page_size: 每页数量
            
        返回:
            API响应的JSON数据
            
        异常:
            requests.RequestException: 网络请求失败
            ValueError: API返回错误响应
        """

        current_time = time.time()
        if self.last_request_time > 0:
            time_diff = current_time - self.last_request_time
            if time_diff < 1.0:
                time.sleep(1.0 - time_diff)
        

        encoded_keyword = quote(search_keyword)
        

        device_id = "YOUR_DEVICE_ID"
        request_time = self._generate_request_time()
        

        search_token = self._generate_search_token(search_keyword, request_time)
        

        header_token = self._generate_header_token(request_time)
        

        headers = {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "token": header_token,
            "requesttime": request_time,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Origin": "https://news.hubeidaily.net",
            "Referer": "https://news.hubeidaily.net/"
        }
        

        data = (
            f"callback=&channelId=&deviceId={device_id}&fromFlag=0&nodeCode=&"
            f"pageNo={page_no}&pageSize={page_size}&request=&requestTime={request_time}&"
            f"token={search_token}&searchTitleFlag=1&word={encoded_keyword}"
        )
        

        response = requests.post(
            self.full_url,
            headers=headers,
            data=data,
            timeout=30
        )
        

        self.last_request_time = time.time()
        

        if response.status_code != 200:
            raise ValueError(f"API返回错误状态码: {response.status_code}")
        

        json_data = response.json()
        

        if json_data.get("suc") != 1:
            raise ValueError(f"API返回错误响应: {json_data.get('message', '未知错误')}")
        
        return json_data
    
    def _generate_header_token(self, timestamp: str) -> str:
        """
        生成请求header中的token
        算法：MD5("h5Client-id" + "$" + MD5("hbrb-app-amc" + "$" + timestamp) + "$" + timestamp)
        
        参数:
            timestamp: 时间戳（毫秒）
            
        返回:
            32位十六进制token字符串
        """
        salt = "hbrb-app-amc"
        h5_str = "h5Client-id"
        

        str1 = f"{salt}${timestamp}"
        md5_1 = hashlib.md5(str1.encode('utf-8')).hexdigest()
        

        str2 = f"{h5_str}${md5_1}${timestamp}"
        md5_2 = hashlib.md5(str2.encode('utf-8')).hexdigest()
        
        return md5_2
    
    def _generate_request_time(self) -> str:
        """
        生成请求时间戳（毫秒）
        
        返回:
            13位时间戳字符串
        """
        return str(int(time.time() * 1000))


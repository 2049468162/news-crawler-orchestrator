'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
API客户端模块
API Client Module

负责与新闻API进行HTTP通信，包括构建请求参数、生成签名和发起HTTP请求。
Responsible for HTTP communication with news API, including building request parameters,
generating signatures, and making HTTP requests.
"""

import time
import hashlib
from typing import Optional, Dict, Any
import requests
from src.rate_limiter import RateLimiter
from src.models import ColumnConfig
from src.logger import ChineseLogger


class APIClient:
    """
    API客户端类
    API Client Class
    
    处理与新闻API的所有HTTP通信，包括请求参数构建、签名生成和速率控制。
    Handles all HTTP communication with news API, including request parameter building,
    signature generation, and rate limiting.
    
    Attributes:
        rate_limiter: 速率限制器实例
                      Rate limiter instance
        session: requests会话对象，用于连接复用
                 requests session object for connection reuse
        app_id: 应用ID（生产环境）
                Application ID (production)
        app_secret: 应用密钥（用于签名生成）
                    Application secret (for signature generation)
    """
    


    APP_ID = "230928169587333701"
    APP_SECRET = "YOUR_APP_SECRET"
    


    DEVICE = "pc-web"
    PLATFORM_PUBLIC = "h5"
    
    def __init__(self, rate_limiter: RateLimiter):
        """
        初始化API客户端
        Initialize API client
        
        Args:
            rate_limiter: 速率限制器实例
                          Rate limiter instance
        """
        self.rate_limiter = rate_limiter
        self.session = requests.Session()
        self.app_id = self.APP_ID
        self.app_secret = self.APP_SECRET
        


        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'X-Requested-With': 'XMLHttpRequest',
            'Origin': 'https://www.topnews.cn',
            'Referer': 'https://www.topnews.cn/',
        })
    
    def build_request_params(self, column: ColumnConfig, page: int, size: int = 10) -> Dict[str, Any]:
        """
        构建API请求参数
        Build API request parameters
        
        根据栏目配置、页码和每页数量构建完整的请求参数字典，包括时间戳和签名。
        Build complete request parameter dictionary based on column config, page number,
        and page size, including timestamp and signature.
        
        Args:
            column: 栏目配置对象
                    Column configuration object
            page: 页码（从1开始）
                  Page number (starting from 1)
            size: 每页文章数量，默认10
                  Number of articles per page, default 10
        
        Returns:
            包含所有必需参数的字典
            Dictionary containing all required parameters
        """


        timestamp = int(time.time())
        


        params = {
            'target': column.target_id,
            'tab': 0,
            'page': page,
            'size': size,
            'device': self.DEVICE,
            'platformPublic': self.PLATFORM_PUBLIC,
            'timestamp': timestamp,
            'app_id': self.app_id,
        }
        


        sign = self.generate_sign(params)
        params['sign'] = sign
        
        return params
    
    def generate_sign(self, params: Dict[str, Any]) -> str:
        """
        生成API请求签名
        Generate API request signature
        
        **签名算法（通过JavaScript逆向工程获得）:**
        **Signature Algorithm (obtained through JavaScript reverse engineering):**
        
        1. 将所有参数按键名字母顺序排序
           Sort all parameters by key name alphabetically
        2. 按照 key1=value1key2=value2... 格式拼接（无分隔符）
           Concatenate in format key1=value1key2=value2... (no separators)
        3. 在末尾追加 app_secret
           Append app_secret at the end
        4. 对整个字符串计算MD5哈希
           Calculate MD5 hash of the entire string
        
        Args:
            params: 请求参数字典（不包含sign字段）
                    Request parameter dictionary (without sign field)
        
        Returns:
            32字符的MD5哈希字符串
            32-character MD5 hash string
        """


        params_without_sign = {k: v for k, v in params.items() if k != 'sign'}
        


        sorted_keys = sorted(params_without_sign.keys())
        


        sign_string = ""
        for key in sorted_keys:


            if key not in ["uploadFile", "file"]:
                sign_string += f"{key}={params_without_sign[key]}"
        


        sign_string += self.app_secret
        


        return hashlib.md5(sign_string.encode('utf-8')).hexdigest()
    
    def fetch_articles(
        self,
        column: ColumnConfig,
        page: int,
        size: int = 10,
        timeout: int = 30,
        max_retries: int = 3
    ) -> Optional[Dict[str, Any]]:
        """
        获取指定页的文章数据
        Fetch articles for specified page
        
        发起HTTP GET请求获取文章数据，包含速率控制、超时处理和重试逻辑。
        Make HTTP GET request to fetch article data, with rate limiting, timeout
        handling, and retry logic.
        
        Args:
            column: 栏目配置对象
                    Column configuration object
            page: 页码（从1开始）
                  Page number (starting from 1)
            size: 每页文章数量，默认10
                  Number of articles per page, default 10
            timeout: 请求超时时间（秒），默认30
                     Request timeout (seconds), default 30
            max_retries: 最大重试次数，默认3
                         Maximum retry attempts, default 3
        
        Returns:
            API响应的JSON数据，如果请求失败则返回None
            JSON data from API response, or None if request fails
        """


        params = self.build_request_params(column, page, size)
        


        for attempt in range(max_retries):
            try:


                self.rate_limiter.wait_if_needed()
                


                ChineseLogger.info(
                    f"正在请求 {column.name} 第{page}页 "
                    f"(尝试 {attempt + 1}/{max_retries})"
                )
                


                response = self.session.get(
                    column.base_url,
                    params=params,
                    timeout=timeout
                )
                


                if response.status_code == 200:


                    try:
                        data = response.json()
                        


                        if data.get('code') == 0:
                            ChineseLogger.success(
                                f"成功获取 {column.name} 第{page}页数据"
                            )
                            return data
                        else:
                            ChineseLogger.error(
                                f"API返回错误: code={data.get('code')}, "
                                f"msg={data.get('msg', 'Unknown error')}"
                            )


                            return None
                    
                    except ValueError as e:
                        ChineseLogger.error(
                            f"JSON解析失败: {str(e)}",
                            e
                        )


                        return None
                
                elif response.status_code >= 500:


                    ChineseLogger.error(
                        f"服务器错误: HTTP {response.status_code}"
                    )
                    if attempt < max_retries - 1:


                        wait_time = 2 ** attempt
                        ChineseLogger.info(f"等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                        continue
                    else:
                        ChineseLogger.error("达到最大重试次数，放弃请求")
                        return None
                
                else:


                    ChineseLogger.error(
                        f"客户端错误: HTTP {response.status_code}"
                    )
                    return None
            
            except requests.exceptions.Timeout:
                ChineseLogger.error(f"请求超时 (超过 {timeout} 秒)")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    ChineseLogger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                    continue
                else:
                    ChineseLogger.error("达到最大重试次数，放弃请求")
                    return None
            
            except requests.exceptions.ConnectionError as e:
                ChineseLogger.error(f"连接错误: {str(e)}", e)
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    ChineseLogger.info(f"等待 {wait_time} 秒后重试...")
                    time.sleep(wait_time)
                    continue
                else:
                    ChineseLogger.error("达到最大重试次数，放弃请求")
                    return None
            
            except Exception as e:
                ChineseLogger.error(f"未预期的错误: {str(e)}", e)
                return None
        
        return None
    
    def close(self):
        """
        关闭会话，释放资源
        Close session and release resources
        """
        self.session.close()
        ChineseLogger.info("API客户端会话已关闭")


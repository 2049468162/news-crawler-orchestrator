'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""API客户端模块"""
import gzip
import json
import logging
from typing import Dict, Any, List, Optional
import requests
import urllib3


urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class APIClient:
    """API客户端：处理与API端点的HTTP通信"""
    
    def __init__(self, config):
        """
        使用配置初始化客户端
        
        Args:
            config: ConfigManager实例
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.timeout = 30
        

        self.headers = {
            "User-Agent": "covermedia-android",
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/x-www-form-urlencoded",
            "tenantId": "0",
            "fmio_token": "YOUR_FMIO_TOKEN",
            "fmio_appid": "rmt_cbgc",
        }
    
    def fetch_articles(self) -> Optional[List[Dict[str, Any]]]:
        """
        从API获取文章列表
        
        Returns:
            文章字典列表，失败时返回None
        """
        try:

            payload = {
                "operation_type": 0,
                "city": "",
                "position": "",
                "page": 1,
                "channel_type": 4,
                "channel_id": 692,
                "page_size": 20
            }
            

            form_data = {
                "switch_suggest": "1",
                "data": json.dumps(payload),
                "vno": "12.1.2",
                "sign": "YOUR_SIGN",
                "channel": "myapp_159",
                "client": "android",
                "teen_mode": "0",
                "app_vno": "12.1.2",
                "deviceid": "f7f4b59e-e712-3bbf-a7a9-6448f51b21f9-DGPQ",
                "account": "82f357f4-2893-45be-9db1-00392c3110a0",
                "timestamp": "1763972347458",
                "token": ""
            }
            

            self.logger.info("正在发送请求到 https://cbgcapi.scol.com.cn/getList")
            response = requests.post(
                "https://cbgcapi.scol.com.cn/getList",
                headers=self.headers,
                data=form_data,
                timeout=self.timeout,
                verify=False
            )
            
            self.logger.info(f"收到响应，状态码: {response.status_code}")
            

            response.raise_for_status()
            

            content = self._decode_response(response.content)
            

            data = self._parse_json(content)
            

            articles = self._extract_articles(data)
            
            return articles
            
        except requests.exceptions.ConnectionError as e:
            self.logger.error(f"网络连接错误: {e}")
            return None
        except requests.exceptions.Timeout as e:
            self.logger.error(f"请求超时: {e}")
            return None
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"HTTP错误: {e}")
            return None
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON解析错误: {e}")
            return None
        except (KeyError, ValueError) as e:
            self.logger.error(f"响应结构错误: {e}")
            return None
        except Exception as e:
            self.logger.error(f"未知错误: {e}")
            return None
    
    def _decode_response(self, response: bytes) -> str:
        """
        解码gzip压缩的响应内容
        
        Args:
            response: 响应字节内容
            
        Returns:
            解码后的字符串
        """
        try:

            decoded = gzip.decompress(response).decode('utf-8')
            return decoded
        except (gzip.BadGzipFile, OSError):

            return response.decode('utf-8')
    
    def _parse_json(self, content: str) -> Dict[str, Any]:
        """
        解析JSON响应
        
        Args:
            content: JSON字符串
            
        Returns:
            解析后的字典
            
        Raises:
            json.JSONDecodeError: JSON格式无效
        """
        return json.loads(content)
    
    def _extract_articles(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        从响应数据中提取文章列表（data.list路径）
        
        Args:
            data: 响应数据字典
            
        Returns:
            文章列表
            
        Raises:
            KeyError: 缺少data.list路径
            ValueError: data.list不是列表
        """
        if 'data' not in data:
            raise KeyError("响应中缺少'data'字段")
        
        if 'list' not in data['data']:
            raise KeyError("响应中缺少'data.list'字段")
        
        articles = data['data']['list']
        
        if not isinstance(articles, list):
            raise ValueError("data.list不是列表类型")
        
        return articles



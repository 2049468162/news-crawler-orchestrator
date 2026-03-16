'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
API客户端模块

负责与时刻新闻API通信
"""

import requests
from typing import Dict, Any, Optional


class APIClient:
    """API客户端类，负责发送HTTP请求并返回解析后的数据"""
    
    def __init__(self, base_url: str):
        """
        初始化API客户端
        
        参数:
            base_url: API基础URL
        """
        self.base_url = base_url
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Content-Type': 'application/json;charset=UTF-8',
            'version': '13.0',
            'bizOp': 'queryIndividuationListNew',
            'bizType': 'contentIndexDigest',
            'Origin': 'https://moment.rednet.cn',
            'Referer': 'https://moment.rednet.cn/'
        }
    
    def fetch_articles(self, datetime: Optional[str] = None) -> Dict[str, Any]:
        """
        获取文章数据
        
        参数:
            datetime: 可选的时间字符串，用于分页
            
        返回:
            包含文章列表的字典，格式: {"code": "0", "data": {"digestList": [...], ...}, ...}
            如果请求失败，返回空字典
        """

        payload = {
            "bizOp": "queryIndividuationListNew",
            "bizType": "contentIndexDigest",
            "siteId": 6,
            "channelId": "5153",
            "pageSize": 50
        }
        

        if datetime:
            payload["datetime"] = datetime
        
        try:

            response = requests.post(
                self.base_url,
                json=payload,
                headers=self.headers,
                timeout=10
            )
            

            response.raise_for_status()
            

            data = response.json()
            return data
            
        except requests.RequestException as e:

            print(f"网络请求失败: {e}")
            return {}
        except ValueError as e:

            print(f"JSON解析失败: {e}")
            return {}
        except Exception as e:

            print(f"请求过程中发生错误: {e}")
            return {}

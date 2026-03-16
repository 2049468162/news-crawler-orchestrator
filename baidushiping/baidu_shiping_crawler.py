#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
百度时评爬虫
持续爬取百度时评文章，保存标题、原文链接、原文时间到JSON文件
使用哈希值去重，每次请求间隔0.5秒
"""

import requests
import json
import time
import hashlib
import os
from datetime import datetime
from typing import Set, Dict, List


class BaiduShipingCrawler:
    """百度时评爬虫类"""
    
    def __init__(self):
        """初始化爬虫"""
        self.base_url = "https://mbd.baidu.com/webpage"
        self.page_size = 20
        self.page_index = 0
        self.seen_hashes: Set[str] = set()
        self.output_file = "baidu_shiping_articles.json"
        self.articles: List[Dict] = []
        

        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 12; HBP-AL00 Build/V417IR; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/101.0.4951.61 Mobile Safari/537.36',
            'Accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Referer': 'https://mbd.baidu.com/'
        }
        

        self._load_existing_data()
        
    def _load_existing_data(self):
        """加载已存在的数据文件"""
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.articles = data.get('articles', [])

                    for article in self.articles:
                        url_hash = article.get('url_hash', '')
                        if url_hash:
                            self.seen_hashes.add(url_hash)
                print(f"[OK] 已加载 {len(self.articles)} 条历史数据")
            except Exception as e:
                print(f"[WARN] 加载历史数据失败: {e}")
                self.articles = []

    
    def _generate_hash(self, url: str) -> str:
        """生成URL的MD5哈希值"""
        return hashlib.md5(url.encode('utf-8')).hexdigest()
    
    def _save_to_json(self):
        """保存数据到JSON文件"""
        output_data = {
            'source': '百度时评',
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_count': len(self.articles),
            'articles': self.articles
        }
        
        try:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            print(f"[OK] 数据已保存到 {self.output_file}，共 {len(self.articles)} 条")
        except Exception as e:
            print(f"[ERROR] 保存数据失败: {e}")
    
    def fetch_page(self) -> Dict:
        """获取一页数据"""
        params = {
            'uk': 'oNSw98gLRutvF-4v-Fiu3w',
            'format': 'json',
            'type': 'homepage',
            'action': 'search',
            'pageSize': self.page_size,
            'pageIndex': self.page_index,
            'user_type': 'ugcbjh',
            'query': '时评',
            'cfrom': '1042419e',
            'service': 'bdbox'
        }
        
        try:
            print(f"\n→ 正在请求第 {self.page_index + 1} 页数据...")
            response = requests.get(
                self.base_url,
                params=params,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"[OK] 请求成功，状态码: {response.status_code}")
                return data
            else:
                print(f"[ERROR] 请求失败，状态码: {response.status_code}")
                return {}
                
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] 网络请求异常: {e}")
            return {}
        except json.JSONDecodeError as e:
            print(f"[ERROR] JSON解析失败: {e}")
            return {}
    
    def parse_articles(self, data: Dict) -> int:
        """解析文章数据"""
        new_count = 0
        
        if data.get('errno') != 0:
            print(f"[ERROR] API返回错误: errno={data.get('errno')}")
            return new_count
        
        article_list = data.get('data', {}).get('list', [])
        
        if not article_list:
            print("[WARN] 本页没有数据")
            return new_count
        
        print(f"→ 本页共 {len(article_list)} 条数据")
        
        for item in article_list:
            item_data = item.get('itemData', {})
            

            title = item_data.get('title', '')
            url = item_data.get('url', '')
            

            time_str = item_data.get('time', '')
            if not time_str:

                publish_at = item_data.get('publish_at', 0)
                if publish_at:
                    time_str = datetime.fromtimestamp(publish_at).strftime('%Y-%m-%d %H:%M:%S')
            

            if not title or not url:
                continue
            

            url_hash = self._generate_hash(url)
            

            if url_hash in self.seen_hashes:
                continue
            

            article = {
                'source': '百度时评',
                'title': title,
                'url': url,
                'url_hash': url_hash,
                'publish_time': time_str,
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            self.articles.append(article)
            self.seen_hashes.add(url_hash)
            new_count += 1
            
            print(f"  [NEW] 新增文章: {title}")
        
        return new_count

    
    def run(self):
        """运行爬虫"""
        print("=" * 60)
        print("百度时评爬虫启动")
        print("=" * 60)
        print(f"数据来源: 百度时评")
        print(f"输出文件: {self.output_file}")
        print(f"爬取模式: 仅第一页")
        print(f"请求间隔: 0.5秒")
        print(f"已有数据: {len(self.articles)} 条")
        print("=" * 60)
        print("\n提示: 按 Ctrl+C 可以随时停止爬虫\n")
        
        try:
            while True:

                self.page_index = 0
                

                data = self.fetch_page()
                
                if not data:
                    print("[WARN] 获取数据失败，等待5秒后重试...")
                    time.sleep(5)
                    continue
                

                new_count = self.parse_articles(data)
                
                if new_count > 0:
                    print(f"[OK] 本次新增 {new_count} 条数据")

                    self._save_to_json()
                else:
                    print("[INFO] 本次没有新数据")
                

                total_num = data.get('data', {}).get('TotalNum', 0)
                print(f"→ 当前共有 {len(self.articles)} 条数据，百度时评总计约 {total_num} 条")
                


                time.sleep(0.5)
                
        except KeyboardInterrupt:
            print("\n\n" + "=" * 60)
            print("用户中断爬虫")
            print("=" * 60)
            self._save_to_json()
            print("\n爬虫已停止，数据已保存")
        except Exception as e:
            print(f"\n[ERROR] 发生未知错误: {e}")
            self._save_to_json()
            print("数据已保存")


def main():
    """主函数"""
    crawler = BaiduShipingCrawler()
    crawler.run()


if __name__ == '__main__':
    main()

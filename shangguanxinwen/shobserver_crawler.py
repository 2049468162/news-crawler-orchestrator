#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
上观新闻爬虫 - 时评栏目文章采集
支持持续监控模式,每0.5秒自动爬取最新数据
"""

import json
import hashlib
import logging
import time
from datetime import datetime
from typing import List, Dict, Set, Optional
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError





SUBSECTIONS = [
    {'id': 7, 'name': '时评'},
    {'id': 319, 'name': '文汇微言'},
    {'id': 516, 'name': '新民眼'}
]


API_URL_TEMPLATE = "https://www.shobserver.com/staticsg/data/web/subsection/{}.json"


BASE_URL = "https://www.shobserver.com"


OUTPUT_FILE = "shobserver_articles.json"


REQUEST_TIMEOUT = 30


CRAWL_INTERVAL = 0.5


USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36"




def setup_logger():
    """配置日志记录器,使用中文输出"""
    logger = logging.getLogger('上观爬虫')
    logger.setLevel(logging.INFO)
    

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    return logger


logger = setup_logger()




class HTTPClient:
    """HTTP客户端,负责发送网络请求"""
    
    def __init__(self, timeout: int = REQUEST_TIMEOUT):
        """初始化HTTP客户端
        
        Args:
            timeout: 请求超时时间(秒)
        """
        self.timeout = timeout
        self.session = requests.Session()
    
    def get_default_headers(self) -> Dict[str, str]:
        """获取默认请求头
        
        Returns:
            包含User-Agent等的请求头字典
        """
        return {
            'User-Agent': USER_AGENT,
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': 'https://www.shobserver.com/staticsg/res/html/web/subsection.html?id=7&v=2.2',
            'X-Requested-With': 'XMLHttpRequest'
        }
    
    def get(self, url: str, headers: Optional[Dict[str, str]] = None) -> str:
        """发送GET请求
        
        Args:
            url: 目标URL
            headers: 请求头字典
            
        Returns:
            响应内容(字符串)
            
        Raises:
            RequestException: 网络请求失败
        """
        if headers is None:
            headers = self.get_default_headers()
        
        try:
            logger.info(f"正在请求: {url}")
            response = self.session.get(url, headers=headers, timeout=self.timeout)
            
            if response.status_code != 200:
                logger.error(f"请求失败,状态码: {response.status_code}")
                raise RequestException(f"HTTP状态码: {response.status_code}")
            
            logger.info("成功获取响应内容")
            return response.text
            
        except Timeout:
            logger.error(f"请求超时: {url}")
            raise
        except ConnectionError:
            logger.error(f"网络连接失败: {url}")
            raise
        except RequestException as e:
            logger.error(f"请求异常: {str(e)}")
            raise




class DataParser:
    """数据解析器,负责从API响应中提取文章数据"""
    
    @staticmethod
    def parse_article_list(json_content: str) -> List[Dict]:
        """解析文章列表
        
        Args:
            json_content: JSON响应内容
            
        Returns:
            文章字典列表
        """
        try:
            data = json.loads(json_content)
            
            if not data.get('data'):
                logger.error("API返回数据格式错误")
                return []
            
            articles = []
            news_list = data['data'].get('newslist', [])
            subsection_name = data['data'].get('subsection', {}).get('subsectionname', '时评')
            
            logger.info(f"正在解析栏目: {subsection_name}, 包含 {len(news_list)} 篇文章")
            
            for news in news_list:
                article = {
                    'id': news.get('id'),
                    'title': news.get('title', ''),
                    'publishtime': news.get('publishtime'),
                    'summary': news.get('summary', ''),
                    'subsectionname': news.get('subsectionname', subsection_name)
                }
                

                if article['id'] and article['title'] and article['publishtime']:
                    articles.append(article)
                else:
                    logger.warning(f"文章数据不完整,跳过: {article}")
            
            logger.info(f"共提取到 {len(articles)} 篇文章")
            return articles
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"解析异常: {str(e)}")
            return []




def timestamp_to_datetime(timestamp: int) -> str:
    """将时间戳转换为可读格式
    
    Args:
        timestamp: Unix时间戳(毫秒)
        
    Returns:
        格式化的日期时间字符串
    """
    try:

        timestamp_sec = timestamp / 1000
        dt = datetime.fromtimestamp(timestamp_sec)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        logger.error(f"时间戳转换失败: {timestamp}, 错误: {str(e)}")
        return str(timestamp)


def build_article_url(article_id: int) -> str:
    """构建文章完整URL
    
    Args:
        article_id: 文章ID
        
    Returns:
        完整的文章URL
    """
    return f"{BASE_URL}/staticsg/res/html/web/newsDetail.html?id={article_id}&sid=300"


def calculate_hash(article_id: int) -> str:
    """计算文章ID的哈希值
    
    Args:
        article_id: 文章ID
        
    Returns:
        哈希值字符串
    """
    return hashlib.md5(str(article_id).encode('utf-8')).hexdigest()




class StorageManager:
    """存储管理器,负责数据存储和去重"""
    
    def __init__(self, output_file: str = OUTPUT_FILE):
        """初始化存储管理器
        
        Args:
            output_file: 输出JSON文件路径
        """
        self.output_file = output_file
        self.existing_ids: Set[int] = self.load_existing_ids()
    
    def load_existing_ids(self) -> Set[int]:
        """加载已存储的文章ID集合
        
        Returns:
            文章ID集合
        """
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                articles = json.load(f)
                ids = {article['id'] for article in articles}
                logger.info(f"加载了 {len(ids)} 个已存储的文章ID")
                return ids
        except FileNotFoundError:
            logger.info("输出文件不存在,将创建新文件")
            return set()
        except Exception as e:
            logger.error(f"加载已存储文章失败: {str(e)}")
            return set()
    
    def is_duplicate(self, article_id: int) -> bool:
        """检查文章是否已存储
        
        Args:
            article_id: 文章ID
            
        Returns:
            True表示已存储,False表示未存储
        """
        return article_id in self.existing_ids
    
    def save_all(self, articles: List[Dict]) -> int:
        """批量保存文章
        
        Args:
            articles: 文章列表
            
        Returns:
            实际保存的文章数量
        """

        existing_articles = []
        try:
            with open(self.output_file, 'r', encoding='utf-8') as f:
                existing_articles = json.load(f)
        except FileNotFoundError:
            pass
        except Exception as e:
            logger.error(f"读取现有文章失败: {str(e)}")
        

        new_articles = []
        skipped_count = 0
        
        for article in articles:
            article_id = article['id']
            
            if self.is_duplicate(article_id):
                logger.info(f"文章已存在,跳过: {article['title']}")
                skipped_count += 1
                continue
            

            formatted_article = {
                'id': article_id,
                'title': article['title'],
                'summary': article.get('summary', ''),
                'publish_time': timestamp_to_datetime(article['publishtime']),
                'url': build_article_url(article_id),
                'subsectionname': article.get('subsectionname', '时评'),
                'hash': calculate_hash(article_id)
            }
            
            new_articles.append(formatted_article)
            self.existing_ids.add(article_id)
            logger.info(f"保存文章: {article['title']}")
        

        if new_articles:
            all_articles = existing_articles + new_articles
            
            try:
                with open(self.output_file, 'w', encoding='utf-8') as f:
                    json.dump(all_articles, f, ensure_ascii=False, indent=2)
                logger.info(f"成功保存 {len(new_articles)} 篇新文章到 {self.output_file}")
            except IOError as e:
                logger.error(f"文件写入失败: {str(e)}")
                return 0
        else:
            logger.info("没有新文章需要保存")
        
        if skipped_count > 0:
            logger.info(f"跳过了 {skipped_count} 篇重复文章")
        
        return len(new_articles)




class ShobserverCrawler:
    """上观新闻爬虫主控制器"""
    
    def __init__(self):
        """初始化爬虫"""
        self.http_client = HTTPClient()
        self.parser = DataParser()
        self.storage = StorageManager()
        self.crawl_count = 0
        self.total_saved = 0
    
    def crawl_subsection(self, subsection_id: int, subsection_name: str) -> int:
        """爬取单个栏目
        
        Args:
            subsection_id: 栏目ID
            subsection_name: 栏目名称
            
        Returns:
            保存的文章数量
        """
        try:

            api_url = API_URL_TEMPLATE.format(subsection_id)
            

            response_content = self.http_client.get(api_url)
            

            articles = self.parser.parse_article_list(response_content)
            
            if not articles:
                return 0
            

            saved_count = self.storage.save_all(articles)
            
            return saved_count
            
        except Exception as e:
            logger.error(f"爬取栏目 {subsection_name} 失败: {str(e)}")
            return 0
    
    def run_once(self):
        """运行一次爬取(所有栏目)"""
        try:
            self.crawl_count += 1
            total_saved_this_round = 0
            

            for subsection in SUBSECTIONS:
                subsection_id = subsection['id']
                subsection_name = subsection['name']
                
                logger.info(f"正在爬取栏目: {subsection_name} (ID: {subsection_id})")
                
                saved_count = self.crawl_subsection(subsection_id, subsection_name)
                total_saved_this_round += saved_count
                
                if saved_count > 0:
                    logger.info(f"栏目 {subsection_name} 保存了 {saved_count} 篇新文章")
            
            self.total_saved += total_saved_this_round
            return total_saved_this_round
            
        except Exception as e:
            logger.error(f"爬取失败: {str(e)}")
            return 0
    
    def run_continuous(self):
        """持续运行爬虫,每0.5秒爬取一次"""
        logger.info("=" * 60)
        logger.info("开始持续监控上观新闻多个栏目")
        logger.info(f"监控栏目: {', '.join([s['name'] for s in SUBSECTIONS])}")
        logger.info(f"爬取间隔: {CRAWL_INTERVAL}秒")
        logger.info("按 Ctrl+C 停止运行")
        logger.info("=" * 60)
        
        try:
            while True:
                start_time = time.time()
                

                saved_count = self.run_once()
                

                elapsed = time.time() - start_time
                logger.info(f"第 {self.crawl_count} 次爬取完成 | 本次新增: {saved_count} 篇 | 累计保存: {self.total_saved} 篇 | 耗时: {elapsed:.2f}秒")
                logger.info("-" * 60)
                

                time.sleep(CRAWL_INTERVAL)
                
        except KeyboardInterrupt:
            logger.info("")
            logger.info("=" * 60)
            logger.info("收到停止信号,正在退出...")
            logger.info(f"总共执行了 {self.crawl_count} 次爬取")
            logger.info(f"累计保存了 {self.total_saved} 篇新文章")
            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"程序异常退出: {str(e)}")
            raise
    
    def run(self):
        """运行爬虫(单次模式,用于测试)"""
        logger.info("=" * 50)
        logger.info("开始爬取上观新闻多个栏目")
        logger.info(f"栏目列表: {', '.join([s['name'] for s in SUBSECTIONS])}")
        logger.info("=" * 50)
        
        try:
            total_saved = 0
            

            for subsection in SUBSECTIONS:
                subsection_id = subsection['id']
                subsection_name = subsection['name']
                
                logger.info(f"\n正在爬取栏目: {subsection_name} (ID: {subsection_id})")
                
                saved_count = self.crawl_subsection(subsection_id, subsection_name)
                total_saved += saved_count
                
                if saved_count > 0:
                    logger.info(f"栏目 {subsection_name} 保存了 {saved_count} 篇新文章")
            

            logger.info("=" * 50)
            logger.info(f"爬取完成! 共保存 {total_saved} 篇新文章")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"爬虫运行失败: {str(e)}")
            raise




if __name__ == '__main__':
    import sys
    
    crawler = ShobserverCrawler()
    

    if len(sys.argv) > 1 and sys.argv[1] == '--once':

        crawler.run()
    else:

        crawler.run_continuous()

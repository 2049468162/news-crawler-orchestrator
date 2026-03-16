'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
爬虫协调器模块 - 协调各组件完成爬取任务
"""
import time
from src.config import Config
from src.api_client import APIClient
from src.deduplicator import Deduplicator
from src.storage import DataStorage
from src.logger import CrawlerLogger


class Crawler:
    """爬虫协调器"""
    
    def __init__(self, config: Config):
        """
        初始化爬虫协调器
        
        参数:
            config: 配置对象
        """
        self.config = config
        self.api_client = APIClient(config)
        self.deduplicator = Deduplicator(config.HASH_ALGORITHM)
        self.storage = DataStorage(config.OUTPUT_FILE)
        self.logger = CrawlerLogger()
        

        self.deduplicator.load_existing_hashes(config.OUTPUT_FILE)
        self.logger.info("爬虫初始化完成")
    
    def crawl_page(self, page_num: int) -> int:
        """
        爬取单个页面
        
        参数:
            page_num: 页码
        
        返回:
            新文章数量
        """
        new_articles_count = 0
        
        try:
            self.logger.info(f"开始爬取第{page_num}页")
            

            response = self.api_client.fetch_page(page_num)
            self.logger.info(f"成功获取第{page_num}页数据，响应码: 200")
            

            if "news_list" not in response:
                self.logger.warning(f"第{page_num}页响应缺少news_list字段")
                return 0
            
            articles = response["news_list"]
            self.logger.info(f"第{page_num}页共有{len(articles)}篇文章")
            

            for article_data in articles:
                try:

                    if "title" not in article_data or "real_url" not in article_data or "ntime" not in article_data:
                        self.logger.warning("文章缺少必需字段，跳过")
                        continue
                    

                    title = article_data["title"]
                    url = article_data["real_url"]
                    time_str = article_data["ntime"]
                    

                    if url.startswith("//"):
                        url = "https:" + url
                    elif url.startswith("/"):
                        url = "https://hb.dzwww.com" + url
                    elif not url.startswith("http"):
                        url = "https://hb.dzwww.com/" + url
                    

                    url_hash = self.deduplicator.compute_hash(url)
                    

                    if self.deduplicator.is_duplicate(url_hash):
                        self.logger.debug(f"重复文章: {title}")
                        continue
                    

                    article = {
                        "source": "海报时评",
                        "title": title,
                        "url": url,
                        "time": time_str,
                        "hash": url_hash
                    }
                    
                    success = self.storage.save_article(article)
                    if success:
                        self.deduplicator.add_hash(url_hash)
                        new_articles_count += 1
                        self.logger.info(f"新文章: {title} | {url}")
                    else:
                        self.logger.error(f"保存文章失败: {title}")
                
                except Exception as e:
                    self.logger.error(f"处理文章时出错: {e}")
                    continue
            
            self.logger.info(f"第{page_num}页爬取完成，新文章数: {new_articles_count}")
            
        except Exception as e:
            self.logger.error(f"爬取第{page_num}页失败: {type(e).__name__}: {e}")
        
        return new_articles_count
    
    def crawl_round(self) -> int:
        """
        执行一轮爬取（多个页面）
        
        返回:
            本轮新文章总数
        """
        total_new_articles = 0
        
        self.logger.info(f"开始新一轮爬取，共{self.config.PAGES_PER_ROUND}页")
        
        for page_num in range(1, self.config.PAGES_PER_ROUND + 1):

            new_count = self.crawl_page(page_num)
            total_new_articles += new_count
            

            if page_num < self.config.PAGES_PER_ROUND:
                time.sleep(self.config.REQUEST_DELAY)
        
        self.logger.info(f"本轮爬取完成，共获取{total_new_articles}篇新文章")
        
        return total_new_articles

'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
新华社数据获取模块 - 主动发送HTTP请求获取数据
"""

import logging
import time
import json
from typing import List, Dict, Optional
from pathlib import Path
import requests
from src.models import ArticleRecord
from src.parser import parse_json_response, extract_news_list
from src.extractor import extract_article_fields
from src.deduplication import ArticleDeduplicator


try:
    from signature_generator import generate_headers
    SM3_AVAILABLE = True
except ImportError:
    SM3_AVAILABLE = False

logger = logging.getLogger(__name__)


class XinhuaFetcher:
    """新华社数据获取器"""
    
    def __init__(self, config_file: str = "config.json", use_sm3: bool = True):
        """初始化获取器
        
        Args:
            config_file: 配置文件路径
            use_sm3: 是否使用SM3自动签名（默认True）
        """
        self.config = self._load_config(config_file)
        self.base_url = self.config.get("api", {}).get("base_url", "https://mapi.xinhuaxmt.com")
        self.device_id = self.config.get("api", {}).get("device_access_id", "YOUR_DEVICE_ACCESS_ID")
        self.signature = self.config.get("api", {}).get("signature", "")
        self.use_sm3 = use_sm3 and SM3_AVAILABLE
        self.deduplicator = ArticleDeduplicator()
        self.articles: List[ArticleRecord] = []
        

        if use_sm3 and not SM3_AVAILABLE:
            logger.warning("SM3签名生成器不可用，将使用配置文件中的固定签名")
            logger.warning("提示：确保signature_generator.py存在且已安装gmssl库")
        elif self.use_sm3:
            logger.info("✓ SM3自动签名已启用")
        else:
            logger.info("使用配置文件中的固定签名")
        
    def _load_config(self, config_file: str) -> Dict:
        """加载配置文件
        
        Args:
            config_file: 配置文件路径
            
        Returns:
            配置字典
        """
        try:
            config_path = Path(config_file)
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    logger.info(f"已加载配置文件: {config_file}")
                    

                    sig_updated = config.get("api", {}).get("signature_updated_at", "未知")
                    logger.info(f"签名更新时间: {sig_updated}")
                    
                    return config
            else:
                logger.warning(f"配置文件不存在: {config_file}，使用默认配置")
                return {}
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            return {}
    
    def update_signature(self, new_signature: str, save_to_config: bool = True) -> None:
        """更新签名
        
        Args:
            new_signature: 新的签名值
            save_to_config: 是否保存到配置文件
        """
        self.signature = new_signature
        logger.info(f"签名已更新: {new_signature[:16]}...")
        
        if save_to_config:
            try:
                self.config["api"]["signature"] = new_signature
                self.config["api"]["signature_updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                
                with open("config.json", 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
                
                logger.info("签名已保存到配置文件")
            except Exception as e:
                logger.error(f"保存签名到配置文件失败: {e}")
        
    def _build_headers(self, request_body: str = "", timestamp: Optional[int] = None) -> Dict[str, str]:
        """构建请求头
        
        Args:
            request_body: 请求体JSON字符串（用于SM3签名）
            timestamp: 时间戳（毫秒），如果为None则使用当前时间
            
        Returns:
            请求头字典
        """
        if timestamp is None:
            timestamp = int(time.time() * 1000)
        

        if self.use_sm3:
            try:
                headers = generate_headers(
                    timestamp=timestamp,
                    device_access_id=self.device_id,
                    device_net='wifi',
                    longitude=0.0,
                    latitude=0.0,
                    token='',
                    request_body=request_body
                )
                logger.debug(f"使用SM3生成签名: {headers['Signature'][:16]}...")
                return headers
            except Exception as e:
                logger.error(f"SM3签名生成失败: {e}")
                logger.warning("回退到配置文件中的固定签名")
        

        headers = {
            'Device-Net': 'wifi',
            'Device-Access-Id': self.device_id,
            'Latitude': '0.0',
            'Timestamp': str(timestamp),
            'Longitude': '0.0',
            'Signature': self.signature,
            'Content-Type': 'application/json; charset=UTF-8',
            'Host': 'mapi.xinhuaxmt.com',
            'Connection': 'Keep-Alive',
            'Accept-Encoding': 'gzip',
            'User-Agent': 'okhttp/4.9.0'
        }
        return headers
    
    def fetch_column_news(
        self,
        cid: str = "174",
        page_num: int = 1,
        page_size: int = 15
    ) -> Optional[List[ArticleRecord]]:
        """获取栏目新闻列表
        
        Args:
            cid: 栏目ID（默认174为"新华社半月谈"）
            page_num: 页码
            page_size: 每页数量
            
        Returns:
            文章记录列表，失败返回None
        """
        url = f"{self.base_url}/1103/c/youthapi/column/columnnewslist"
        

        payload = {
            "cid": cid,
            "ctype": 1,
            "isPage": True,
            "source": 0,
            "pageNum": page_num,
            "pageSize": page_size
        }
        

        request_body = json.dumps(payload, separators=(',', ':'), ensure_ascii=False)
        
        try:
            logger.info(f"正在获取栏目 {cid} 第 {page_num} 页数据...")
            

            headers = self._build_headers(request_body)
            

            response = requests.post(
                url,
                headers=headers,
                data=request_body,
                timeout=30
            )
            

            response.raise_for_status()
            

            response_data = response.json()
            
            logger.debug(f"响应数据: {json.dumps(response_data, ensure_ascii=False)[:200]}")
            

            if "code" in response_data:
                code = str(response_data.get("code"))
                message = response_data.get("message", "未知错误")
                
                if code == "994":
                    logger.error(f"API返回错误: {message}")
                    logger.error("签名验证失败！请使用抓包工具获取最新的签名")
                    logger.info("提示：")
                    logger.info("  1. 使用Charles/Fiddler等工具抓包")
                    logger.info("  2. 从请求头中复制最新的Signature值")
                    logger.info("  3. 运行: python update_signature.py <新签名>")
                    return None
                elif code != "0" and code != "200":
                    logger.error(f"API返回错误码 {code}: {message}")
                    return None
            

            news_list = extract_news_list(response_data)
            
            if not news_list:
                logger.warning(f"第 {page_num} 页未找到新闻数据")
                return []
            

            articles = []
            for article_data in news_list:
                article = extract_article_fields(article_data)
                if article:

                    if self.deduplicator.add_article(article):
                        articles.append(article)
                        self.articles.append(article)
            
            logger.info(f"第 {page_num} 页获取到 {len(articles)} 篇新文章（去重后）")
            return articles
            
        except requests.RequestException as e:
            logger.error(f"请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_data = e.response.json()
                    logger.error(f"错误详情: {json.dumps(error_data, ensure_ascii=False)}")
                except:
                    logger.error(f"响应内容: {e.response.text[:200]}")
            return None
        except Exception as e:
            logger.error(f"处理响应时出错: {e}")
            return None
    
    def fetch_multiple_pages(
        self,
        cid: str = "174",
        max_pages: int = 5,
        page_size: int = 15,
        delay: float = 0.5
    ) -> List[ArticleRecord]:
        """获取多页数据
        
        Args:
            cid: 栏目ID
            max_pages: 最大页数
            page_size: 每页数量
            delay: 每次请求之间的延迟（秒）
            
        Returns:
            所有文章记录列表
        """
        logger.info(f"开始获取栏目 {cid} 的数据，最多 {max_pages} 页")
        
        all_articles = []
        
        for page_num in range(1, max_pages + 1):
            articles = self.fetch_column_news(cid, page_num, page_size)
            
            if articles is None:
                logger.warning(f"第 {page_num} 页获取失败，停止获取")
                break
            
            if not articles:
                logger.info(f"第 {page_num} 页没有新数据，停止获取")
                break
            
            all_articles.extend(articles)
            

            if page_num < max_pages:
                logger.debug(f"等待 {delay} 秒后继续...")
                time.sleep(delay)
        
        logger.info(f"总共获取到 {len(all_articles)} 篇文章（去重后）")
        return all_articles
    
    def monitor_latest_news(
        self,
        cid: str = "174",
        initial_pages: int = 5,
        page_size: int = 15,
        check_interval: float = 0.5,
        output_file: str = "extracted_articles.json",
        max_articles: int = 1000
    ) -> None:
        """持续监控最新新闻
        
        Args:
            cid: 栏目ID
            initial_pages: 初始获取页数（最多5页）
            page_size: 每页数量
            check_interval: 检查间隔（秒）
            output_file: 输出文件路径
            max_articles: 最大保留文章数（超过后删除最旧的）
        """
        from src.json_writer import write_json_output
        
        logger.info("=" * 60)
        logger.info("启动持续监控模式")
        logger.info("=" * 60)
        logger.info(f"栏目ID: {cid}")
        logger.info(f"初始获取: {initial_pages} 页")
        logger.info(f"检查间隔: {check_interval} 秒")
        logger.info(f"输出文件: {output_file}")
        logger.info(f"最大保留: {max_articles} 篇文章")
        logger.info("按 Ctrl+C 停止监控")
        logger.info("=" * 60)
        
        try:

            logger.info("\n[阶段1] 获取历史数据...")
            initial_articles = self.fetch_multiple_pages(cid, initial_pages, page_size, check_interval)
            
            if initial_articles:
                write_json_output(self.articles, output_file)
                logger.info(f"✓ 初始数据已保存: {len(initial_articles)} 篇文章")
            else:
                logger.warning("⚠ 未获取到初始数据")
            

            logger.info("\n[阶段2] 开始持续监控最新文章...")
            logger.info("监控中... (按 Ctrl+C 停止)\n")
            
            check_count = 0
            new_articles_count = 0
            
            while True:
                check_count += 1
                

                articles = self.fetch_column_news(cid, page_num=1, page_size=page_size)
                
                if articles is None:
                    logger.error("获取失败，等待后重试...")
                    time.sleep(check_interval * 2)
                    continue
                
                if articles:

                    new_articles_count += len(articles)
                    

                    if len(self.articles) > max_articles:
                        removed_count = len(self.articles) - max_articles
                        self.articles = self.articles[-max_articles:]
                        logger.info(f"⚠ 文章数超过限制，删除最旧的 {removed_count} 篇")
                    
                    write_json_output(self.articles, output_file)
                    logger.info(f"✓ 发现 {len(articles)} 篇新文章 | 总计: {len(self.articles)} 篇 | 检查次数: {check_count}")
                else:

                    if check_count % 10 == 0:
                        logger.info(f"暂无新文章 | 总计: {len(self.articles)} 篇 | 检查次数: {check_count}")
                

                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("\n\n" + "=" * 60)
            logger.info("监控已停止")
            logger.info("=" * 60)
            logger.info(f"总检查次数: {check_count}")
            logger.info(f"新增文章: {new_articles_count} 篇")
            logger.info(f"总文章数: {len(self.articles)} 篇")
            logger.info(f"数据已保存到: {output_file}")
            logger.info("=" * 60)
    
    def get_all_articles(self) -> List[ArticleRecord]:
        """获取所有已提取的文章
        
        Returns:
            所有文章记录列表
        """
        return self.articles
    
    def clear_articles(self):
        """清空已提取的文章列表"""
        self.articles = []
        self.deduplicator = ArticleDeduplicator()
        logger.info("已清空文章列表")


def fetch_xinhua_data(
    cid: str = "174",
    max_pages: int = 5,
    page_size: int = 15,
    output_file: str = "fetched_articles.json"
) -> Dict[str, int]:
    """便捷函数：获取新华社数据并保存
    
    Args:
        cid: 栏目ID
        max_pages: 最大页数
        page_size: 每页数量
        output_file: 输出文件路径
        
    Returns:
        统计信息字典
    """
    from src.json_writer import write_json_output
    
    fetcher = XinhuaFetcher()
    articles = fetcher.fetch_multiple_pages(cid, max_pages, page_size)
    
    if articles:
        write_json_output(articles, output_file)
        logger.info(f"数据已保存到 {output_file}")
    
    return {
        "pages_fetched": max_pages,
        "articles_fetched": len(articles),
        "unique_articles": len(articles)
    }


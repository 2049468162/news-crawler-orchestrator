'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""演示脚本 - 使用模拟数据"""
import json
import time
from src.hash_manager import HashManager
from src.storage_manager import StorageManager
from src.logger import setup_logger


def demo():
    """演示系统功能"""
    print("=" * 60)
    print("四川新闻监控系统 - 功能演示")
    print("=" * 60)
    

    logger = setup_logger("INFO")
    

    mock_articles = [
        {
            "news_id": 7223387,
            "news_title": "省委常委会召开会议 传达学习习近平总书记有关重要讲话精神",
            "happen_time": 1769510103000,
            "praise_count": 48,
            "reply_count": 13,
            "review_count": 92437
        },
        {
            "news_id": 7223243,
            "news_title": "文末有福利丨Z世代的年货清单：悦己消费成新趋势",
            "happen_time": 1769519067000,
            "praise_count": 2,
            "reply_count": 0,
            "review_count": 1482
        },
        {
            "news_id": 7223387,
            "news_title": "省委常委会召开会议 传达学习习近平总书记有关重要讲话精神",
            "happen_time": 1769510103000,
            "praise_count": 50,
            "reply_count": 15,
            "review_count": 95000
        }
    ]
    

    print("\n1. 初始化组件...")
    hash_manager = HashManager()
    storage_manager = StorageManager("demo_articles.json")
    print("   ✓ 哈希管理器已初始化")
    print("   ✓ 存储管理器已初始化")
    

    print("\n2. 处理模拟文章...")
    for i, article in enumerate(mock_articles, 1):
        print(f"\n   文章 {i}:")
        print(f"   标题: {article['news_title'][:40]}...")
        print(f"   ID: {article['news_id']}")
        

        hash_value = hash_manager.compute_hash(article)
        print(f"   哈希: {hash_value[:16]}...")
        

        if hash_manager.is_duplicate(hash_value):
            logger.info(f"   ⚠ 检测到重复文章 (ID: {article['news_id']})")
            continue
        

        storage_manager.save_article(article, hash_value)
        hash_manager.add_hash(hash_value)
        logger.info(f"   ✓ 已存储新文章 (ID: {article['news_id']})")
    

    print("\n3. 查看存储结果...")
    articles = storage_manager.load_existing_articles()
    print(f"   总共存储: {len(articles)} 篇文章")
    print(f"   哈希数量: {hash_manager.get_hash_count()}")
    
    print("\n4. 存储的文章列表:")
    for i, article in enumerate(articles, 1):
        print(f"   {i}. {article['title'][:50]}...")
        print(f"      时间: {article['time']}")
        print(f"      点赞: {article['like_count']}, 评论: {article['comment_count']}")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
    print(f"\n查看 'demo_articles.json' 文件了解存储格式")
    print("运行 'python main.py' 启动实时监控")


if __name__ == '__main__':
    demo()

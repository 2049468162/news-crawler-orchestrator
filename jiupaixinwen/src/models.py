'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
数据模型定义
"""

from dataclasses import dataclass


@dataclass
class Article:
    """
    文章数据模型
    
    属性:
        title: 文章标题
        url: 文章URL
        time: 发布时间（格式：YYYY-MM-DD HH:MM:SS）
        url_hash: URL的MD5哈希值
        category: 文章分类（默认为"九派时评"）
    """
    title: str
    url: str
    time: str
    url_hash: str
    category: str = "九派时评"

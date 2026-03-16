'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
日志记录器模块
"""

import logging
import sys


def setup_logger() -> logging.Logger:
    """
    配置并返回日志记录器
    
    返回:
        配置好的Logger对象
    """

    logger = logging.getLogger("jiupai_crawler")
    logger.setLevel(logging.INFO)
    

    if logger.handlers:
        return logger
    

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    

    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    

    logger.addHandler(console_handler)
    
    return logger

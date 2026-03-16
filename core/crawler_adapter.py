#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
爬虫适配器模块
Crawler Adapter Module

将现有的11个爬虫脚本适配到并发执行框架
提供统一的爬虫执行接口
"""

import os
import sys
import importlib.util
import subprocess
from typing import Dict, Any, Optional
from pathlib import Path
from core.log_manager import get_log_manager


class CrawlerAdapter:
    """
    爬虫适配器
    
    负责加载和执行各个爬虫子目录中的爬虫脚本
    """
    

    CRAWLER_MAPPING = {
        "川观新闻": "chuanguanxinwen/sichuan-news-monitor",
        "新华社新闻": "xinhuashe",
        "财新新闻": "caixin",
        "上观新闻": "shangguanxinwen",
        "时刻新闻": "shikexinwen",
        "封面新闻": "fengmian",
        "顶端新闻": "dinduanxinwen",
        "海报新闻": "haibaoxinwen",
        "湖北新闻": "hubeiribao",
        "九派新闻": "jiupaixinwen",
        "百度时评": "baidushiping"
    }
    

    MAIN_FILE_MAPPING = {
        "川观新闻": "main.py",
        "新华社新闻": "fetch_xinhua.py",
        "财新新闻": "src/main.py",
        "上观新闻": "shobserver_crawler.py",
        "时刻新闻": "src/main.py",
        "封面新闻": "fengmian_pinglun_spider.py",
        "顶端新闻": "main.py",
        "海报新闻": "main.py",
        "湖北新闻": "main.py",
        "九派新闻": "main.py",
        "百度时评": "baidu_shiping_crawler.py"
    }
    
    def __init__(self, task_name: str):
        """
        初始化爬虫适配器
        
        Args:
            task_name: 任务名称（如"川观新闻"）
        """
        self.task_name = task_name
        self.log_manager = get_log_manager()
        

        self.crawler_dir = self.CRAWLER_MAPPING.get(task_name)
        if not self.crawler_dir:
            raise ValueError(f"未知的爬虫任务：{task_name}")
        

        self.main_file = self.MAIN_FILE_MAPPING.get(task_name)
        if not self.main_file:
            raise ValueError(f"未配置主程序文件：{task_name}")
        

        self.crawler_path = Path(self.crawler_dir)
        self.main_file_path = self.crawler_path / self.main_file
        

        if not self.crawler_path.exists():
            raise FileNotFoundError(f"爬虫目录不存在：{self.crawler_path}")
        
        if not self.main_file_path.exists():
            raise FileNotFoundError(f"主程序文件不存在：{self.main_file_path}")
        
        self.log_manager.debug(
            f"爬虫适配器初始化完成：{task_name}",
            task_name,
            "爬虫适配器"
        )
    
    def run_as_subprocess(self, timeout: Optional[int] = None) -> tuple[bool, str]:
        """
        以子进程方式运行爬虫
        
        Args:
            timeout: 超时时间（秒），None表示不限制
            
        Returns:
            (是否成功, 输出信息)
        """
        try:
            self.log_manager.info(
                f"启动爬虫子进程：{self.task_name}",
                self.task_name,
                "爬虫适配器"
            )
            

            cmd = [sys.executable, self.main_file]
            

            result = subprocess.run(
                cmd,
                cwd=str(self.crawler_path),
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding='utf-8',
                errors='ignore'
            )
            

            if result.returncode == 0:
                self.log_manager.info(
                    f"爬虫执行成功：{self.task_name}",
                    self.task_name,
                    "爬虫适配器"
                )
                return True, result.stdout
            else:
                error_msg = result.stderr or result.stdout
                self.log_manager.error(
                    f"爬虫执行失败：{self.task_name}，错误：{error_msg}",
                    self.task_name,
                    "爬虫适配器"
                )
                return False, error_msg
                
        except subprocess.TimeoutExpired:
            error_msg = f"爬虫执行超时：{timeout}秒"
            self.log_manager.error(
                error_msg,
                self.task_name,
                "爬虫适配器"
            )
            return False, error_msg
            
        except Exception as e:
            error_msg = f"爬虫执行异常：{e}"
            self.log_manager.error(
                error_msg,
                self.task_name,
                "爬虫适配器",
                exc_info=True
            )
            return False, error_msg
    
    def get_crawler_info(self) -> Dict[str, Any]:
        """
        获取爬虫信息
        
        Returns:
            爬虫信息字典
        """
        return {
            "task_name": self.task_name,
            "crawler_dir": str(self.crawler_dir),
            "main_file": str(self.main_file),
            "full_path": str(self.main_file_path),
            "exists": self.main_file_path.exists()
        }


def get_crawler_adapter(task_name: str) -> CrawlerAdapter:
    """
    获取爬虫适配器实例
    
    Args:
        task_name: 任务名称
        
    Returns:
        CrawlerAdapter实例
    """
    return CrawlerAdapter(task_name)

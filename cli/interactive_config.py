#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
交互式配置模块
Interactive Config Module

提供CLI的交互式配置功能
"""

from typing import List
from core.config_manager import get_config_manager
from cli.terminal_formatter import get_formatter


class InteractiveConfig:
    """
    交互式配置管理器
    
    处理CLI的配置交互
    """
    

    TASK_NAMES = [
        "川观新闻", "新华社新闻", "财新新闻", "上观新闻", "时刻新闻",
        "封面新闻", "顶端新闻", "海报新闻", "湖北新闻", "九派新闻", "百度时评"
    ]
    
    def __init__(self):
        """初始化交互式配置管理器"""
        self.config_manager = get_config_manager()
        self.formatter = get_formatter()
    
    def configure_ip_pool(self):
        """配置IP池"""
        self.formatter.print_header("配置IP池")
        print()
        

        config = self.config_manager.load_config()
        current_ips = config.get("ip_pool_list", [])
        
        if current_ips:
            self.formatter.print_config(f"当前IP池（共{len(current_ips)}个）：")
            for i, ip in enumerate(current_ips, 1):
                print(f"  {i}. {ip}")
            print()
        else:
            self.formatter.print_config("当前IP池为空，将使用本地IP")
            print()
        

        choice = self.formatter.input_colored("是否修改IP池配置？(y/n): ", 'yellow')
        
        if choice.lower() != 'y':
            self.formatter.print_prompt("已取消配置")
            return
        

        print()
        self.formatter.print_prompt("请输入IP/API地址，每行一个")
        self.formatter.print_prompt("输入 'end' 结束输入，输入 'clear' 清空IP池")
        print()
        
        new_ips = []
        while True:
            ip = input("IP/API: ").strip()
            
            if ip.lower() == 'end':
                break
            elif ip.lower() == 'clear':
                new_ips = []
                self.formatter.print_warning("IP池已清空")
                break
            elif ip:
                new_ips.append(ip)
                self.formatter.print_success(f"已添加：{ip}")
        

        self.config_manager.set_config("ip_pool_list", new_ips)
        self.config_manager.save_config()
        
        print()
        if new_ips:
            self.formatter.print_success(f"IP池配置成功，共 {len(new_ips)} 个地址")
        else:
            self.formatter.print_config("IP池已清空，将使用本地IP")
    
    def configure_interval(self):
        """配置运行间隔"""
        self.formatter.print_header("配置运行间隔")
        print()
        

        config = self.config_manager.load_config()
        current_interval = config.get("task_interval", 500)
        
        self.formatter.print_config(f"当前运行间隔：{current_interval} 毫秒")
        print()
        

        while True:
            try:
                interval_str = self.formatter.input_colored(
                    "请输入新的运行间隔（100-86400000毫秒，直接回车保持不变）: ",
                    'yellow'
                )
                
                if not interval_str:
                    self.formatter.print_prompt("已取消配置")
                    return
                
                interval = int(interval_str)
                

                is_valid, msg = self.config_manager.validate_interval(interval)
                if not is_valid:
                    self.formatter.print_error(msg)
                    continue
                

                self.config_manager.set_config("task_interval", interval)
                self.config_manager.save_config()
                
                print()
                self.formatter.print_success(f"运行间隔配置成功：{interval} 毫秒")
                break
                
            except ValueError:
                self.formatter.print_error("请输入有效的数字")
    
    def configure_tasks(self):
        """配置任务勾选"""
        self.formatter.print_header("配置任务勾选")
        print()
        

        config = self.config_manager.load_config()
        current_tasks = config.get("selected_tasks", [])
        
        self.formatter.print_config(f"当前已勾选 {len(current_tasks)} 个任务：")
        for task in current_tasks:
            print(f"  ✓ {task}")
        print()
        

        self.formatter.print_prompt("可选任务列表：")
        for i, task in enumerate(self.TASK_NAMES, 1):
            status = "✓" if task in current_tasks else " "
            print(f"  {i}. [{status}] {task}")
        print()
        

        self.formatter.print_prompt("请输入要勾选的任务序号（多个用逗号分隔）")
        self.formatter.print_prompt("输入 'all' 全选，'none' 全不选，直接回车保持不变")
        print()
        
        choice = self.formatter.input_colored("选择: ", 'yellow').strip()
        
        if not choice:
            self.formatter.print_prompt("已取消配置")
            return
        

        new_tasks = []
        
        if choice.lower() == 'all':
            new_tasks = self.TASK_NAMES.copy()
        elif choice.lower() == 'none':
            new_tasks = []
        else:
            try:

                indices = [int(x.strip()) for x in choice.split(',')]
                for idx in indices:
                    if 1 <= idx <= len(self.TASK_NAMES):
                        task = self.TASK_NAMES[idx - 1]
                        if task not in new_tasks:
                            new_tasks.append(task)
                    else:
                        self.formatter.print_warning(f"无效序号：{idx}")
            except ValueError:
                self.formatter.print_error("输入格式错误")
                return
        

        self.config_manager.set_config("selected_tasks", new_tasks)
        self.config_manager.save_config()
        
        print()
        if new_tasks:
            self.formatter.print_success(f"已勾选 {len(new_tasks)} 个任务：")
            for task in new_tasks:
                print(f"  ✓ {task}")
        else:
            self.formatter.print_warning("未勾选任何任务")
    
    def view_config(self):
        """查看当前配置"""
        self.formatter.print_header("当前配置")
        print()
        
        config = self.config_manager.load_config()
        

        ip_pool = config.get("ip_pool_list", [])
        self.formatter.print_key_value("IP池数量", str(len(ip_pool)))
        if ip_pool:
            for i, ip in enumerate(ip_pool, 1):
                print(f"    {i}. {ip}")
        else:
            print(f"    （空，将使用本地IP）")
        print()
        

        interval = config.get("task_interval", 500)
        self.formatter.print_key_value("运行间隔", f"{interval} 毫秒")
        print()
        

        selected_tasks = config.get("selected_tasks", [])
        self.formatter.print_key_value("已勾选任务", f"{len(selected_tasks)} 个")
        for task in selected_tasks:
            print(f"    ✓ {task}")
        print()
        

        max_switch = config.get("max_ip_switch", 3)
        self.formatter.print_key_value("最大IP切换次数", f"{max_switch} 次")
        print()
        

        last_status = config.get("last_run_status", "stopped")
        last_time = config.get("last_run_time", "")
        self.formatter.print_key_value("上次运行状态", last_status)
        if last_time:
            self.formatter.print_key_value("上次运行时间", last_time)
        
        print()
        self.formatter.print_separator()



_interactive_config = None


def get_interactive_config() -> InteractiveConfig:
    """
    获取交互式配置管理器单例
    
    Returns:
        InteractiveConfig实例
    """
    global _interactive_config
    if _interactive_config is None:
        _interactive_config = InteractiveConfig()
    return _interactive_config

#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
指令处理器模块
Command Handler Module

处理CLI指令的注册、解析和执行
"""

from typing import Dict, Callable, Optional, List
from cli.terminal_formatter import get_formatter


class Command:
    """指令类"""
    
    def __init__(self, name: str, description: str, handler: Callable,
                 aliases: Optional[List[str]] = None):
        """
        初始化指令
        
        Args:
            name: 指令名称
            description: 指令描述
            handler: 处理函数
            aliases: 别名列表
        """
        self.name = name
        self.description = description
        self.handler = handler
        self.aliases = aliases or []


class CommandHandler:
    """
    指令处理器
    
    管理所有CLI指令的注册和执行
    """
    
    def __init__(self):
        """初始化指令处理器"""
        self.commands: Dict[str, Command] = {}
        self.formatter = get_formatter()
    
    def register(self, name: str, description: str, handler: Callable,
                aliases: Optional[List[str]] = None):
        """
        注册指令
        
        Args:
            name: 指令名称
            description: 指令描述
            handler: 处理函数
            aliases: 别名列表
        """
        command = Command(name, description, handler, aliases)
        self.commands[name] = command
        

        if aliases:
            for alias in aliases:
                self.commands[alias] = command
    
    def execute(self, command_str: str) -> bool:
        """
        执行指令
        
        Args:
            command_str: 指令字符串
            
        Returns:
            是否继续运行（False表示退出）
        """

        parts = command_str.strip().split()
        if not parts:
            return True
        
        cmd_name = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        

        command = self.commands.get(cmd_name)
        
        if command is None:
            self.formatter.print_error(f"未知指令：{cmd_name}")
            self.formatter.print_prompt("输入 'help' 查看可用指令")
            return True
        

        try:
            result = command.handler(*args)
            

            if result is False:
                return False
            
            return True
            
        except TypeError as e:
            self.formatter.print_error(f"指令参数错误：{e}")
            return True
        except Exception as e:
            self.formatter.print_error(f"指令执行失败：{e}")
            return True
    
    def print_help(self):
        """打印帮助信息"""
        self.formatter.print_header("可用指令列表")
        print()
        

        unique_commands = {}
        for cmd in self.commands.values():
            if cmd.name not in unique_commands:
                unique_commands[cmd.name] = cmd
        

        sorted_commands = sorted(unique_commands.values(), key=lambda x: x.name)
        

        for cmd in sorted_commands:
            cmd_text = self.formatter.colorize(cmd.name, 'cyan', 'bold')
            

            if cmd.aliases:
                aliases_text = self.formatter.colorize(
                    f" (别名: {', '.join(cmd.aliases)})",
                    'bright_black'
                )
                cmd_text += aliases_text
            
            print(f"  {cmd_text}")
            print(f"    {cmd.description}")
            print()
        
        self.formatter.print_separator()
    
    def get_command_names(self) -> List[str]:
        """
        获取所有指令名称
        
        Returns:
            指令名称列表
        """
        return list(set(cmd.name for cmd in self.commands.values()))



_handler = None


def get_command_handler() -> CommandHandler:
    """
    获取指令处理器单例
    
    Returns:
        CommandHandler实例
    """
    global _handler
    if _handler is None:
        _handler = CommandHandler()
    return _handler

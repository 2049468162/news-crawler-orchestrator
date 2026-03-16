#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
终端格式化模块
Terminal Formatter Module

提供彩色输出、表格格式化、进度条等终端显示功能
"""

import sys
import platform
from typing import Optional


class TerminalFormatter:
    """
    终端格式化器
    
    支持ANSI颜色输出和格式化显示
    """
    

    COLORS = {
        'black': '\033[30m',
        'red': '\033[31m',
        'green': '\033[32m',
        'yellow': '\033[33m',
        'blue': '\033[34m',
        'magenta': '\033[35m',
        'cyan': '\033[36m',
        'white': '\033[37m',
        'bright_black': '\033[90m',
        'bright_red': '\033[91m',
        'bright_green': '\033[92m',
        'bright_yellow': '\033[93m',
        'bright_blue': '\033[94m',
        'bright_magenta': '\033[95m',
        'bright_cyan': '\033[96m',
        'bright_white': '\033[97m',
        'reset': '\033[0m'
    }
    

    STYLES = {
        'bold': '\033[1m',
        'dim': '\033[2m',
        'italic': '\033[3m',
        'underline': '\033[4m',
        'blink': '\033[5m',
        'reverse': '\033[7m',
        'hidden': '\033[8m',
        'reset': '\033[0m'
    }
    
    def __init__(self, enable_color: bool = True):
        """
        初始化终端格式化器
        
        Args:
            enable_color: 是否启用颜色输出
        """

        self.color_supported = self._check_color_support()
        self.enable_color = enable_color and self.color_supported
    
    def _check_color_support(self) -> bool:
        """
        检测终端是否支持ANSI颜色
        
        Returns:
            是否支持颜色
        """

        if platform.system() == 'Windows':
            try:

                import ctypes
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
                return True
            except:
                return False
        

        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()
    
    def colorize(self, text: str, color: str, style: Optional[str] = None) -> str:
        """
        为文本添加颜色
        
        Args:
            text: 文本内容
            color: 颜色名称
            style: 样式名称（可选）
            
        Returns:
            带颜色的文本
        """
        if not self.enable_color:
            return text
        
        color_code = self.COLORS.get(color, '')
        style_code = self.STYLES.get(style, '') if style else ''
        reset_code = self.COLORS['reset']
        
        return f"{style_code}{color_code}{text}{reset_code}"
    
    def print_colored(self, text: str, color: str, style: Optional[str] = None):
        """
        打印彩色文本
        
        Args:
            text: 文本内容
            color: 颜色名称
            style: 样式名称（可选）
        """
        print(self.colorize(text, color, style))
    
    def print_config(self, text: str):
        """打印配置信息（蓝色）"""
        self.print_colored(f"【配置】{text}", 'blue')
    
    def print_running(self, text: str):
        """打印运行状态（绿色）"""
        self.print_colored(f"【运行】{text}", 'green')
    
    def print_warning(self, text: str):
        """打印警告信息（黄色）"""
        self.print_colored(f"【警告】{text}", 'yellow')
    
    def print_error(self, text: str):
        """打印错误信息（红色）"""
        self.print_colored(f"【错误】{text}", 'red', 'bold')
    
    def print_prompt(self, text: str):
        """打印提示信息（白色）"""
        self.print_colored(f"【提示】{text}", 'white')
    
    def print_success(self, text: str):
        """打印成功信息（亮绿色）"""
        self.print_colored(f"【成功】{text}", 'bright_green', 'bold')
    
    def print_header(self, text: str, width: int = 60):
        """
        打印标题
        
        Args:
            text: 标题文本
            width: 宽度
        """
        separator = "=" * width
        self.print_colored(separator, 'cyan')
        self.print_colored(text.center(width), 'cyan', 'bold')
        self.print_colored(separator, 'cyan')
    
    def print_separator(self, width: int = 60, char: str = '-'):
        """
        打印分隔线
        
        Args:
            width: 宽度
            char: 分隔符字符
        """
        print(char * width)
    
    def print_table(self, headers: list, rows: list, col_widths: Optional[list] = None):
        """
        打印表格
        
        Args:
            headers: 表头列表
            rows: 数据行列表
            col_widths: 列宽列表（可选）
        """
        if not col_widths:

            col_widths = []
            for i in range(len(headers)):
                max_width = len(str(headers[i]))
                for row in rows:
                    if i < len(row):
                        max_width = max(max_width, len(str(row[i])))
                col_widths.append(max_width + 2)
        

        header_line = "│".join(
            str(headers[i]).center(col_widths[i])
            for i in range(len(headers))
        )
        separator = "─" * (sum(col_widths) + len(headers) - 1)
        
        self.print_colored(separator, 'cyan')
        self.print_colored(header_line, 'cyan', 'bold')
        self.print_colored(separator, 'cyan')
        

        for row in rows:
            row_line = "│".join(
                str(row[i]).ljust(col_widths[i]) if i < len(row) else " " * col_widths[i]
                for i in range(len(headers))
            )
            print(row_line)
        
        print(separator)
    
    def print_progress_bar(self, current: int, total: int, width: int = 40,
                          prefix: str = "", suffix: str = ""):
        """
        打印进度条
        
        Args:
            current: 当前进度
            total: 总数
            width: 进度条宽度
            prefix: 前缀文本
            suffix: 后缀文本
        """
        if total == 0:
            percent = 0
        else:
            percent = current / total
        
        filled = int(width * percent)
        bar = "█" * filled + "░" * (width - filled)
        percent_str = f"{percent * 100:.1f}%"
        
        output = f"\r{prefix} |{bar}| {percent_str} {suffix}"
        
        if self.enable_color:

            output = output.replace(bar, self.colorize(bar, 'green'))
        
        print(output, end='', flush=True)
        

        if current >= total:
            print()
    
    def clear_line(self):
        """清除当前行"""
        print('\r' + ' ' * 80 + '\r', end='', flush=True)
    
    def print_menu(self, title: str, options: list):
        """
        打印菜单
        
        Args:
            title: 菜单标题
            options: 选项列表，每项为(编号, 描述)元组
        """
        self.print_header(title)
        print()
        
        for num, desc in options:
            self.print_colored(f"  {num}. {desc}", 'white')
        
        print()
        self.print_separator()
    
    def print_key_value(self, key: str, value: str, key_width: int = 20):
        """
        打印键值对
        
        Args:
            key: 键
            value: 值
            key_width: 键的宽度
        """
        key_colored = self.colorize(f"{key}:".ljust(key_width), 'cyan')
        print(f"{key_colored} {value}")
    
    def input_colored(self, prompt: str, color: str = 'yellow') -> str:
        """
        彩色输入提示
        
        Args:
            prompt: 提示文本
            color: 颜色
            
        Returns:
            用户输入
        """
        colored_prompt = self.colorize(prompt, color)
        return input(colored_prompt)



_formatter = None


def get_formatter() -> TerminalFormatter:
    """
    获取终端格式化器单例
    
    Returns:
        TerminalFormatter实例
    """
    global _formatter
    if _formatter is None:
        _formatter = TerminalFormatter()
    return _formatter

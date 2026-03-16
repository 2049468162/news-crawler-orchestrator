#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
CLI主程序模块
CLI Main Module

命令行界面的主程序入口
"""

import sys
import signal
import time
from core.config_manager import get_config_manager
from core.control_manager import get_control_manager, ControlStatus
from core.log_manager import get_log_manager
from cli.terminal_formatter import get_formatter
from cli.command_handler import get_command_handler
from cli.interactive_config import get_interactive_config


class CLIMain:
    """
    CLI主程序类
    
    管理命令行界面的主循环和交互
    """
    
    def __init__(self):
        """初始化CLI主程序"""
        self.config_manager = get_config_manager()
        self.control_manager = get_control_manager()
        self.log_manager = get_log_manager()
        self.formatter = get_formatter()
        self.command_handler = get_command_handler()
        self.interactive_config = get_interactive_config()
        
        self.running = True
        

        signal.signal(signal.SIGINT, self._signal_handler)
        

        self._register_commands()
    
    def _signal_handler(self, signum, frame):
        """
        信号处理器（Ctrl+C）
        
        Args:
            signum: 信号编号
            frame: 当前栈帧
        """
        print()
        self.formatter.print_warning("检测到 Ctrl+C，正在停止所有任务...")
        

        if self.control_manager.is_running():
            self.control_manager.stop_control()
        
        self.formatter.print_success("程序已安全退出")
        sys.exit(0)
    
    def _register_commands(self):
        """注册所有CLI指令"""

        self.command_handler.register(
            "help",
            "显示帮助信息",
            lambda: self.command_handler.print_help(),
            aliases=['h', '?']
        )
        

        self.command_handler.register(
            "config",
            "查看当前配置",
            lambda: self.interactive_config.view_config(),
            aliases=['c', 'conf']
        )
        

        self.command_handler.register(
            "ip",
            "配置IP池",
            lambda: self.interactive_config.configure_ip_pool()
        )
        

        self.command_handler.register(
            "interval",
            "配置运行间隔",
            lambda: self.interactive_config.configure_interval(),
            aliases=['i']
        )
        

        self.command_handler.register(
            "tasks",
            "配置任务勾选",
            lambda: self.interactive_config.configure_tasks(),
            aliases=['t']
        )
        

        self.command_handler.register(
            "start",
            "启动所有勾选的任务",
            lambda: self._start_tasks(),
            aliases=['s', 'run']
        )
        

        self.command_handler.register(
            "stop",
            "停止所有运行中的任务",
            lambda: self._stop_tasks()
        )
        

        self.command_handler.register(
            "status",
            "查看任务运行状态",
            lambda: self._show_status(),
            aliases=['st']
        )
        

        self.command_handler.register(
            "exit",
            "退出程序",
            lambda: self._exit_program(),
            aliases=['quit', 'q']
        )
    
    def _start_tasks(self):
        """启动任务"""

        if not self.control_manager.can_start():
            status = self.control_manager.get_status()
            self.formatter.print_error(f"当前状态为 {status.value}，无法启动")
            return
        

        success, msg = self.control_manager.start_control()
        
        if success:
            self.formatter.print_success(msg)
            

            config = self.config_manager.load_config()
            selected_tasks = config.get("selected_tasks", [])
            interval = config.get("task_interval", 500)
            
            print()
            self.formatter.print_running(f"共 {len(selected_tasks)} 个任务正在运行")
            self.formatter.print_running(f"运行间隔：{interval} 毫秒")
            print()
            self.formatter.print_prompt("输入 'stop' 停止任务，'status' 查看状态")
        else:
            self.formatter.print_error(msg)
    
    def _stop_tasks(self):
        """停止任务"""

        if not self.control_manager.can_stop():
            self.formatter.print_error("当前没有运行中的任务")
            return
        

        self.formatter.print_warning("正在停止所有任务，请稍候...")
        success, msg = self.control_manager.stop_control()
        
        if success:
            self.formatter.print_success(msg)
            

            stats = self.control_manager.get_statistics()
            print()
            self.formatter.print_config(f"运行时长：{stats['run_duration']:.2f} 秒")
            self.formatter.print_config(f"完成任务：{stats['completed_tasks']} 个")
            self.formatter.print_config(f"失败任务：{stats['failed_tasks']} 个")
        else:
            self.formatter.print_error(msg)
    
    def _show_status(self):
        """显示任务状态"""
        stats = self.control_manager.get_statistics()
        
        self.formatter.print_header("任务运行状态")
        print()
        

        status = stats['control_status']
        status_color = 'green' if status == 'running' else 'white'
        status_text = self.formatter.colorize(status.upper(), status_color, 'bold')
        self.formatter.print_key_value("控制状态", status_text)
        

        if stats['start_time']:
            self.formatter.print_key_value("启动时间", stats['start_time'])
            self.formatter.print_key_value("运行时长", f"{stats['run_duration']:.2f} 秒")
        
        print()
        

        self.formatter.print_key_value("总任务数", str(stats['total_tasks']))
        self.formatter.print_key_value("运行中", str(stats['running_tasks']))
        self.formatter.print_key_value("已完成", str(stats['completed_tasks']))
        self.formatter.print_key_value("已失败", str(stats['failed_tasks']))
        self.formatter.print_key_value("已停止", str(stats['stopped_tasks']))
        
        print()
        self.formatter.print_separator()
    
    def _exit_program(self) -> bool:
        """
        退出程序
        
        Returns:
            False表示退出主循环
        """

        if self.control_manager.is_running():
            print()
            choice = self.formatter.input_colored(
                "当前有任务在运行，是否确定退出？(y/n): ",
                'yellow'
            )
            
            if choice.lower() != 'y':
                self.formatter.print_prompt("已取消退出")
                return True
            

            self.formatter.print_warning("正在停止所有任务...")
            self.control_manager.stop_control()
        
        self.formatter.print_success("感谢使用，再见！")
        return False
    
    def print_welcome(self):
        """打印欢迎信息"""
        self.formatter.print_header("多爬虫任务管理程序 - CLI模式")
        print()
        

        config = self.config_manager.load_config()
        
        ip_pool = config.get("ip_pool_list", [])
        interval = config.get("task_interval", 500)
        selected_tasks = config.get("selected_tasks", [])
        
        self.formatter.print_config(f"IP池：{len(ip_pool)} 个地址")
        self.formatter.print_config(f"运行间隔：{interval} 毫秒")
        self.formatter.print_config(f"已勾选任务：{len(selected_tasks)} 个")
        
        print()
        self.formatter.print_prompt("输入 'help' 查看可用指令")
        self.formatter.print_separator()
    
    def run(self):
        """运行CLI主循环"""

        self.print_welcome()
        

        while self.running:
            try:

                print()
                command = self.formatter.input_colored(">>> ", 'cyan')
                

                continue_running = self.command_handler.execute(command)
                
                if not continue_running:
                    break
                    
            except KeyboardInterrupt:

                break
            except EOFError:

                print()
                break
            except Exception as e:
                self.formatter.print_error(f"发生异常：{e}")


def main():
    """CLI主程序入口"""
    cli = CLIMain()
    cli.run()


if __name__ == "__main__":
    main()

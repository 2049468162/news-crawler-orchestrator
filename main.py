#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【iron-dle】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
多爬虫任务管理程序 - 主入口
Multi-Crawler Task Management System - Main Entry Point

支持GUI和CLI双界面启动
使用方法：
    python main.py
    python main.py --gui
    python main.py --cli
    python main.py --help

作者：iron-dle
版本：V1.0
"""

import sys
import argparse


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='多爬虫任务管理程序 - 支持11个新闻爬虫的统一管理和并发运行',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例：
  python main.py          启动GUI界面（默认）
  python main.py --gui    启动GUI界面
  python main.py --cli    启动CLI界面
        '''
    )
    
    parser.add_argument(
        '--gui',
        action='store_true',
        help='启动GUI界面（PyQt5）'
    )
    
    parser.add_argument(
        '--cli',
        action='store_true',
        help='启动CLI界面（命令行）'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='多爬虫任务管理程序 V1.0'
    )
    
    return parser.parse_args()


def start_gui():
    """启动GUI界面"""
    try:
        from gui.main_window import MainWindow
        from gui.disclaimer_dialog import DisclaimerDialog
        from PyQt5.QtWidgets import QApplication
        
        app = QApplication(sys.argv)
        

        disclaimer = DisclaimerDialog()
        result = disclaimer.exec_()
        
        if result == DisclaimerDialog.Accepted and disclaimer.is_accepted():

            window = MainWindow()
            window.show()
            sys.exit(app.exec_())
        else:

            print("用户未同意免责声明，程序退出")
            sys.exit(0)
        
    except ImportError as e:
        print(f"错误：无法启动GUI界面，请确保已安装PyQt5")
        print(f"安装命令：pip install PyQt5")
        print(f"详细错误：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"GUI启动失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def start_cli():
    """启动CLI界面"""
    try:
        from cli.cli_main import main as cli_main
        
        cli_main()
        
    except Exception as e:
        print(f"CLI启动失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """主函数"""
    args = parse_arguments()
    

    if args.cli:
        print("正在启动CLI界面...")
        start_cli()
    else:

        print("正在启动GUI界面...")
        start_gui()


if __name__ == '__main__':
    main()

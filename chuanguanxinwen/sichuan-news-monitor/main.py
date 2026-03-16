'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""四川新闻监控系统主程序"""
import argparse
import signal
import sys
from src.config_manager import ConfigManager
from src.monitor import Monitor
from src.logger import setup_logger



monitor_instance = None


def signal_handler(signum, frame):
    """
    信号处理器
    
    Args:
        signum: 信号编号
        frame: 当前栈帧
    """
    global monitor_instance
    if monitor_instance:
        monitor_instance.stop()
    sys.exit(0)


def main():
    """主函数"""
    global monitor_instance
    

    parser = argparse.ArgumentParser(description='四川新闻监控系统')
    parser.add_argument(
        '--config',
        default='config.json',
        help='配置文件路径（默认: config.json）'
    )
    args = parser.parse_args()
    
    try:

        config = ConfigManager(args.config)
        

        logger = setup_logger(config.get_log_level())
        

        monitor_instance = Monitor(config)
        

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        

        monitor_instance.start()
        
    except FileNotFoundError as e:
        print(f"错误: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"配置错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"未知错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

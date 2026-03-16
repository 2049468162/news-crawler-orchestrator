#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
GUI主窗口模块
Main Window Module

整合所有GUI组件的主窗口
"""

import sys
import threading
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QMessageBox, QSplitter)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
from gui.styles import DarkTechStyles
from gui.disclaimer_dialog import DisclaimerDialog
from gui.config_widget import ConfigWidget
from gui.task_selector_widget import TaskSelectorWidget
from gui.control_widget import ControlWidget
from gui.log_display_widget import LogDisplayWidget
from core.control_manager import get_control_manager
from core.log_manager import get_log_manager


class ControlThread(QThread):
    """
    控制线程类
    
    在后台线程中执行启动/停止操作，避免阻塞GUI
    """
    

    finished = pyqtSignal(bool, str)
    
    def __init__(self, operation, control_manager):
        """
        初始化控制线程
        
        Args:
            operation: 操作类型 ("start" 或 "stop")
            control_manager: 控制管理器实例
        """
        super().__init__()
        self.operation = operation
        self.control_manager = control_manager
    
    def run(self):
        """执行操作"""
        try:
            if self.operation == "start":
                success, msg = self.control_manager.start_control()
            elif self.operation == "stop":
                success, msg = self.control_manager.stop_control(wait=True, timeout=2.0)
            else:
                success, msg = False, f"未知操作：{self.operation}"
            
            self.finished.emit(success, msg)
        except Exception as e:
            self.finished.emit(False, f"操作异常：{e}")


class MainWindow(QMainWindow):
    """
    主窗口类
    
    整合所有功能组件
    """
    
    def __init__(self):
        """初始化主窗口"""
        super().__init__()
        self.control_manager = get_control_manager()
        self.log_manager = get_log_manager()
        

        self.control_thread = None
        

        self.init_ui()
        self.connect_signals()
    
    def init_ui(self):
        """初始化UI"""

        self.setWindowTitle("多爬虫任务管理程序 - PyQt5")
        self.setMinimumSize(1200, 800)
        

        self.setStyleSheet(DarkTechStyles.get_complete_stylesheet())
        

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        

        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        

        title_label = QLabel("多爬虫任务管理程序")
        title_label.setProperty("class", "title")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {DarkTechStyles.COLOR_THEME_MAIN};
                padding: 10px;
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                border-radius: 6px;
            }}
        """)
        main_layout.addWidget(title_label)
        

        splitter = QSplitter(Qt.Vertical)
        

        top_widget = QWidget()
        top_layout = QHBoxLayout()
        top_layout.setSpacing(15)
        top_layout.setContentsMargins(0, 0, 0, 0)
        

        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)
        left_layout.setContentsMargins(0, 0, 0, 0)
        

        self.config_widget = ConfigWidget()
        left_layout.addWidget(self.config_widget)
        

        self.task_selector_widget = TaskSelectorWidget()
        left_layout.addWidget(self.task_selector_widget)
        
        left_widget.setLayout(left_layout)
        top_layout.addWidget(left_widget, 2)
        

        self.control_widget = ControlWidget()
        top_layout.addWidget(self.control_widget, 1)
        
        top_widget.setLayout(top_layout)
        splitter.addWidget(top_widget)
        

        self.log_display_widget = LogDisplayWidget()
        splitter.addWidget(self.log_display_widget)
        

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        
        central_widget.setLayout(main_layout)
        

        self.statusBar().showMessage("就绪")
        self.statusBar().setStyleSheet(f"""
            QStatusBar {{
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                color: {DarkTechStyles.COLOR_TEXT_SECONDARY};
                border-top: 1px solid {DarkTechStyles.COLOR_BORDER};
            }}
        """)
    
    def connect_signals(self):
        """连接信号和槽"""

        self.config_widget.config_changed.connect(self.on_config_changed)
        

        self.task_selector_widget.selection_changed.connect(self.on_selection_changed)
        

        self.control_widget.start_requested.connect(self.on_start_requested)
        

        self.control_widget.stop_requested.connect(self.on_stop_requested)
    
    def on_config_changed(self):
        """配置变更处理"""
        self.statusBar().showMessage("配置已更新", 3000)
    
    def on_selection_changed(self):
        """任务选择变更处理"""
        selected_count = len(self.task_selector_widget.get_selected_tasks())
        self.statusBar().showMessage(f"已选择 {selected_count} 个任务", 3000)
    
    def on_start_requested(self):
        """启动任务请求"""

        selected_tasks = self.task_selector_widget.get_selected_tasks()
        if not selected_tasks:
            QMessageBox.warning(self, "警告", "请至少勾选一个任务")
            return
        

        from core.config_manager import get_config_manager
        get_config_manager().save_config()
        

        self.config_widget.set_enabled(False)
        self.task_selector_widget.set_enabled(False)
        

        self.statusBar().showMessage("正在启动任务...", 0)
        

        self.control_thread = ControlThread("start", self.control_manager)
        self.control_thread.finished.connect(self.on_start_finished)
        self.control_thread.start()
    
    def on_start_finished(self, success, msg):
        """启动完成回调"""
        if success:
            self.log_display_widget.add_message(msg, "INFO")
            self.statusBar().showMessage("任务已启动", 3000)
        else:
            self.log_display_widget.add_message(msg, "ERROR")
            QMessageBox.critical(self, "错误", msg)
            

            self.config_widget.set_enabled(True)
            self.task_selector_widget.set_enabled(True)
        

        self.control_thread = None
    
    def on_stop_requested(self):
        """停止任务请求"""
        print("[DEBUG] MainWindow.on_stop_requested 被调用")
        

        self.statusBar().showMessage("正在停止任务...", 0)
        

        print("[DEBUG] 创建停止线程")
        self.control_thread = ControlThread("stop", self.control_manager)
        self.control_thread.finished.connect(self.on_stop_finished)
        self.control_thread.start()
        print("[DEBUG] 停止线程已启动")
    
    def on_stop_finished(self, success, msg):
        """停止完成回调"""
        print(f"[DEBUG] MainWindow.on_stop_finished 被调用: success={success}, msg={msg}")
        
        if success:
            self.log_display_widget.add_message(msg, "INFO")
            self.statusBar().showMessage("任务已停止", 3000)
            

            self.config_widget.set_enabled(True)
            self.task_selector_widget.set_enabled(True)
        else:
            self.log_display_widget.add_message(msg, "ERROR")
            QMessageBox.critical(self, "错误", msg)
        

        self.control_thread = None
        print("[DEBUG] 停止完成处理结束")
    
    def closeEvent(self, event):
        """
        窗口关闭事件
        
        Args:
            event: 关闭事件
        """

        from core.config_manager import get_config_manager
        get_config_manager().save_config()
        

        if self.control_thread and self.control_thread.isRunning():
            reply = QMessageBox.question(
                self,
                "确认退出",
                "当前有操作正在进行，是否确定退出？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:

                self.control_thread.wait(2000)
                event.accept()
            else:
                event.ignore()
            return
        

        if self.control_manager.is_running():
            reply = QMessageBox.question(
                self,
                "确认退出",
                "当前有任务在运行，是否确定退出？\n退出将停止所有任务。",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:

                self.control_manager.stop_control(wait=False)
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """GUI主程序入口"""
    app = QApplication(sys.argv)
    

    app.setApplicationName("多爬虫任务管理程序")
    app.setOrganizationName("Multi-Crawler Team")
    

    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

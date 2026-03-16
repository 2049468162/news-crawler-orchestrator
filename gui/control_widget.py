#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
控制区组件模块
Control Widget Module

任务启停控制和状态显示
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QMessageBox)
from PyQt5.QtCore import pyqtSignal, QTimer
from PyQt5.QtGui import QFont
from core.control_manager import get_control_manager, ControlStatus
from gui.styles import DarkTechStyles


class ControlWidget(QWidget):
    """
    控制区组件
    
    包含开始/停止按钮和状态显示
    """
    

    start_requested = pyqtSignal()

    stop_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        """
        初始化控制区组件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.control_manager = get_control_manager()
        self.init_ui()
        

        self.control_manager.register_status_callback(self.on_status_changed)
        

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_statistics)
        self.timer.start(1000)
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        

        control_group = QGroupBox("任务控制")
        control_layout = QVBoxLayout()
        control_layout.setSpacing(15)
        

        button_status_layout = QHBoxLayout()
        button_status_layout.setSpacing(20)
        

        self.control_btn = QPushButton("开始")
        self.control_btn.setFixedSize(120, 45)
        self.control_btn.clicked.connect(self.on_control_clicked)
        

        self.update_button_style(False)
        
        button_status_layout.addWidget(self.control_btn)
        

        self.status_label = QLabel("已停止")
        status_font = QFont()
        status_font.setPointSize(14)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        self.update_status_style("stopped")
        
        button_status_layout.addWidget(self.status_label)
        button_status_layout.addStretch()
        
        control_layout.addLayout(button_status_layout)
        

        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(8)
        

        self.duration_label = QLabel("运行时长：0 秒")
        self.duration_label.setStyleSheet(f"color: {DarkTechStyles.COLOR_TEXT_SECONDARY};")
        stats_layout.addWidget(self.duration_label)
        

        self.tasks_label = QLabel("任务统计：总数 0 | 运行中 0 | 完成 0 | 失败 0")
        self.tasks_label.setStyleSheet(f"color: {DarkTechStyles.COLOR_TEXT_SECONDARY};")
        stats_layout.addWidget(self.tasks_label)
        
        control_layout.addLayout(stats_layout)
        
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_control_clicked(self):
        """控制按钮点击"""
        print(f"[DEBUG] 控制按钮被点击")
        print(f"[DEBUG] can_start: {self.control_manager.can_start()}")
        print(f"[DEBUG] can_stop: {self.control_manager.can_stop()}")
        print(f"[DEBUG] 当前状态: {self.control_manager.get_status()}")
        
        if self.control_manager.can_start():

            print(f"[DEBUG] 发送启动信号")
            self.start_requested.emit()
        elif self.control_manager.can_stop():

            print(f"[DEBUG] 显示停止确认对话框")
            reply = QMessageBox.question(
                self,
                "确认停止",
                "确定要停止所有运行中的任务吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            print(f"[DEBUG] 用户选择: {reply}")
            if reply == QMessageBox.Yes:
                print(f"[DEBUG] 发送停止信号")
                self.stop_requested.emit()
            else:
                print(f"[DEBUG] 用户取消停止")
        else:
            print(f"[DEBUG] 按钮状态异常，无法启动或停止")
    
    def on_status_changed(self, status: ControlStatus):
        """
        状态变更回调
        
        Args:
            status: 新状态
        """
        print(f"[DEBUG] ControlWidget.on_status_changed: {status}")
        

        if status == ControlStatus.RUNNING:
            self.control_btn.setText("停止")
            self.control_btn.setEnabled(True)
            self.update_button_style(True)
            self.status_label.setText("运行中")
            self.update_status_style("running")
        elif status == ControlStatus.STARTING:
            self.control_btn.setText("启动中...")
            self.control_btn.setEnabled(False)
            self.status_label.setText("启动中")
            self.update_status_style("starting")
        elif status == ControlStatus.STOPPING:
            self.control_btn.setText("停止中...")
            self.control_btn.setEnabled(False)
            self.status_label.setText("停止中")
            self.update_status_style("stopping")
        elif status == ControlStatus.STOPPED:

            self.control_btn.setText("开始")
            self.control_btn.setEnabled(True)
            self.update_button_style(False)
            self.status_label.setText("已停止")
            self.update_status_style("stopped")
        else:
            self.control_btn.setText("开始")
            self.control_btn.setEnabled(True)
            self.update_button_style(False)
            self.status_label.setText("就绪")
            self.update_status_style("stopped")
    
    def update_button_style(self, is_running: bool):
        """
        更新按钮样式
        
        Args:
            is_running: 是否运行中
        """
        if is_running:

            self.control_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {DarkTechStyles.COLOR_ERROR};
                    color: {DarkTechStyles.COLOR_TEXT_MAIN};
                    border: 2px solid {DarkTechStyles.COLOR_ERROR};
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color:
                    border-color:
                }}
                QPushButton:pressed {{
                    background-color:
                }}
            """)
        else:

            self.control_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {DarkTechStyles.COLOR_SUCCESS};
                    color: {DarkTechStyles.COLOR_TEXT_MAIN};
                    border: 2px solid {DarkTechStyles.COLOR_SUCCESS};
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color:
                    border-color:
                }}
                QPushButton:pressed {{
                    background-color:
                }}
                QPushButton:disabled {{
                    background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                    color: {DarkTechStyles.COLOR_TEXT_HINT};
                    border-color: {DarkTechStyles.COLOR_BORDER};
                }}
            """)
    
    def update_status_style(self, status: str):
        """
        更新状态标签样式
        
        Args:
            status: 状态字符串
        """
        if status == "running":
            color = DarkTechStyles.COLOR_SUCCESS
        elif status in ["starting", "stopping"]:
            color = DarkTechStyles.COLOR_WARNING
        else:
            color = DarkTechStyles.COLOR_TEXT_SECONDARY
        
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-weight: bold;
            }}
        """)
    
    def update_statistics(self):
        """更新统计信息"""
        stats = self.control_manager.get_statistics()
        

        duration = stats['run_duration']
        if duration > 0:
            hours = int(duration // 3600)
            minutes = int((duration % 3600) // 60)
            seconds = int(duration % 60)
            
            if hours > 0:
                duration_text = f"{hours}小时 {minutes}分 {seconds}秒"
            elif minutes > 0:
                duration_text = f"{minutes}分 {seconds}秒"
            else:
                duration_text = f"{seconds}秒"
            
            self.duration_label.setText(f"运行时长：{duration_text}")
        else:
            self.duration_label.setText("运行时长：0 秒")
        

        total = stats['total_tasks']
        running = stats['running_tasks']
        completed = stats['completed_tasks']
        failed = stats['failed_tasks']
        
        self.tasks_label.setText(
            f"任务统计：总数 {total} | 运行中 {running} | 完成 {completed} | 失败 {failed}"
        )

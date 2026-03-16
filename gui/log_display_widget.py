#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
日志展示区组件模块
Log Display Widget Module

实时日志输出和显示
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
                             QPushButton, QGroupBox, QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QTextCursor, QColor
from gui.styles import DarkTechStyles
import os


class LogDisplayWidget(QWidget):
    """
    日志展示区组件
    
    实时显示日志内容
    """
    
    def __init__(self, parent=None):
        """
        初始化日志展示区组件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.log_file_path = "log/total_run.log"
        self.last_position = 0
        self.init_ui()
        

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_log)
        self.timer.start(500)
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        

        log_group = QGroupBox("日志输出")
        log_layout = QVBoxLayout()
        log_layout.setSpacing(10)
        

        self.log_text_edit = QTextEdit()
        self.log_text_edit.setReadOnly(True)
        self.log_text_edit.setLineWrapMode(QTextEdit.NoWrap)
        

        self.log_text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                border: 1px solid {DarkTechStyles.COLOR_BORDER};
                border-radius: 4px;
                padding: 8px;
                font-size: 11px;
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            }}
        """)
        
        log_layout.addWidget(self.log_text_edit)
        

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        

        clear_btn = QPushButton("清屏")
        clear_btn.setFixedWidth(100)
        clear_btn.clicked.connect(self.clear_log)
        button_layout.addWidget(clear_btn)
        

        save_btn = QPushButton("保存日志")
        save_btn.setFixedWidth(100)
        save_btn.clicked.connect(self.save_log)
        button_layout.addWidget(save_btn)
        

        from PyQt5.QtWidgets import QCheckBox
        self.auto_scroll_checkbox = QCheckBox("自动滚动")
        self.auto_scroll_checkbox.setChecked(True)
        button_layout.addWidget(self.auto_scroll_checkbox)
        
        button_layout.addStretch()
        
        log_layout.addLayout(button_layout)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        self.setLayout(layout)
    
    def update_log(self):
        """更新日志内容"""
        try:

            if not os.path.exists(self.log_file_path):
                return
            

            with open(self.log_file_path, 'r', encoding='utf-8') as f:
                f.seek(self.last_position)
                new_content = f.read()
                self.last_position = f.tell()
            
            if new_content:

                self.append_log(new_content)
                
        except Exception as e:

            pass
    
    def append_log(self, text: str):
        """
        追加日志内容
        
        Args:
            text: 日志文本
        """

        lines = text.split('\n')
        
        for line in lines:
            if not line.strip():
                continue
            

            if '| INFO |' in line:
                color = DarkTechStyles.COLOR_SUCCESS
            elif '| WARN |' in line or '| WARNING |' in line:
                color = DarkTechStyles.COLOR_WARNING
            elif '| ERROR |' in line:
                color = DarkTechStyles.COLOR_ERROR
            elif '| FATAL |' in line:
                color = "#FF1744"
            elif '| DEBUG |' in line:
                color = DarkTechStyles.COLOR_TEXT_HINT
            else:
                color = DarkTechStyles.COLOR_TEXT_MAIN
            

            self.log_text_edit.setTextColor(QColor(color))
            self.log_text_edit.append(line)
        

        if self.auto_scroll_checkbox.isChecked():
            cursor = self.log_text_edit.textCursor()
            cursor.movePosition(QTextCursor.End)
            self.log_text_edit.setTextCursor(cursor)
    
    def clear_log(self):
        """清空日志显示"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空日志显示吗？\n（不会删除日志文件）",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.log_text_edit.clear()

            if os.path.exists(self.log_file_path):
                with open(self.log_file_path, 'r', encoding='utf-8') as f:
                    f.seek(0, 2)
                    self.last_position = f.tell()
    
    def save_log(self):
        """保存日志到文件"""

        content = self.log_text_edit.toPlainText()
        
        if not content:
            QMessageBox.information(self, "提示", "当前没有日志内容")
            return
        

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存日志",
            "log_export.txt",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                QMessageBox.information(self, "成功", f"日志已保存到：\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存日志失败：\n{e}")
    
    def add_message(self, message: str, level: str = "INFO"):
        """
        添加消息到日志
        
        Args:
            message: 消息内容
            level: 日志级别
        """
        import time
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] | {level} | GUI | MainThread | {message}"
        self.append_log(log_line)

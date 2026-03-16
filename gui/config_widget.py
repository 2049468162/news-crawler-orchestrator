#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
配置区组件模块
Config Widget Module

IP池配置和运行间隔配置
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QTextEdit, QLineEdit, QGroupBox, QMessageBox)
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QIntValidator
from core.config_manager import get_config_manager
from gui.styles import DarkTechStyles


class ConfigWidget(QWidget):
    """
    配置区组件
    
    包含IP池配置和运行间隔配置
    """
    

    config_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        """
        初始化配置区组件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.config_manager = get_config_manager()
        self.init_ui()
        self.load_config()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        

        ip_group = QGroupBox("IP池配置")
        ip_layout = QVBoxLayout()
        ip_layout.setSpacing(8)
        

        ip_hint = QLabel("每行一个IP地址或API链接（为空时使用本地IP）")
        ip_hint.setProperty("class", "hint")
        ip_layout.addWidget(ip_hint)
        

        self.ip_text_edit = QTextEdit()
        self.ip_text_edit.setPlaceholderText("192.168.1.100\n192.168.1.101\nhttp://api.example.com/getip")
        self.ip_text_edit.setMaximumHeight(120)
        self.ip_text_edit.textChanged.connect(self.on_ip_changed)
        ip_layout.addWidget(self.ip_text_edit)
        
        ip_group.setLayout(ip_layout)
        layout.addWidget(ip_group)
        

        interval_group = QGroupBox("运行间隔配置")
        interval_layout = QVBoxLayout()
        interval_layout.setSpacing(8)
        

        interval_hint = QLabel("任务启动间隔（100-86400000毫秒）")
        interval_hint.setProperty("class", "hint")
        interval_layout.addWidget(interval_hint)
        

        interval_input_layout = QHBoxLayout()
        interval_input_layout.setSpacing(10)
        
        self.interval_line_edit = QLineEdit()
        self.interval_line_edit.setPlaceholderText("500")
        self.interval_line_edit.setMaximumWidth(200)
        

        validator = QIntValidator(100, 86400000)
        self.interval_line_edit.setValidator(validator)
        self.interval_line_edit.textChanged.connect(self.on_interval_changed)
        self.interval_line_edit.editingFinished.connect(self.validate_interval)
        
        interval_input_layout.addWidget(self.interval_line_edit)
        
        interval_unit = QLabel("毫秒")
        interval_unit.setStyleSheet(f"color: {DarkTechStyles.COLOR_TEXT_SECONDARY};")
        interval_input_layout.addWidget(interval_unit)
        
        interval_input_layout.addStretch()
        
        interval_layout.addLayout(interval_input_layout)
        
        interval_group.setLayout(interval_layout)
        layout.addWidget(interval_group)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def load_config(self):
        """加载配置"""
        config = self.config_manager.load_config()
        

        self.ip_text_edit.textChanged.disconnect(self.on_ip_changed)
        self.interval_line_edit.textChanged.disconnect(self.on_interval_changed)
        

        ip_list = config.get("ip_pool_list", [])
        self.ip_text_edit.setPlainText("\n".join(ip_list))
        

        interval = config.get("task_interval", 500)
        self.interval_line_edit.setText(str(interval))
        

        self.ip_text_edit.textChanged.connect(self.on_ip_changed)
        self.interval_line_edit.textChanged.connect(self.on_interval_changed)
    
    def on_ip_changed(self):
        """IP池内容变更"""

        text = self.ip_text_edit.toPlainText()
        ip_list = [line.strip() for line in text.split('\n') if line.strip()]
        

        self.config_manager.set_config("ip_pool_list", ip_list, save=False)
        

        self.config_changed.emit()
    
    def on_interval_changed(self):
        """运行间隔变更"""
        text = self.interval_line_edit.text()
        if text:
            try:
                interval = int(text)

                self.config_manager.set_config("task_interval", interval, save=False)
                

                self.config_changed.emit()
            except ValueError:
                pass
    
    def validate_interval(self):
        """验证运行间隔"""
        text = self.interval_line_edit.text()
        
        if not text:

            self.interval_line_edit.setText("500")
            return
        
        try:
            interval = int(text)
            is_valid, msg = self.config_manager.validate_interval(interval)
            
            if not is_valid:
                QMessageBox.warning(self, "配置错误", msg)

                config = self.config_manager.load_config()
                self.interval_line_edit.setText(str(config.get("task_interval", 500)))
        except ValueError:
            QMessageBox.warning(self, "配置错误", "请输入有效的数字")
            config = self.config_manager.load_config()
            self.interval_line_edit.setText(str(config.get("task_interval", 500)))
    
    def set_enabled(self, enabled: bool):
        """
        设置组件启用状态
        
        Args:
            enabled: 是否启用
        """
        self.ip_text_edit.setEnabled(enabled)
        self.interval_line_edit.setEnabled(enabled)

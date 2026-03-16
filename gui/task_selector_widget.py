#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
任务勾选区组件模块
Task Selector Widget Module

11个爬虫任务的勾选界面
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QCheckBox,
                             QPushButton, QGroupBox, QGridLayout)
from PyQt5.QtCore import pyqtSignal
from core.config_manager import get_config_manager
from gui.styles import DarkTechStyles


class TaskSelectorWidget(QWidget):
    """
    任务勾选区组件
    
    包含11个复选框和全选/反选按钮
    """
    

    TASK_NAMES = [
        "川观新闻", "新华社新闻", "财新新闻", "上观新闻", "时刻新闻",
        "封面新闻", "顶端新闻", "海报新闻", "湖北新闻", "九派新闻", "百度时评"
    ]
    

    selection_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        """
        初始化任务勾选区组件
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.config_manager = get_config_manager()
        self.checkboxes = {}
        self.init_ui()
        self.load_selection()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        

        task_group = QGroupBox("任务勾选")
        task_layout = QVBoxLayout()
        task_layout.setSpacing(10)
        

        checkbox_layout = QGridLayout()
        checkbox_layout.setSpacing(10)
        checkbox_layout.setHorizontalSpacing(20)
        
        for i, task_name in enumerate(self.TASK_NAMES):
            checkbox = QCheckBox(task_name)
            checkbox.stateChanged.connect(self.on_selection_changed)
            

            checkbox.setStyleSheet(f"""
                QCheckBox {{
                    color: {DarkTechStyles.COLOR_TEXT_MAIN};
                    spacing: 8px;
                    font-size: 12px;
                }}
                QCheckBox::indicator {{
                    width: 18px;
                    height: 18px;
                    border: 2px solid {DarkTechStyles.COLOR_THEME_SECONDARY};
                    border-radius: 3px;
                    background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                }}
                QCheckBox::indicator:hover {{
                    border-color: {DarkTechStyles.COLOR_HIGHLIGHT};
                    background-color: {DarkTechStyles.COLOR_BASE_LIGHT};
                }}
                QCheckBox::indicator:checked {{
                    background-color: {DarkTechStyles.COLOR_HIGHLIGHT};
                    border-color: {DarkTechStyles.COLOR_HIGHLIGHT};
                }}
                QCheckBox::indicator:checked:hover {{
                    background-color: {DarkTechStyles.COLOR_HOVER};
                    border-color: {DarkTechStyles.COLOR_HOVER};
                }}
                QCheckBox:disabled {{
                    color: {DarkTechStyles.COLOR_TEXT_HINT};
                }}
                QCheckBox::indicator:disabled {{
                    border-color: {DarkTechStyles.COLOR_BORDER};
                    background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                }}
            """)
            

            row = i // 3
            col = i % 3
            checkbox_layout.addWidget(checkbox, row, col)
            
            self.checkboxes[task_name] = checkbox
        
        task_layout.addLayout(checkbox_layout)
        

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        

        select_all_btn = QPushButton("全选")
        select_all_btn.setFixedWidth(100)
        select_all_btn.clicked.connect(self.select_all)
        button_layout.addWidget(select_all_btn)
        

        invert_btn = QPushButton("反选")
        invert_btn.setFixedWidth(100)
        invert_btn.clicked.connect(self.invert_selection)
        button_layout.addWidget(invert_btn)
        

        clear_btn = QPushButton("清空")
        clear_btn.setFixedWidth(100)
        clear_btn.clicked.connect(self.clear_all)
        button_layout.addWidget(clear_btn)
        
        button_layout.addStretch()
        
        task_layout.addLayout(button_layout)
        
        task_group.setLayout(task_layout)
        layout.addWidget(task_group)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def load_selection(self):
        """加载任务选择"""
        config = self.config_manager.load_config()
        selected_tasks = config.get("selected_tasks", [])
        

        for checkbox in self.checkboxes.values():
            checkbox.stateChanged.disconnect(self.on_selection_changed)
        

        for task_name, checkbox in self.checkboxes.items():
            checkbox.setChecked(task_name in selected_tasks)
        

        for checkbox in self.checkboxes.values():
            checkbox.stateChanged.connect(self.on_selection_changed)
    
    def on_selection_changed(self):
        """任务选择变更"""

        selected_tasks = [
            task_name for task_name, checkbox in self.checkboxes.items()
            if checkbox.isChecked()
        ]
        

        self.config_manager.set_config("selected_tasks", selected_tasks, save=False)
        

        self.selection_changed.emit()
    
    def select_all(self):
        """全选所有任务"""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(True)
    
    def clear_all(self):
        """清空所有选择"""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(False)
    
    def invert_selection(self):
        """反选"""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(not checkbox.isChecked())
    
    def get_selected_tasks(self):
        """
        获取已选择的任务列表
        
        Returns:
            任务名称列表
        """
        return [
            task_name for task_name, checkbox in self.checkboxes.items()
            if checkbox.isChecked()
        ]
    
    def set_enabled(self, enabled: bool):
        """
        设置组件启用状态
        
        Args:
            enabled: 是否启用
        """
        for checkbox in self.checkboxes.values():
            checkbox.setEnabled(enabled)

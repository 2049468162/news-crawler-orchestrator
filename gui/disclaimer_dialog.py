#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
免责声明对话框模块
Disclaimer Dialog Module

GUI启动时必须显示的免责声明对话框
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, 
                             QTextEdit, QPushButton, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from gui.styles import DarkTechStyles


class DisclaimerDialog(QDialog):
    """
    免责声明对话框
    
    模态对话框，用户必须同意才能继续使用程序
    """
    

    DISCLAIMER_TEXT = """Python 程序免责声明

本程序由【作者】开发，仅提供技术学习与合法合规使用。

严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。

若用户违反此约定，利用本程序从事违法活动并造成任何损害后果，均由用户自行承担全部法律责任与赔偿责任，本程序作者不承担任何直接或连带责任。

用户一旦下载、使用本程序，即视为已阅读并同意本声明全部内容。"""
    
    def __init__(self, parent=None):
        """
        初始化免责声明对话框
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.accepted_disclaimer = False
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""

        self.setWindowTitle("免责声明")
        self.setModal(True)
        self.setFixedSize(600, 400)
        

        self.setWindowFlags(
            Qt.Dialog | 
            Qt.WindowTitleHint | 
            Qt.CustomizeWindowHint
        )
        

        self.setStyleSheet(DarkTechStyles.get_complete_stylesheet())
        

        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        

        title_label = QLabel("Python 程序免责声明")
        title_label.setProperty("class", "title")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        

        text_edit = QTextEdit()
        text_edit.setPlainText(self.DISCLAIMER_TEXT)
        text_edit.setReadOnly(True)
        text_edit.setStyleSheet(
            f"QTextEdit {{"
            f"background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};"
            f"color: {DarkTechStyles.COLOR_TEXT_MAIN};"
            f"border: 2px solid {DarkTechStyles.COLOR_THEME_MAIN};"
            f"border-radius: 6px;"
            f"padding: 15px;"
            f"font-size: 13px;"
            f"line-height: 1.6;"
            f"}}"
        )
        layout.addWidget(text_edit)
        

        hint_label = QLabel('请仔细阅读以上声明，点击"同意"继续使用程序')
        hint_label.setProperty("class", "hint")
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet(
            f"QLabel {{"
            f"color: {DarkTechStyles.COLOR_WARNING};"
            f"font-size: 12px;"
            f"}}"
        )
        layout.addWidget(hint_label)
        

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        

        disagree_btn = QPushButton("不同意")
        disagree_btn.setProperty("class", "danger")
        disagree_btn.setFixedSize(120, 40)
        disagree_btn.clicked.connect(self.on_disagree)
        disagree_btn.setStyleSheet(
            f"QPushButton {{"
            f"background-color: {DarkTechStyles.COLOR_ERROR};"
            f"font-size: 14px;"
            f"}}"
            f"QPushButton:hover {{"
            f"background-color: #E53935;"
            f"}}"
        )
        button_layout.addWidget(disagree_btn)
        

        agree_btn = QPushButton("同意")
        agree_btn.setProperty("class", "success")
        agree_btn.setFixedSize(120, 40)
        agree_btn.clicked.connect(self.on_agree)
        agree_btn.setStyleSheet(
            f"QPushButton {{"
            f"background-color: {DarkTechStyles.COLOR_SUCCESS};"
            f"font-size: 14px;"
            f"}}"
            f"QPushButton:hover {{"
            f"background-color: #66BB6A;"
            f"}}"
        )
        button_layout.addWidget(agree_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def on_agree(self):
        """用户点击同意"""
        self.accepted_disclaimer = True
        self.accept()
    
    def on_disagree(self):
        """用户点击不同意"""
        self.accepted_disclaimer = False
        self.reject()
    
    def is_accepted(self):
        """
        检查用户是否同意
        
        Returns:
            是否同意
        """
        return self.accepted_disclaimer

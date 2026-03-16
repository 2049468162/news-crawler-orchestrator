#!/usr/bin/env python
# -*- coding: utf-8 -*-
'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
GUI样式定义模块
GUI Styles Module

定义深色科技风主题的样式
"""


class DarkTechStyles:
    """
    深色科技风样式定义
    
    基于gui界面.txt的设计要求
    """
    

    COLOR_BASE_MAIN = "#1a1a1a"
    COLOR_BASE_SECONDARY = "#2a2a2a"
    COLOR_BASE_LIGHT = "#3a3a3a"
    

    COLOR_THEME_MAIN = "#2196F3"
    COLOR_THEME_SECONDARY = "#9C27B0"
    

    COLOR_HIGHLIGHT = "#00E5FF"
    COLOR_HOVER = "#64B5F6"
    COLOR_SUCCESS = "#4CAF50"
    COLOR_WARNING = "#FF9800"
    COLOR_ERROR = "#F44336"
    

    COLOR_TEXT_MAIN = "#E0E0E0"
    COLOR_TEXT_SECONDARY = "#B0B0B0"
    COLOR_TEXT_HINT = "#707070"
    

    COLOR_BORDER = "#404040"
    COLOR_SEPARATOR = "#303030"
    
    @staticmethod
    def get_main_window_style():
        """获取主窗口样式"""
        return f"""
            QMainWindow {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
            }}
        """
    
    @staticmethod
    def get_label_style():
        """获取标签样式"""
        return f"""
            QLabel {{
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                background-color: transparent;
                font-size: 12px;
            }}
            QLabel[class="title"] {{
                font-size: 16px;
                font-weight: bold;
                color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
            QLabel[class="subtitle"] {{
                font-size: 14px;
                font-weight: bold;
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
            }}
            QLabel[class="hint"] {{
                color: {DarkTechStyles.COLOR_TEXT_HINT};
                font-size: 11px;
            }}
        """
    
    @staticmethod
    def get_button_style():
        """获取按钮样式"""
        return f"""
            QPushButton {{
                background-color: {DarkTechStyles.COLOR_THEME_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                border: 1px solid {DarkTechStyles.COLOR_THEME_MAIN};
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {DarkTechStyles.COLOR_HOVER};
                border-color: {DarkTechStyles.COLOR_HOVER};
            }}
            QPushButton:pressed {{
                background-color: {DarkTechStyles.COLOR_THEME_SECONDARY};
                border-color: {DarkTechStyles.COLOR_THEME_SECONDARY};
            }}
            QPushButton:disabled {{
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                color: {DarkTechStyles.COLOR_TEXT_HINT};
                border-color: {DarkTechStyles.COLOR_BORDER};
            }}
            QPushButton[class="primary"] {{
                background-color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
            QPushButton[class="success"] {{
                background-color: {DarkTechStyles.COLOR_SUCCESS};
            }}
            QPushButton[class="danger"] {{
                background-color: {DarkTechStyles.COLOR_ERROR};
            }}
        """
    
    @staticmethod
    def get_line_edit_style():
        """获取单行输入框样式"""
        return f"""
            QLineEdit {{
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                border: 1px solid {DarkTechStyles.COLOR_BORDER};
                border-radius: 4px;
                padding: 6px 10px;
                font-size: 12px;
            }}
            QLineEdit:focus {{
                border-color: {DarkTechStyles.COLOR_THEME_MAIN};
                background-color: {DarkTechStyles.COLOR_BASE_LIGHT};
            }}
            QLineEdit:disabled {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_HINT};
            }}
        """
    
    @staticmethod
    def get_text_edit_style():
        """获取多行文本框样式"""
        return f"""
            QTextEdit {{
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                border: 1px solid {DarkTechStyles.COLOR_BORDER};
                border-radius: 4px;
                padding: 8px;
                font-size: 12px;
                font-family: 'Consolas', 'Monaco', monospace;
            }}
            QTextEdit:focus {{
                border-color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
            QTextEdit:disabled {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_HINT};
            }}
        """
    
    @staticmethod
    def get_checkbox_style():
        """获取复选框样式"""
        return f"""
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
                image: url(none);
            }}
            QCheckBox::indicator:checked:hover {{
                background-color: {DarkTechStyles.COLOR_HOVER};
            }}
            QCheckBox:disabled {{
                color: {DarkTechStyles.COLOR_TEXT_HINT};
            }}
            QCheckBox::indicator:disabled {{
                border-color: {DarkTechStyles.COLOR_BORDER};
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
            }}
        """
    
    @staticmethod
    def get_group_box_style():
        """获取分组框样式"""
        return f"""
            QGroupBox {{
                background-color: {DarkTechStyles.COLOR_BASE_SECONDARY};
                border: 1px solid {DarkTechStyles.COLOR_BORDER};
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 16px;
                font-size: 13px;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 12px;
                padding: 0 8px;
                color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
        """
    
    @staticmethod
    def get_scroll_bar_style():
        """获取滚动条样式"""
        return f"""
            QScrollBar:vertical {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                width: 12px;
                border-radius: 6px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {DarkTechStyles.COLOR_BASE_LIGHT};
                border-radius: 6px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                height: 12px;
                border-radius: 6px;
            }}
            QScrollBar::handle:horizontal {{
                background-color: {DarkTechStyles.COLOR_BASE_LIGHT};
                border-radius: 6px;
                min-width: 30px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background-color: {DarkTechStyles.COLOR_THEME_MAIN};
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
        """
    
    @staticmethod
    def get_complete_stylesheet():
        """获取完整样式表"""
        return f"""
            {DarkTechStyles.get_main_window_style()}
            {DarkTechStyles.get_label_style()}
            {DarkTechStyles.get_button_style()}
            {DarkTechStyles.get_line_edit_style()}
            {DarkTechStyles.get_text_edit_style()}
            {DarkTechStyles.get_checkbox_style()}
            {DarkTechStyles.get_group_box_style()}
            {DarkTechStyles.get_scroll_bar_style()}
            
            /* 对话框样式 */
            QDialog {{
                background-color: {DarkTechStyles.COLOR_BASE_MAIN};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
            }}
            
            /* 分隔线样式 */
            QFrame[frameShape="4"], QFrame[frameShape="5"] {{
                color: {DarkTechStyles.COLOR_SEPARATOR};
            }}
            
            /* 工具提示样式 */
            QToolTip {{
                background-color: {DarkTechStyles.COLOR_BASE_LIGHT};
                color: {DarkTechStyles.COLOR_TEXT_MAIN};
                border: 1px solid {DarkTechStyles.COLOR_THEME_MAIN};
                border-radius: 4px;
                padding: 4px;
            }}
        """

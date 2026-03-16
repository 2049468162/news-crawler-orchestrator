'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
File handling utilities for Xinhua Data Extractor.
"""

import logging
import os
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def discover_response_files(folder_path: str) -> List[str]:
    """Discovers all response files in the specified folder.
    
    Args:
        folder_path: Path to the folder containing response files.
        
    Returns:
        List of file paths matching the pattern "response_*.txt".
        
    Raises:
        FileNotFoundError: If the folder does not exist.
        ValueError: If no response files are found.
    """
    folder = Path(folder_path)
    
    if not folder.exists():
        raise FileNotFoundError(f"文件夹不存在: {folder_path}")
    
    if not folder.is_dir():
        raise FileNotFoundError(f"路径不是目录: {folder_path}")
    

    response_files = []
    for file_path in folder.iterdir():
        if file_path.is_file() and "response_" in file_path.name and file_path.name.endswith(".txt"):
            response_files.append(str(file_path))
    
    if not response_files:
        raise ValueError(f"文件夹中未找到响应文件: {folder_path}")
    
    logger.info(f"发现 {len(response_files)} 个响应文件")
    return sorted(response_files)


def read_file_content(file_path: str) -> bytes:
    """Reads the complete content of a file.
    
    Args:
        file_path: Path to the file to read.
        
    Returns:
        Raw bytes content of the file.
        
    Raises:
        IOError: If the file cannot be read.
    """
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        logger.debug(f"从 {file_path} 读取了 {len(content)} 字节")
        return content
    except Exception as e:
        logger.error(f"读取文件 {file_path} 时出错: {e}")
        raise IOError(f"无法读取文件 {file_path}: {e}")

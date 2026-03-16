'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
HTTP client utilities for Xinhua Data Extractor.
"""

import logging
import requests
from pathlib import Path
from typing import Optional, Dict

logger = logging.getLogger(__name__)


def fetch_data(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 30) -> bytes:
    """Fetches data from a URL using HTTP GET request.
    
    Args:
        url: The URL to fetch.
        headers: Optional custom headers.
        timeout: Request timeout in seconds (default: 30).
        
    Returns:
        Response content as bytes.
        
    Raises:
        requests.RequestException: If the request fails.
    """
    try:
        logger.info(f"Fetching data from: {url}")
        
        response = requests.get(
            url,
            headers=headers,
            timeout=timeout
        )
        

        response.raise_for_status()
        
        logger.info(f"Successfully fetched {len(response.content)} bytes from {url}")
        return response.content
        
    except requests.Timeout:
        logger.error(f"Request timeout for URL: {url}")
        raise
    except requests.RequestException as e:
        logger.error(f"Request failed for URL {url}: {e}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"Status code: {e.response.status_code}")
        raise


def save_response(content: bytes, folder_path: str, filename: str) -> None:
    """Saves response content to a file.
    
    Args:
        content: Response content to save.
        folder_path: Folder to save the file in.
        filename: Name of the file.
        
    Raises:
        IOError: If the file cannot be written.
    """
    try:

        folder = Path(folder_path)
        folder.mkdir(parents=True, exist_ok=True)
        

        file_path = folder / filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        logger.info(f"Saved {len(content)} bytes to {file_path}")
        
    except Exception as e:
        logger.error(f"Error saving response to {folder_path}/{filename}: {e}")
        raise IOError(f"Failed to save response: {e}")


def fetch_and_save(
    url: str,
    folder_path: str,
    filename: str,
    headers: Optional[Dict[str, str]] = None
) -> bool:
    """Fetches data from URL and saves it to a file.
    
    Args:
        url: The URL to fetch.
        folder_path: Folder to save the file in.
        filename: Name of the file.
        headers: Optional custom headers.
        
    Returns:
        True if successful, False otherwise.
    """
    try:
        content = fetch_data(url, headers)
        save_response(content, folder_path, filename)
        return True
    except Exception as e:
        logger.error(f"Failed to fetch and save from {url}: {e}")
        return False

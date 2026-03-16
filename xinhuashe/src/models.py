'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

"""
Data models for Xinhua Data Extractor.
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class ArticleRecord:
    """Represents a single article with extracted fields."""
    
    detailurl: str
    topic: str
    releasedate: str
    
    def to_dict(self) -> Dict[str, str]:
        """Converts the record to a dictionary for JSON serialization.
        
        Returns:
            Dictionary with detailurl, topic, and releasedate fields.
        """
        return {
            "detailurl": self.detailurl,
            "topic": self.topic,
            "releasedate": self.releasedate
        }
    
    def __eq__(self, other) -> bool:
        """Compares two ArticleRecord instances for equality.
        
        Args:
            other: Another ArticleRecord instance.
            
        Returns:
            True if all fields are equal, False otherwise.
        """
        if not isinstance(other, ArticleRecord):
            return False
        return (
            self.detailurl == other.detailurl and
            self.topic == other.topic and
            self.releasedate == other.releasedate
        )


@dataclass
class ProcessingStatistics:
    """Tracks processing metrics throughout execution."""
    
    files_processed: int = 0
    articles_extracted: int = 0
    unique_articles: int = 0
    errors_encountered: int = 0

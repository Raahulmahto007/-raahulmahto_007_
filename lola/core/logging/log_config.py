"""
Log Configuration

Defines log configuration settings and utilities.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class LogConfig:
    """
    Configuration for logging system.
    
    Attributes:
        level: Default logging level
        format: Log message format string
        date_format: Date/time format string
        max_file_size: Maximum size of log file in bytes before rotation
        backup_count: Number of backup log files to keep
        enable_console: Whether to output logs to console
        enable_file: Whether to output logs to file
        enable_error_file: Whether to create separate error log file
    """
    
    level: str = "INFO"
    format: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    detailed_format: str = (
        "%(asctime)s | %(levelname)-8s | %(name)s | "
        "%(filename)s:%(lineno)d | %(funcName)s | %(message)s"
    )
    date_format: str = "%Y-%m-%d %H:%M:%S"
    max_file_size: int = 10 * 1024 * 1024  # 10 MB
    backup_count: int = 5
    enable_console: bool = True
    enable_file: bool = True
    enable_error_file: bool = True
    error_backup_days: int = 30
    
    def get_level(self) -> int:
        """
        Convert level string to logging level constant.
        
        Returns:
            Logging level constant (e.g., logging.INFO)
        """
        import logging
        
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL,
        }
        
        return level_map.get(self.level.upper(), logging.INFO)

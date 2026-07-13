"""
LOLA Logger

Professional logging system with file rotation, colored console output,
and structured logging capabilities.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from datetime import datetime


class ColoredFormatter(logging.Formatter):
    """
    Custom formatter that adds colors to log levels in console output.
    
    Provides visual distinction between different log levels for
    easier debugging and monitoring.
    """
    
    # ANSI color codes
    COLORS = {
        logging.DEBUG: '\033[36m',      # Cyan
        logging.INFO: '\033[32m',       # Green
        logging.WARNING: '\033[33m',    # Yellow
        logging.ERROR: '\033[31m',      # Red
        logging.CRITICAL: '\033[35m',   # Magenta
    }
    
    RESET = '\033[0m'
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format the log record with color based on level.
        
        Args:
            record: Log record to format
            
        Returns:
            Formatted log message with color codes
        """
        color = self.COLORS.get(record.levelno, self.RESET)
        record.levelname = f"{color}{record.levelname}{self.RESET}"
        return super().format(record)


class LolaLogger:
    """
    Professional logger for LOLA application.
    
    Provides a centralized logging system with:
    - Console and file output
    - Automatic log rotation
    - Colored console output
    - Structured logging support
    - Multiple log levels
    
    Attributes:
        name: Logger name
        logger: Underlying logging.Logger instance
        
    Example:
        >>> logger = LolaLogger.get_logger("my_module")
        >>> logger.info("Application started")
        >>> logger.error("Something went wrong", exc_info=True)
    """
    
    _loggers: dict = {}
    _initialized: bool = False
    _log_dir: Optional[Path] = None
    
    def __init__(self, name: str, log_dir: Optional[Path] = None):
        """
        Initialize a logger instance.
        
        Args:
            name: Name for the logger (typically module name)
            log_dir: Directory for log files
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers(log_dir)
    
    def _setup_handlers(self, log_dir: Optional[Path] = None) -> None:
        """
        Configure log handlers for console and file output.
        
        Args:
            log_dir: Directory for log files
        """
        # Console handler with colored output
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        console_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Use colored formatter for console
        colored_formatter = ColoredFormatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(colored_formatter)
        
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        if log_dir or self._log_dir:
            log_path = log_dir or self._log_dir
            if log_path:
                log_path.mkdir(parents=True, exist_ok=True)
                
                # Main log file with size-based rotation
                log_file = log_path / f"{self.name}.log"
                file_handler = RotatingFileHandler(
                    log_file,
                    maxBytes=10 * 1024 * 1024,  # 10 MB
                    backupCount=5,
                    encoding='utf-8'
                )
                file_handler.setLevel(logging.DEBUG)
                
                file_format = logging.Formatter(
                    '%(asctime)s | %(levelname)-8s | %(name)s | '
                    '%(filename)s:%(lineno)d | %(funcName)s | %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S'
                )
                file_handler.setFormatter(file_format)
                
                self.logger.addHandler(file_handler)
                
                # Error log file with time-based rotation
                error_log_file = log_path / f"{self.name}_errors.log"
                error_handler = TimedRotatingFileHandler(
                    error_log_file,
                    when='D',
                    interval=1,
                    backupCount=30,
                    encoding='utf-8'
                )
                error_handler.setLevel(logging.ERROR)
                error_handler.setFormatter(file_format)
                
                self.logger.addHandler(error_handler)
    
    def debug(self, msg: str, *args, **kwargs) -> None:
        """Log a debug message."""
        self.logger.debug(msg, *args, **kwargs)
    
    def info(self, msg: str, *args, **kwargs) -> None:
        """Log an info message."""
        self.logger.info(msg, *args, **kwargs)
    
    def warning(self, msg: str, *args, **kwargs) -> None:
        """Log a warning message."""
        self.logger.warning(msg, *args, **kwargs)
    
    def error(self, msg: str, *args, **kwargs) -> None:
        """Log an error message."""
        self.logger.error(msg, *args, **kwargs)
    
    def critical(self, msg: str, *args, **kwargs) -> None:
        """Log a critical message."""
        self.logger.critical(msg, *args, **kwargs)
    
    def exception(self, msg: str, *args, **kwargs) -> None:
        """Log an error message with exception traceback."""
        self.logger.exception(msg, *args, **kwargs)
    
    def log(self, level: int, msg: str, *args, **kwargs) -> None:
        """Log a message at a specific level."""
        self.logger.log(level, msg, *args, **kwargs)
    
    def set_level(self, level: int) -> None:
        """
        Set the logging level.
        
        Args:
            level: Logging level (e.g., logging.DEBUG, logging.INFO)
        """
        self.logger.setLevel(level)
    
    @classmethod
    def get_logger(cls, name: str, log_dir: Optional[Path] = None) -> "LolaLogger":
        """
        Get or create a logger instance.
        
        Args:
            name: Logger name
            log_dir: Directory for log files
            
        Returns:
            LolaLogger instance
        """
        if name not in cls._loggers:
            cls._loggers[name] = cls(name, log_dir)
        return cls._loggers[name]
    
    @classmethod
    def initialize(cls, log_dir: Path) -> None:
        """
        Initialize the logging system with a default log directory.
        
        Args:
            log_dir: Default directory for all log files
        """
        cls._log_dir = log_dir
        cls._initialized = True
        
        # Create main application logger
        cls.get_logger("lola", log_dir)


def get_logger(name: str) -> LolaLogger:
    """
    Convenience function to get a logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        LolaLogger instance
        
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Module loaded")
    """
    return LolaLogger.get_logger(name)

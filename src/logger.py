"""
Logging module for Email Summarizer Daily Digest.

Provides centralized logging configuration with dual output to console and file.
Implements structured logging for operations with timestamps and severity levels.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(name: str, log_file: Optional[str] = None) -> logging.Logger:
    """
    Configure and return a logger with dual output (console and file).
    
    Args:
        name: Name of the logger (typically __name__ from calling module)
        log_file: Optional path to log file. Defaults to logs/email_summarizer.log
    
    Returns:
        Configured logger instance with console and file handlers
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Prevent duplicate handlers if logger already configured
    if logger.handlers:
        return logger
    
    # Create logs directory if it doesn't exist
    if log_file is None:
        log_file = "logs/email_summarizer.log"
    
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create formatters with timestamps and severity levels
    detailed_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_formatter = logging.Formatter(
        fmt='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(console_formatter)
    
    # File handler
    file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def log_operation(logger: logging.Logger, operation: str, status: str, **kwargs) -> None:
    """
    Log a structured operation with consistent formatting.
    
    Args:
        logger: Logger instance to use
        operation: Name of the operation being performed
        status: Status of the operation (e.g., 'started', 'completed', 'failed')
        **kwargs: Additional key-value pairs to include in the log message
    """
    # Build structured log message
    message_parts = [f"Operation: {operation}", f"Status: {status}"]
    
    # Add any additional context
    for key, value in kwargs.items():
        message_parts.append(f"{key}: {value}")
    
    log_message = " | ".join(message_parts)
    
    # Log at appropriate level based on status
    if status.lower() in ['failed', 'error']:
        logger.error(log_message, exc_info=True)
    elif status.lower() in ['warning', 'warn']:
        logger.warning(log_message)
    elif status.lower() in ['completed', 'success']:
        logger.info(log_message)
    else:
        logger.info(log_message)

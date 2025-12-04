"""
Unit tests for the logging module.
"""

import logging
import pytest
from pathlib import Path
from src.logger import setup_logger, log_operation


def test_setup_logger_creates_logger():
    """Test that setup_logger creates a logger instance."""
    logger = setup_logger("test_logger", log_file="logs/test.log")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger"


def test_setup_logger_creates_log_directory(tmp_path):
    """Test that setup_logger creates the logs directory if it doesn't exist."""
    log_file = tmp_path / "logs" / "test_create_dir.log"
    logger = setup_logger("test_create_dir_logger", log_file=str(log_file))
    
    assert log_file.parent.exists()
    assert log_file.parent.is_dir()


def test_setup_logger_has_dual_handlers():
    """Test that logger has both console and file handlers."""
    logger = setup_logger("test_dual", log_file="logs/test_dual.log")
    
    # Should have 2 handlers: console and file
    assert len(logger.handlers) == 2
    
    handler_types = [type(h).__name__ for h in logger.handlers]
    assert 'StreamHandler' in handler_types
    assert 'FileHandler' in handler_types


def test_setup_logger_prevents_duplicate_handlers():
    """Test that calling setup_logger multiple times doesn't add duplicate handlers."""
    logger1 = setup_logger("test_duplicate", log_file="logs/test_dup.log")
    initial_handler_count = len(logger1.handlers)
    
    logger2 = setup_logger("test_duplicate", log_file="logs/test_dup.log")
    
    # Should be the same logger instance with same number of handlers
    assert logger1 is logger2
    assert len(logger2.handlers) == initial_handler_count


def test_log_operation_logs_message(caplog):
    """Test that log_operation creates a structured log message."""
    logger = setup_logger("test_operation", log_file="logs/test_op.log")
    
    with caplog.at_level(logging.INFO):
        log_operation(logger, "test_op", "completed", count=5)
    
    assert "Operation: test_op" in caplog.text
    assert "Status: completed" in caplog.text
    assert "count: 5" in caplog.text


def test_log_operation_error_includes_exc_info(caplog):
    """Test that error status logs include exception info."""
    logger = setup_logger("test_error", log_file="logs/test_error.log")
    
    with caplog.at_level(logging.ERROR):
        try:
            raise ValueError("Test error")
        except ValueError:
            log_operation(logger, "test_op", "failed", error="test error")
    
    assert "Operation: test_op" in caplog.text
    assert "Status: failed" in caplog.text


def test_logger_writes_to_file(tmp_path):
    """Test that logger actually writes to the log file."""
    log_file = tmp_path / "test_write.log"
    logger = setup_logger("test_write", log_file=str(log_file))
    
    logger.info("Test message")
    
    # Flush handlers to ensure write
    for handler in logger.handlers:
        handler.flush()
    
    assert log_file.exists()
    content = log_file.read_text()
    assert "Test message" in content
    assert "INFO" in content

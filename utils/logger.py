"""
Logging configuration for the Options Trading Bot
Provides structured logging with file and console handlers
"""

import logging
import logging.handlers
import os
from datetime import datetime


def setup_logger(name, log_file=None, level=logging.INFO):
    """
    Setup logger with both file and console handlers
    
    Args:
        name: Logger name
        log_file: Path to log file (optional)
        level: Logging level
        
    Returns:
        Configured logger instance
    """
    
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    
    # File handler (if path provided)
    if log_file is None:
        log_file = './logs/bot.log'
    
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setLevel(level)
    file_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_format)
    
    # Add handlers to logger
    if not logger.handlers:  # Avoid duplicate handlers
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger


# Create default logger
logger = setup_logger('OptionBot', './logs/bot.log', logging.INFO)


def log_exception(exc, logger_instance=None):
    """Log exception with traceback"""
    if logger_instance is None:
        logger_instance = logger
    logger_instance.exception(f"Exception occurred: {exc}")

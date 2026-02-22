"""
Logger Utility
==============
Centralized logging configuration
"""

import sys
import logging
from pathlib import Path
from loguru import logger
from config.settings import settings


def setup_logger(name: str = None):
    """
    Setup logger instance
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    # Remove default handler
    logger.remove()
    
    # Console handler
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.LOG_LEVEL,
        colorize=True
    )
    
    # File handler
    log_path = Path(settings.LOG_FILE_PATH)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        settings.LOG_FILE_PATH,
        rotation="100 MB",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.LOG_LEVEL
    )
    
    return logger


def get_logger(name: str):
    """Get logger for module"""
    return logger.bind(module=name)

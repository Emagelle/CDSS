"""
日志管理模块

提供统一的日志记录功能，支持文件轮转和多种输出格式。
"""

import os
import logging
import logging.handlers
from pathlib import Path
from typing import Optional

# 默认日志配置
DEFAULT_LOG_LEVEL = logging.INFO
DEFAULT_LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
DEFAULT_LOG_FILE = 'logs/cdss.log'
DEFAULT_MAX_BYTES = 10 * 1024 * 1024  # 10MB
DEFAULT_BACKUP_COUNT = 10


def setup_logging(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    log_format: Optional[str] = None
):
    """
    设置日志配置
    
    Args:
        log_level: 日志级别
        log_file: 日志文件路径
        log_format: 日志格式
    """
    # 从环境变量或参数获取配置
    level = _get_log_level(log_level or os.getenv('LOG_LEVEL', 'INFO'))
    log_path = log_file or os.getenv('LOG_FILE', DEFAULT_LOG_FILE)
    fmt = log_format or DEFAULT_LOG_FORMAT
    
    # 创建日志目录
    log_dir = Path(log_path).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 配置根日志器
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 创建格式化器
    formatter = logging.Formatter(fmt)
    
    # 添加文件处理器（带轮转）
    file_handler = logging.handlers.RotatingFileHandler(
        log_path,
        maxBytes=DEFAULT_MAX_BYTES,
        backupCount=DEFAULT_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 设置第三方库的日志级别
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy').setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    获取日志器
    
    Args:
        name: 日志器名称
    
    Returns:
        日志器实例
    """
    return logging.getLogger(name)


def _get_log_level(level_str: str) -> int:
    """
    将日志级别字符串转换为对应的常量
    
    Args:
        level_str: 日志级别字符串
    
    Returns:
        日志级别常量
    """
    level_map = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL,
    }
    
    return level_map.get(level_str.upper(), DEFAULT_LOG_LEVEL)


class LoggerAdapter(logging.LoggerAdapter):
    """
    日志适配器，用于添加上下文信息
    """
    
    def process(self, msg, kwargs):
        """
        处理日志记录
        
        Args:
            msg: 日志消息
            kwargs: 关键字参数
        
        Returns:
            处理后的消息和参数
        """
        # 添加上下文信息
        context = self.extra.get('context', '')
        if context:
            msg = f"[{context}] {msg}"
        
        return msg, kwargs


if __name__ == '__main__':
    # 测试日志功能
    setup_logging('DEBUG')
    
    logger = get_logger(__name__)
    logger.debug("这是一条调试日志")
    logger.info("这是一条信息日志")
    logger.warning("这是一条警告日志")
    logger.error("这是一条错误日志")
    logger.critical("这是一条严重错误日志")

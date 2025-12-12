import logging
import os
from logging.handlers import TimedRotatingFileHandler


def setup_logger(name: str, log_dir: str = "./logs") -> logging.Logger:
    """
    设置结构化日志记录器
    
    Args:
        name: 日志记录器名称
        log_dir: 日志文件存储目录
        
    Returns:
        配置好的日志记录器
    """
    # 创建日志目录
    os.makedirs(log_dir, exist_ok=True)
    
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # 避免重复添加处理器
    if not logger.handlers:
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 创建文件处理器，按天滚动
        file_handler = TimedRotatingFileHandler(
            os.path.join(log_dir, f"{name}.log"),
            when="midnight",
            interval=1,
            backupCount=7
        )
        file_handler.setLevel(logging.INFO)
        
        # 设置日志格式
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)
        
        # 添加处理器
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger


# 创建默认日志记录器
logger = setup_logger("quant_factors")
import logging
import time
import traceback
from datetime import datetime
from typing import Callable, Any
import os

class RetryHandler:
    """重试处理器"""
    
    def __init__(self, max_retries: int = 3, delay: int = 60):
        self.max_retries = max_retries
        self.delay = delay
    
    def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """带重试的执行"""
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                logging.warning(f"第 {attempt + 1} 次执行失败: {str(e)}")
                
                if attempt < self.max_retries - 1:
                    logging.info(f"{self.delay}秒后重试...")
                    time.sleep(self.delay)
                else:
                    logging.error(f"所有 {self.max_retries} 次尝试均失败")
        
        raise last_exception

def setup_logging():
    """设置日志配置"""
    log_dir = "logs"
    error_dir = "logs/errors"
    
    for directory in [log_dir, error_dir]:
        if not os.path.exists(directory):
            os.makedirs(directory)
    
    # 主日志文件
    log_filename = f"{log_dir}/prediction_system.log"
    
    # 错误日志文件
    error_filename = f"{error_dir}/errors.log"
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 配置根日志记录器
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # 清除已有的处理器
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # 文件处理器（主日志）
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    
    # 文件处理器（错误日志）
    error_handler = logging.FileHandler(error_filename, encoding='utf-8')
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    
    # 添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)
    
    return logger
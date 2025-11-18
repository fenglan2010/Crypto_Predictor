import os
import psutil
import logging
from datetime import datetime

def check_system_resources():
    """检查系统资源使用情况"""
    try:
        resources = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('.').percent,
            'running_time': get_process_running_time()
        }
        return resources
    except:
        return {}

def get_process_running_time():
    """获取进程运行时间"""
    try:
        process = psutil.Process()
        create_time = datetime.fromtimestamp(process.create_time())
        running_time = datetime.now() - create_time
        return str(running_time).split('.')[0]
    except:
        return "未知"

def log_system_status():
    """记录系统状态"""
    resources = check_system_resources()
    
    if not resources:
        logging.warning("无法获取系统资源状态")
        return
    
    status_message = (
        f"📊 系统状态 - "
        f"CPU: {resources['cpu_percent']:.1f}% | "
        f"内存: {resources['memory_percent']:.1f}% | "
        f"磁盘: {resources['disk_usage']:.1f}% | "
        f"运行时间: {resources['running_time']}"
    )
    
    logging.info(status_message)
    
    # 资源使用警告
    if resources['cpu_percent'] > 80:
        logging.warning("⚠️ CPU使用率过高!")
    if resources['memory_percent'] > 80:
        logging.warning("⚠️ 内存使用率过高!")
    if resources['disk_usage'] > 90:
        logging.warning("⚠️ 磁盘空间不足!")

if __name__ == "__main__":
    from utils.error_handler import setup_logging
    setup_logging()
    log_system_status()
import time
import schedule
import logging
import os
import sys
from datetime import datetime
import traceback

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import main
from utils.error_handler import setup_logging

def safe_prediction_job():
    """安全的预测任务执行，包含错误处理"""
    job_start_time = datetime.now()
    logging.info(f"🔄 开始执行预测任务: {job_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # 执行主预测任务
        main()
        
        job_end_time = datetime.now()
        duration = (job_end_time - job_start_time).total_seconds()
        logging.info(f"✅ 预测任务完成! 耗时: {duration:.2f}秒")
        logging.info(f"⏰ 下次执行时间: {(datetime.now()).strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        job_end_time = datetime.now()
        duration = (job_end_time - job_start_time).total_seconds()
        logging.error(f"❌ 预测任务执行失败! 耗时: {duration:.2f}秒")
        logging.error(f"错误信息: {str(e)}")
        logging.error(f"错误详情:\n{traceback.format_exc()}")

def print_system_info():
    """打印系统信息"""
    print("=" * 80)
    print("🤖 加密货币趋势预测系统 - 持续运行模式")
    print("=" * 80)
    print(f"🕒 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("⏰ 运行频率: 每30分钟执行一次预测")
    print("📊 功能特点:")
    print("   • 自动数据收集和特征工程")
    print("   • 机器学习模型持续学习")
    print("   • 多币种多时间框架预测")
    print("   • 实时模型性能监控")
    print("   • 自动错误处理和日志记录")
    print("🛑 停止方式: 按 Ctrl+C")
    print("=" * 80)

def cleanup():
    """清理资源"""
    logging.info("🛑 正在停止预测系统...")
    print("\n👋 预测系统已停止")
    print(f"📅 最后运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main_continuous():
    """主持续运行函数"""
    # 设置日志
    setup_logging()
    
    # 打印系统信息
    print_system_info()
    
    # 设置定时任务 - 每30分钟执行一次
    schedule.every(30).minutes.do(safe_prediction_job)
    
    # 立即执行第一次任务
    print("\n🚀 立即执行首次预测...")
    safe_prediction_job()
    
    # 计算下次运行时间
    next_run = schedule.next_run()
    if next_run:
        next_time = next_run.strftime('%H:%M:%S')
        print(f"\n⏳ 下次自动预测: {next_time}")
    
    try:
        # 主循环
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
            
    except KeyboardInterrupt:
        cleanup()
    except Exception as e:
        logging.error(f"系统运行异常: {str(e)}")
        cleanup()

if __name__ == "__main__":
    main_continuous()
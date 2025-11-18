import os
import sys
from dotenv import load_dotenv  # 新增
import warnings
warnings.filterwarnings('ignore')

# 加载.env文件
load_dotenv()  # 新增

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.collector import BinanceDataCollector
from features.engineering import FeatureEngineer
from models.trainer import AdvancedModelTrainer
from prediction.engine import PredictionEngine
from utils.helpers import format_prediction_results, save_results_to_file, save_json_results
from utils.error_handler import setup_logging
from config.settings import SYMBOLS, TIMEFRAMES

def main():
    # 设置日志
    logger = setup_logging()
    
    print("🚀 启动加密货币趋势预测系统 - 增强版")
    print("=" * 60)
    
    # 检查环境变量
    api_key = os.getenv('BINANCE_API_KEY')
    secret_key = os.getenv('BINANCE_SECRET_KEY')
    
    if not api_key or not secret_key:
        print("⚠️  警告: 未设置币安API环境变量")
        print("   请创建 .env 文件并设置 BINANCE_API_KEY 和 BINANCE_SECRET_KEY")
        print("   或者设置系统环境变量")
        print("   系统将继续运行，但可能无法获取最新数据")
    else:
        print("✅ API密钥已配置")
    
    # 初始化组件
    use_proxy = True  # 根据您的网络环境设置
    data_collector = BinanceDataCollector(use_proxy=use_proxy)
    feature_engineer = FeatureEngineer()
    model_trainer = AdvancedModelTrainer()
    
    # 测试连接
    if not data_collector.test_connection():
        print("❌ 无法连接到币安API，请检查网络或代理设置")
        print("   系统将继续使用模拟数据进行训练")
    else:
        print("✅ 连接到币安API成功")
    
    # 尝试加载已有模型
    print("🔍 加载已有模型...")
    models_loaded = model_trainer.load_models('trained_models')
    if not models_loaded:
        print("📝 未找到已有模型，将训练新模型")
    else:
        print("✅ 模型加载成功")
        # 显示模型健康状态
        health_report = model_trainer.get_model_health_report()
        print(f"🏥 模型健康状态: {health_report.get('overall_health', '未知')}")
    
    # 创建预测引擎
    prediction_engine = PredictionEngine(
        data_collector=data_collector,
        feature_engineer=feature_engineer,
        model_trainer=model_trainer
    )
    
    print(f"📈 分析币种: {', '.join(SYMBOLS)}")
    print(f"⏰ 时间周期: {', '.join(TIMEFRAMES)}")
    print("🔄 开始数据收集和模型训练...")
    print("")
    
    try:
        # 获取综合预测
        results = prediction_engine.get_comprehensive_prediction(SYMBOLS, TIMEFRAMES)
        
        # 显示结果
        formatted_output = format_prediction_results(results)
        print(formatted_output)
        
        # 保存结果
        save_results_to_file(results)
        save_json_results(results)
        
        # 保存模型（用于持续学习）
        model_trainer.save_models('trained_models')
        print("💾 模型已保存至 'trained_models' 目录")
        
        # 显示最终状态
        health_report = results.get('health_report', {})
        print(f"🎯 最终状态: {health_report.get('overall_health', '未知')}")
        print("✅ 预测完成！")
        
    except Exception as e:
        print(f"❌ 预测过程出错: {e}")
        logger.error(f"预测错误: {e}")

if __name__ == "__main__":
    main()
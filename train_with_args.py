import argparse
import os
import sys
from dotenv import load_dotenv
import warnings
warnings.filterwarnings('ignore')

# 加载.env文件
load_dotenv()

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.collector import BinanceDataCollector
from features.engineering import FeatureEngineer
from models.trainer import AdvancedModelTrainer
from config.settings import SYMBOLS, TIMEFRAMES

def validate_symbols(symbols):
    """验证币种参数"""
    if symbols is None:
        return SYMBOLS
    
    valid_symbols = []
    for symbol in symbols:
        if symbol in SYMBOLS:
            valid_symbols.append(symbol)
        else:
            print(f"⚠️  警告: 跳过无效币种 {symbol}")
    
    return valid_symbols if valid_symbols else SYMBOLS

def validate_timeframes(timeframes):
    """验证时间框架参数"""
    if timeframes is None:
        return TIMEFRAMES
    
    valid_timeframes = []
    for tf in timeframes:
        if tf in TIMEFRAMES:
            valid_timeframes.append(tf)
        else:
            print(f"⚠️  警告: 跳过无效时间框架 {tf}")
    
    return valid_timeframes if valid_timeframes else TIMEFRAMES

def train_with_args(symbols=None, timeframes=None, force=False, clean=False):
    """
    带参数的训练函数
    
    Args:
        symbols: 要训练的币种列表
        timeframes: 要训练的时间框架列表  
        force: 是否强制重新训练
        clean: 是否先清理现有模型
    """
    # 验证输入参数
    symbols = validate_symbols(symbols)
    timeframes = validate_timeframes(timeframes)
    
    print(f"🔧 训练配置")
    print(f"   币种: {symbols}")
    print(f"   时间框架: {timeframes}")
    print(f"   强制重训: {'是' if force else '否'}")
    print(f"   清理模式: {'是' if clean else '否'}")
    print("=" * 60)
    
    # 初始化组件
    use_proxy = True
    data_collector = BinanceDataCollector(use_proxy=use_proxy)
    feature_engineer = FeatureEngineer()
    model_trainer = AdvancedModelTrainer()
    
    # 清理模式：删除模型目录
    if clean:
        import shutil
        if os.path.exists('trained_models'):
            shutil.rmtree('trained_models')
            print("🗑️  已清理模型目录")
    
    # 加载现有模型（如果存在）
    models_loaded = model_trainer.load_models('trained_models')
    if models_loaded:
        print(f"📥 已加载 {len(model_trainer.models)} 个现有模型")
    
    if force:
        # 强制模式：重置特定模型的训练记录
        reset_count = 0
        for symbol in symbols:
            for timeframe in timeframes:
                model_key = f"{symbol}_{timeframe}"
                if model_key in model_trainer.model_metadata:
                    # 重置训练时间，强制重新训练
                    model_trainer.model_metadata[model_key]['last_trained'] = None
                    reset_count += 1
        if reset_count > 0:
            print(f"🔄 已重置 {reset_count} 个模型的训练时间")
    
    print("📊 正在收集训练数据...")
    all_data = data_collector.get_multiple_symbols_data(symbols, timeframes)
    
    trained_models = 0
    skipped_models = 0
    failed_models = 0
    
    for symbol in symbols:
        for timeframe in timeframes:
            model_key = f"{symbol}_{timeframe}"
            print(f"\n🔍 处理 {symbol} {timeframe}...")
            
            if symbol in all_data and timeframe in all_data[symbol]:
                df = all_data[symbol][timeframe]
                
                if not df.empty:
                    # 计算特征
                    df_with_features = feature_engineer.create_features(df)
                    
                    if not df_with_features.empty and 'target' in df_with_features.columns:
                        X, y = feature_engineer.prepare_training_data(df_with_features)
                        
                        if not X.empty:
                            # 检查是否需要训练
                            needs_train = force or model_trainer.needs_retraining(symbol, timeframe)
                            
                            if needs_train:
                                try:
                                    print(f"   🔄 开始训练...")
                                    model_info = model_trainer.train_model(X, y, symbol, timeframe)
                                    if model_info:
                                        trained_models += 1
                                        accuracy = model_info.get('accuracy', 0)
                                        print(f"   ✅ 训练完成 - 准确率: {accuracy:.4f}")
                                    else:
                                        failed_models += 1
                                        print(f"   ❌ 训练失败")
                                except Exception as e:
                                    failed_models += 1
                                    print(f"   ❌ 训练异常: {e}")
                            else:
                                skipped_models += 1
                                print(f"   ⏭️  跳过训练（模型状态良好）")
                        else:
                            failed_models += 1
                            print(f"   ❌ 特征数据为空")
                    else:
                        failed_models += 1
                        print(f"   ❌ 特征工程失败")
                else:
                    failed_models += 1
                    print(f"   ❌ 数据为空")
            else:
                failed_models += 1
                print(f"   ❌ 未获取到数据")
    
    # 保存模型
    if trained_models > 0:
        model_trainer.save_models('trained_models')
        print(f"\n🎉 训练完成统计:")
        print(f"   ✅ 成功训练: {trained_models} 个模型")
        print(f"   ⏭️  跳过训练: {skipped_models} 个模型") 
        print(f"   ❌ 训练失败: {failed_models} 个模型")
        
        # 显示模型健康报告
        health_report = model_trainer.get_model_health_report()
        print(f"   🏥 模型健康状态: {health_report.get('overall_health', '未知')}")
    else:
        print(f"\n⚠️ 没有成功训练任何模型")
        print(f"   跳过: {skipped_models}, 失败: {failed_models}")

def list_available_options():
    """显示可用的币种和时间框架选项"""
    print("📋 可用选项:")
    print("   币种:", SYMBOLS)
    print("   时间框架:", TIMEFRAMES)
    print("\n💡 使用示例:")
    print("   python train_with_args.py --symbols BTCUSDT ETHUSDT --timeframes 1h --force")
    print("   python train_with_args.py --clean")
    print("   python train_with_args.py --list")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='手动训练加密货币预测模型',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 训练所有币种和时间框架
  python train_with_args.py

  # 只训练BTC和ETH的1小时数据
  python train_with_args.py --symbols BTCUSDT ETHUSDT --timeframes 1h

  # 强制重新训练所有模型
  python train_with_args.py --force

  # 清理并重新训练
  python train_with_args.py --clean

  # 显示可用选项
  python train_with_args.py --list
        '''
    )
    
    parser.add_argument(
        '--symbols', 
        nargs='+', 
        help='要训练的币种列表，例如: --symbols BTCUSDT ETHUSDT'
    )
    
    parser.add_argument(
        '--timeframes', 
        nargs='+', 
        help='要训练的时间框架列表，例如: --timeframes 1h 30m'
    )
    
    parser.add_argument(
        '--force', 
        action='store_true',
        help='强制重新训练，即使模型状态良好'
    )
    
    parser.add_argument(
        '--clean', 
        action='store_true',
        help='先清理现有模型，然后重新训练'
    )
    
    parser.add_argument(
        '--list', 
        action='store_true',
        help='显示可用的币种和时间框架选项'
    )
    
    args = parser.parse_args()
    
    if args.list:
        list_available_options()
    else:
        train_with_args(
            symbols=args.symbols,
            timeframes=args.timeframes,
            force=args.force,
            clean=args.clean
        )
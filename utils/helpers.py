import pandas as pd
import numpy as np
from datetime import datetime
import json
import os
from typing import Dict, List, Any, Tuple

def format_prediction_results(results: Dict) -> str:
    """格式化预测结果 - 更新版本"""
    output = []
    
    output.append("=" * 100)
    output.append("📊 加密货币趋势预测分析报告 - 增强版")
    output.append("=" * 100)
    
    # 处理timestamp，确保它是datetime对象
    timestamp = results['timestamp']
    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp)
    
    output.append(f"生成时间: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("")
    
    # 显示模型健康状态
    health_report = results.get('health_report', {})
    output.append("🏥 模型健康状态:")
    output.append("-" * 100)
    output.append(f"总体状态: {health_report.get('overall_health', '未知')}")
    output.append(f"模型数量: {health_report.get('total_models', 0)}")
    if health_report.get('issues'):
        output.append("⚠️ 需关注问题:")
        for issue in health_report.get('issues', [])[:3]:
            output.append(f"  • {issue}")
    output.append("")
    
    # 显示最佳预测
    output.append("🎯 最佳预测结果 (按置信度排序):")
    output.append("-" * 100)
    
    best_predictions = results.get('best_predictions', [])
    for i, pred in enumerate(best_predictions, 1):
        confidence_indicator = "✅" if getattr(pred, 'is_confident', True) else "⚠️"
        output.append(f"{i}. {confidence_indicator} {pred.symbol:8} | 周期: {pred.timeframe:4} | 方向: {pred.direction:6}")
        output.append(f"   📈 当前价格: ${pred.current_price:>12.4f}")
        output.append(f"   🛡️  支撑位: ${pred.support:>12.4f} | 阻力位: ${pred.resistance:>12.4f}")
        output.append(f"   ✅ 置信度: {pred.confidence:>7.1%} | 建议: {pred.recommendation}")
        output.append("")
    
    # 显示高置信度预测单独分组
    confident_predictions = results.get('confident_predictions', [])
    if confident_predictions:
        output.append("💎 高置信度预测 (置信度 > 60%):")
        output.append("-" * 100)
        for pred in confident_predictions[:5]:
            direction = "↑" if pred.prediction == 1 else "↓"
            output.append(f"  {pred.symbol} {pred.timeframe}: {direction} (置信度: {pred.confidence:.1%})")
        output.append("")
    
    # 特征重要性分析
    feature_analysis = results.get('feature_analysis', {})
    if feature_analysis:
        output.append("🔍 特征重要性分析 (示例):")
        output.append("-" * 100)
        for model_key, analysis in list(feature_analysis.items())[:2]:
            top_features = analysis.get('top_features', [])[:3]
            if top_features:
                output.append(f"{model_key}:")
                for feature, importance in top_features:
                    output.append(f"  {feature}: {importance:.4f}")
        output.append("")
    
    # 显示所有预测概览
    output.append("📋 所有预测概览:")
    output.append("-" * 100)
    
    # 按币种分组显示
    all_predictions = results.get('all_predictions', [])
    symbols = set(pred.symbol for pred in all_predictions)
    
    for symbol in sorted(symbols):
        symbol_predictions = [p for p in all_predictions if p.symbol == symbol]
        if not symbol_predictions:
            continue
            
        output.append(f"{symbol}:")
        
        for pred in symbol_predictions:
            direction = "↑" if pred.prediction == 1 else "↓"
            confidence_indicator = "✓" if getattr(pred, 'is_confident', True) else "~"
            output.append(f"  {pred.timeframe}: {direction}{confidence_indicator} (置信度: {pred.confidence:.1%}) | "
                         f"1H: {pred.price_change_1h:+.2f}% | 24H: {pred.price_change_24h:+.2f}%")
        output.append("")
    
    # 显示模型性能
    output.append("🤖 模型性能统计:")
    output.append("-" * 100)
    
    performance = results.get('model_performance', {})
    if performance:
        for model_key, stats in performance.items():
            if stats['total_predictions'] > 0:
                accuracy = stats['accuracy']
                last_trained = stats['last_trained']
                if last_trained and isinstance(last_trained, str):
                    last_trained = datetime.fromisoformat(last_trained)
                last_trained_str = last_trained.strftime('%m-%d %H:%M') if last_trained and isinstance(last_trained, datetime) else 'N/A'
                avg_confidence = stats.get('average_confidence', 0)
                output.append(f"{model_key:15} | 准确率: {accuracy:>6.1%} | 平均置信度: {avg_confidence:>6.1%} | "
                             f"总预测: {stats['total_predictions']:>4} | 最后训练: {last_trained_str}")
    else:
        output.append("暂无性能统计数据")
    
    output.append("")
    output.append("💡 说明:")
    output.append("- 置信度 > 70%: 高可靠性信号")
    output.append("- 置信度 60%-70%: 中等可靠性信号") 
    output.append("- 置信度 < 60%: 低可靠性信号，建议谨慎参考")
    output.append("- ✓ 表示高置信度预测，~ 表示低置信度预测")
    output.append("=" * 100)
    
    return "\n".join(output)

def save_results_to_file(results: Dict, filename: str = None):
    """保存结果到文件"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"prediction_results/prediction_{timestamp}.txt"
    
    # 创建目录
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    formatted_results = format_prediction_results(results)
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(formatted_results)
    
    print(f"📄 预测结果已保存至: {filename}")
    
    return formatted_results

def save_json_results(results: Dict, filename: str = None):
    """保存JSON格式结果"""
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"prediction_results/prediction_{timestamp}.json"
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    # 转换dataclass为字典，处理所有datetime对象
    def convert_to_dict(obj):
        if hasattr(obj, '__dict__'):
            result = {}
            for k, v in obj.__dict__.items():
                result[k] = convert_to_dict(v)
            return result
        elif isinstance(obj, (list, tuple)):
            return [convert_to_dict(item) for item in obj]
        elif isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif pd.isna(obj):  # 处理NaN值
            return None
        else:
            return obj
    
    try:
        # 深度转换所有对象
        json_data = convert_to_dict(results)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"📊 JSON结果已保存至: {filename}")
    except Exception as e:
        print(f"❌ 保存JSON结果失败: {e}")
        # 创建简化版本的JSON文件
        try:
            simplified_data = {
                'timestamp': results.get('timestamp'),
                'best_predictions_count': len(results.get('best_predictions', [])),
                'all_predictions_count': len(results.get('all_predictions', [])),
                'model_count': len(results.get('model_performance', {})),
                'error': f"完整数据序列化失败: {str(e)}"
            }
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(simplified_data, f, indent=2, ensure_ascii=False)
            print(f"📊 简化版JSON结果已保存至: {filename}")
        except:
            print("❌ 连简化版JSON也无法保存")
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any  # 添加类型导入
from dataclasses import dataclass
from datetime import datetime

@dataclass
class PredictionResult:
    symbol: str
    timeframe: str
    prediction: int  # 1: 上涨, 0: 下跌
    confidence: float
    support: float
    resistance: float
    current_price: float
    price_change_1h: float
    price_change_24h: float
    is_confident: bool = True  # 新增字段

@dataclass
class BestPrediction:
    symbol: str
    timeframe: str
    direction: str
    confidence: float
    current_price: float
    support: float
    resistance: float
    recommendation: str
    is_confident: bool = True  # 新增字段

class PredictionEngine:
    def __init__(self, data_collector, feature_engineer, model_trainer):
        self.data_collector = data_collector
        self.feature_engineer = feature_engineer
        self.model_trainer = model_trainer
        self.prediction_history: Dict[str, List] = {}  # 新增预测历史记录
    
    def get_comprehensive_prediction(self, symbols: List[str], timeframes: List[str]) -> Dict[str, Any]:
        """获取综合预测结果 - 更新版本"""
        all_predictions: List[PredictionResult] = []
        confident_predictions: List[PredictionResult] = []  # 新增：高置信度预测
        
        print("正在收集市场数据...")
        all_data = self.data_collector.get_multiple_symbols_data(symbols, timeframes)
        
        # 先收集所有数据，再统一处理
        training_data: Dict[str, Dict] = {}  # 存储需要训练的数据
        
        for symbol in symbols:
            for timeframe in timeframes:
                if symbol in all_data and timeframe in all_data[symbol]:
                    df = all_data[symbol][timeframe]
                    
                    if not df.empty:
                        df_with_features = self.feature_engineer.create_features(df)
                        
                        if not df_with_features.empty and 'target' in df_with_features.columns:
                            X, y = self.feature_engineer.prepare_training_data(df_with_features)
                            
                            if not X.empty:
                                training_data[f"{symbol}_{timeframe}"] = {
                                    'X': X, 
                                    'y': y,
                                    'df': df,
                                    'symbol': symbol,
                                    'timeframe': timeframe
                                }
        
        # 批量处理训练和预测
        for data_key, data_info in training_data.items():
            symbol = data_info['symbol']
            timeframe = data_info['timeframe']
            X = data_info['X']
            y = data_info['y']
            df = data_info['df']
            
            try:
                # 检查是否需要训练或增量学习
                if self.model_trainer.needs_retraining(symbol, timeframe):
                    print(f"🔄 训练模型 {symbol} {timeframe}...")
                    self.model_trainer.train_model(X, y, symbol, timeframe)
                else:
                    # 尝试增量学习
                    try:
                        print(f"🔄 增量学习 {symbol} {timeframe}...")
                        self.model_trainer.incremental_learning(X, y, symbol, timeframe)
                    except Exception as e:
                        print(f"增量学习失败，使用现有模型: {e}")
                
                # 使用带置信度的预测
                prediction, confidence, is_confident = self.model_trainer.predict_with_confidence(
                    X, symbol, timeframe, confidence_threshold=0.6
                )
                
                # 计算技术指标
                support, resistance = self.feature_engineer.calculate_support_resistance(df)
                current_price = df['close'].iloc[-1]
                price_change_1h = self.calculate_price_change(df, hours=1)
                price_change_24h = self.calculate_price_change(df, hours=24)
                
                # 创建预测结果
                pred_result = PredictionResult(
                    symbol=symbol,
                    timeframe=timeframe,
                    prediction=prediction,
                    confidence=confidence,
                    support=support,
                    resistance=resistance,
                    current_price=current_price,
                    price_change_1h=price_change_1h,
                    price_change_24h=price_change_24h,
                    is_confident=is_confident
                )
                
                all_predictions.append(pred_result)
                
                # 记录高置信度预测
                if is_confident:
                    confident_predictions.append(pred_result)
                
                # 记录预测历史（用于后续准确率验证）
                self._record_prediction_history(symbol, timeframe, prediction, current_price)
                
            except Exception as e:
                print(f"预测错误 {symbol} {timeframe}: {e}")
        
        # 选择最佳预测
        best_predictions = self.select_best_predictions(all_predictions)
        
        # 生成模型健康报告
        health_report = self.model_trainer.get_model_health_report()
        
        # 特征重要性分析
        feature_analysis: Dict[str, Any] = {}
        for symbol in symbols[:2]:  # 只分析前两个币种以节省时间
            for timeframe in timeframes[:1]:
                try:
                    analysis = self.model_trainer.get_feature_importance_analysis(symbol, timeframe)
                    feature_analysis[f"{symbol}_{timeframe}"] = analysis
                except:
                    pass
        
        return {
            'all_predictions': all_predictions,
            'confident_predictions': confident_predictions,
            'best_predictions': best_predictions,
            'model_performance': self.model_trainer.get_model_performance(),
            'health_report': health_report,
            'feature_analysis': feature_analysis,
            'timestamp': datetime.now()
        }
    
    def _record_prediction_history(self, symbol: str, timeframe: str, prediction: int, current_price: float):
        """记录预测历史用于后续验证"""
        key = f"{symbol}_{timeframe}"
        if key not in self.prediction_history:
            self.prediction_history[key] = []
        
        self.prediction_history[key].append({
            'timestamp': datetime.now(),
            'prediction': prediction,
            'price': current_price,
            'actual': None  # 稍后更新实际结果
        })
        
        # 只保留最近100条记录
        if len(self.prediction_history[key]) > 100:
            self.prediction_history[key] = self.prediction_history[key][-100:]
    
    def update_actual_results(self, symbol: str, timeframe: str, actual_price: float):
        """更新实际价格结果用于准确率计算"""
        key = f"{symbol}_{timeframe}"
        if key in self.prediction_history and self.prediction_history[key]:
            latest_pred = self.prediction_history[key][-1]
            if latest_pred['actual'] is None:
                # 计算实际涨跌 (1: 上涨, 0: 下跌)
                price_change = actual_price - latest_pred['price']
                actual_direction = 1 if price_change > 0 else 0
                latest_pred['actual'] = actual_direction
                
                # 更新模型准确率
                self.model_trainer.update_prediction_accuracy(
                    symbol, timeframe, 
                    latest_pred['prediction'], 
                    actual_direction
                )
    
    def calculate_price_change(self, df: pd.DataFrame, hours: int) -> float:
        """计算价格变化"""
        if len(df) < 4:
            return 0.0
        current_price = df['close'].iloc[-1]
        lookback_points = min(hours * 4, len(df) - 1)
        if lookback_points == 0:
            return 0.0
        past_price = df['close'].iloc[-lookback_points-1]
        return ((current_price - past_price) / past_price) * 100
    
    def select_best_predictions(self, predictions: List[PredictionResult], top_k: int = 3) -> List[BestPrediction]:
        """选择最佳预测结果"""
        if not predictions:
            return []
        
        # 优先选择高置信度的预测
        confident_predictions = [p for p in predictions if getattr(p, 'is_confident', True)]
        if confident_predictions:
            sorted_predictions = sorted(confident_predictions, key=lambda x: x.confidence, reverse=True)
        else:
            sorted_predictions = sorted(predictions, key=lambda x: x.confidence, reverse=True)
        
        best_predictions: List[BestPrediction] = []
        for pred in sorted_predictions[:top_k]:
            direction = "上涨 ↑" if pred.prediction == 1 else "下跌 ↓"
            recommendation = self.generate_recommendation(pred)
            
            best_pred = BestPrediction(
                symbol=pred.symbol,
                timeframe=pred.timeframe,
                direction=direction,
                confidence=pred.confidence,
                current_price=pred.current_price,
                support=pred.support,
                resistance=pred.resistance,
                recommendation=recommendation,
                is_confident=getattr(pred, 'is_confident', True)
            )
            best_predictions.append(best_pred)
        
        return best_predictions
    
    def generate_recommendation(self, pred: PredictionResult) -> str:
        """生成交易建议"""
        confidence = pred.confidence
        is_confident = getattr(pred, 'is_confident', True)
        
        if confidence >= 0.8 and is_confident:
            strength = "强烈"
        elif confidence >= 0.7 and is_confident:
            strength = "中等"
        elif confidence >= 0.6:
            strength = "轻度"
        else:
            strength = "谨慎"
        
        action = "买入" if pred.prediction == 1 else "卖出"
        confidence_note = " (高置信度)" if is_confident else " (低置信度)"
        
        return f"{strength}{action}信号{confidence_note} - 置信度 {confidence:.1%}"
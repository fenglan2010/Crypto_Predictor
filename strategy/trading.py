import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class PredictionResult:
    symbol: str
    timeframe: str
    prediction: int  # 1: 上涨, 0: 下跌
    confidence: float
    support: float
    resistance: float
    current_price: float

@dataclass
class TradingSignal:
    symbol: str
    direction: str  # 'LONG' or 'SHORT'
    entry_price: float
    target_price: float
    stop_loss: float
    leverage: int
    confidence: float
    timeframe: str

class TradingStrategy:
    def __init__(self, target_profit=0.015, leverage=4, stop_loss=0.01):
        self.target_profit = target_profit
        self.leverage = leverage
        self.stop_loss = stop_loss
    
    def calculate_trading_signal(self, prediction_result: PredictionResult) -> TradingSignal:
        """根据预测结果计算交易信号"""
        current_price = prediction_result.current_price
        direction = 'LONG' if prediction_result.prediction == 1 else 'SHORT'
        
        if direction == 'LONG':
            entry_price = current_price
            target_price = entry_price * (1 + self.target_profit)
            stop_loss_price = entry_price * (1 - self.stop_loss)
        else:
            entry_price = current_price
            target_price = entry_price * (1 - self.target_profit)
            stop_loss_price = entry_price * (1 + self.stop_loss)
        
        return TradingSignal(
            symbol=prediction_result.symbol,
            direction=direction,
            entry_price=round(entry_price, 4),
            target_price=round(target_price, 4),
            stop_loss=round(stop_loss_price, 4),
            leverage=self.leverage,
            confidence=prediction_result.confidence,
            timeframe=prediction_result.timeframe
        )
    
    def select_best_signal(self, signals: List[TradingSignal]) -> TradingSignal:
        """选择最佳交易信号"""
        if not signals:
            return None
            
        # 按置信度排序
        sorted_signals = sorted(signals, key=lambda x: x.confidence, reverse=True)
        return sorted_signals[0]

class PredictionEngine:
    def __init__(self, data_collector, feature_engineer, model_trainer):
        self.data_collector = data_collector
        self.feature_engineer = feature_engineer
        self.model_trainer = model_trainer
        self.trading_strategy = TradingStrategy()
    
    def get_comprehensive_prediction(self, symbols: List[str], timeframes: List[str]) -> Dict:
        """获取综合预测结果"""
        all_predictions = []
        all_signals = []
        
        # 收集所有数据
        all_data = self.data_collector.get_multiple_symbols_data(symbols, timeframes)
        
        for symbol in symbols:
            for timeframe in timeframes:
                if symbol in all_data and timeframe in all_data[symbol]:
                    df = all_data[symbol][timeframe]
                    
                    if not df.empty:
                        # 计算特征
                        df_with_features = self.feature_engineer.create_features(df)
                        
                        if not df_with_features.empty and 'target' in df_with_features.columns:
                            # 准备预测数据
                            X, y = self.feature_engineer.prepare_training_data(df_with_features)
                            
                            if not X.empty:
                                # 训练或使用现有模型进行预测
                                try:
                                    # 先训练模型
                                    self.model_trainer.train_model(X, y, symbol, timeframe)
                                    
                                    # 进行预测
                                    prediction, confidence = self.model_trainer.predict(X, symbol, timeframe)
                                    
                                    # 计算支撑阻力位
                                    support, resistance = self.feature_engineer.calculate_support_resistance(df)
                                    
                                    current_price = df['close'].iloc[-1]
                                    
                                    # 创建预测结果
                                    pred_result = PredictionResult(
                                        symbol=symbol,
                                        timeframe=timeframe,
                                        prediction=prediction,
                                        confidence=confidence,
                                        support=support,
                                        resistance=resistance,
                                        current_price=current_price
                                    )
                                    
                                    all_predictions.append(pred_result)
                                    
                                    # 生成交易信号
                                    signal = self.trading_strategy.calculate_trading_signal(pred_result)
                                    all_signals.append(signal)
                                    
                                except Exception as e:
                                    print(f"Error predicting {symbol} {timeframe}: {e}")
        
        # 选择最佳信号
        best_signal = self.trading_strategy.select_best_signal(all_signals)
        
        return {
            'all_predictions': all_predictions,
            'all_signals': all_signals,
            'best_signal': best_signal
        }
import os
from datetime import datetime

# API配置
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY', '')
BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY', '')

# 代理配置
PROXY_CONFIG = {
    'http': 'http://127.0.0.1:7890',
    'https': 'http://127.0.0.1:7890'
}

# 交易对配置
SYMBOLS = ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'XRPUSDT', 'SOLUSDT']
TIMEFRAMES = ['15m', '30m', '1h']

# 技术指标配置
TECHNICAL_INDICATORS = [
    'MACD', 'MACD_signal', 'MACD_hist',
    'RSI',
    'ADX',
    'ATR',
    'DMI_plus', 'DMI_minus', 'ADX_line',
    'OBV',
    'VOLUME'
]

# 机器学习配置 - 更新参数
MODEL_CONFIG = {
    'test_size': 0.2,
    'random_state': 42,
    'n_estimators': 200,  # 更新为200
    'max_depth': 15,      # 更新为15
    'retrain_interval': 12,
    'incremental_learning': True,
    'confidence_threshold': 0.7,  # 新增置信度阈值
    'enable_cross_validation': True,  # 新增交叉验证
    'enable_feature_analysis': True,  # 新增特征分析
    'min_samples_split': 10,
    'min_samples_leaf': 5
}

# 预测配置
PREDICTION_CONFIG = {
    'min_confidence': 0.6,
    'top_k_predictions': 3,
    'enable_confidence_filter': True  # 新增置信度过滤
}

# 持续运行配置
CONTINUOUS_CONFIG = {
    'interval_minutes': 30,
    'max_retries': 3,
    'retry_delay': 60,
    'log_retention_days': 7
}

# 数据配置
DATA_CONFIG = {
    'kline_limit': 1000,
    'request_delay': 0.1,
    'min_training_samples': 20
}
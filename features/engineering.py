import pandas as pd
import numpy as np
from typing import Tuple

class FeatureEngineer:
    def __init__(self):
        pass
    
    def calculate_macd(self, df: pd.DataFrame, fast_period=12, slow_period=26, signal_period=9) -> pd.DataFrame:
        """计算MACD指标"""
        df = df.copy()
        exp1 = df['close'].ewm(span=fast_period, adjust=False).mean()
        exp2 = df['close'].ewm(span=slow_period, adjust=False).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_signal'] = df['MACD'].ewm(span=signal_period, adjust=False).mean()
        df['MACD_hist'] = df['MACD'] - df['MACD_signal']
        return df
    
    def calculate_rsi(self, df: pd.DataFrame, period=14) -> pd.DataFrame:
        """计算RSI指标"""
        df = df.copy()
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        return df
    
    def calculate_adx(self, df: pd.DataFrame, period=14) -> pd.DataFrame:
        """计算ADX指标"""
        df = df.copy()
        high = df['high']
        low = df['low']
        close = df['close']
        
        # 计算+DM和-DM
        plus_dm = high.diff()
        minus_dm = low.diff().abs()
        
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)
        
        # 计算真实波幅(TR)
        tr1 = high - low
        tr2 = (high - close.shift()).abs()
        tr3 = (low - close.shift()).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # 计算方向指标
        plus_di = 100 * (plus_dm.ewm(alpha=1/period).mean() / tr.ewm(alpha=1/period).mean())
        minus_di = 100 * (minus_dm.ewm(alpha=1/period).mean() / tr.ewm(alpha=1/period).mean())
        
        # 计算ADX
        dx = 100 * ((plus_di - minus_di).abs() / (plus_di + minus_di))
        df['ADX'] = dx.ewm(alpha=1/period).mean()
        df['DMI_plus'] = plus_di
        df['DMI_minus'] = minus_di
        
        return df
    
    def calculate_atr(self, df: pd.DataFrame, period=14) -> pd.DataFrame:
        """计算ATR指标"""
        df = df.copy()
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = (high - close.shift()).abs()
        tr3 = (low - close.shift()).abs()
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        df['ATR'] = tr.rolling(window=period).mean()
        return df
    
    def calculate_obv(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算OBV指标"""
        df = df.copy()
        obv = (np.sign(df['close'].diff()) * df['volume']).fillna(0).cumsum()
        df['OBV'] = obv
        return df
    
    def calculate_support_resistance(self, df: pd.DataFrame, window=20) -> Tuple[float, float]:
        """计算支撑位和阻力位"""
        if len(df) < window:
            return df['low'].min(), df['high'].max()
            
        recent_highs = df['high'].rolling(window=window).max()
        recent_lows = df['low'].rolling(window=window).min()
        
        resistance = recent_highs.iloc[-1]
        support = recent_lows.iloc[-1]
        
        return support, resistance
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """创建所有技术指标特征"""
        if df.empty or len(df) < 50:
            return pd.DataFrame()
            
        try:
            df = self.calculate_macd(df)
            df = self.calculate_rsi(df)
            df = self.calculate_adx(df)
            df = self.calculate_atr(df)
            df = self.calculate_obv(df)
            
            # 添加价格变化特征
            df['price_change'] = df['close'].pct_change()
            df['volume_change'] = df['volume'].pct_change()
            
            # 添加移动平均线
            df['MA_5'] = df['close'].rolling(window=5).mean()
            df['MA_10'] = df['close'].rolling(window=10).mean()
            df['MA_20'] = df['close'].rolling(window=20).mean()
            df['MA_50'] = df['close'].rolling(window=50).mean()
            
            # 创建目标变量 (未来价格变化)
            df['target'] = np.where(df['close'].shift(-1) > df['close'], 1, 0)
            
            return df.dropna()
        except Exception as e:
            print(f"特征工程错误: {e}")
            return pd.DataFrame()
    
    def prepare_training_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """准备训练数据"""
        feature_columns = [
            'MACD', 'MACD_signal', 'MACD_hist', 'RSI', 'ADX', 
            'ATR', 'DMI_plus', 'DMI_minus', 'OBV', 'volume',
            'price_change', 'volume_change', 'MA_5', 'MA_10', 'MA_20', 'MA_50'
        ]
        
        # 确保所有特征列都存在
        available_features = [col for col in feature_columns if col in df.columns]
        
        if not available_features:
            return pd.DataFrame(), pd.Series()
            
        X = df[available_features]
        y = df['target']
        
        return X, y
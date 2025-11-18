import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.utils.class_weight import compute_class_weight
import joblib
import os
from typing import Dict, Tuple, Any, List, Optional
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class AdvancedModelTrainer:
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.feature_importance: Dict[str, Any] = {}
        self.model_metadata: Dict[str, Any] = {}
        self.training_history: Dict[str, Any] = {}
        
    def needs_retraining(self, symbol: str, timeframe: str, retrain_interval_hours: int = 12) -> bool:
        """检查模型是否需要重新训练"""
        model_key = f"{symbol}_{timeframe}"
        
        if model_key not in self.model_metadata:
            return True
            
        last_trained = self.model_metadata[model_key].get('last_trained')
        if not last_trained:
            return True
            
        # 检查数据漂移
        if self._check_data_drift(model_key):
            return True
            
        time_since_training = datetime.now() - last_trained
        return time_since_training > timedelta(hours=retrain_interval_hours)
    
    def _check_data_drift(self, model_key: str, window: int = 50) -> bool:
        """检查数据漂移"""
        if model_key not in self.training_history:
            return False
            
        history = self.training_history[model_key]
        if len(history) < window:
            return False
            
        recent_accuracies = [h['accuracy'] for h in history[-window:]]
        if len(recent_accuracies) < 10:
            return False
            
        # 如果最近准确率持续下降，触发重新训练
        recent_mean = np.mean(recent_accuracies[-10:])
        previous_mean = np.mean(recent_accuracies[-20:-10])
        
        return recent_mean < previous_mean * 0.9  # 下降超过10%
    
    def calculate_class_weights(self, y: pd.Series) -> Dict[int, float]:
        """计算类别权重处理不平衡数据"""
        classes = np.unique(y)
        weights = compute_class_weight('balanced', classes=classes, y=y)
        return dict(zip(classes, weights))
    
    def train_model(self, X: pd.DataFrame, y: pd.Series, symbol: str, timeframe: str) -> Dict[str, Any]:
        """训练单个模型并记录训练历史"""
        model_key = f"{symbol}_{timeframe}"
        
        if X.empty or len(X) < 20:
            print(f"训练数据不足 {model_key}")
            return {}
        
        # 计算类别权重
        class_weights = self.calculate_class_weights(y)
        
        # 修复：移除stratify参数，因为shuffle=False时不支持分层抽样
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=True  # 改为shuffle=True
        )
        
        # 使用更优的随机森林参数
        model = RandomForestClassifier(
            n_estimators=100,           # 减少树的数量以加快训练速度
            max_depth=10,               # 减少深度
            min_samples_split=5,        # 调整分裂参数
            min_samples_leaf=2,         # 调整叶子节点参数
            max_features='sqrt',        # 特征选择策略
            bootstrap=True,
            oob_score=True,             # 启用袋外评分
            random_state=42,
            n_jobs=-1,
            class_weight=class_weights  # 处理类别不平衡
        )
        
        model.fit(X_train, y_train)
        
        # 多维度评估模型
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        oob_score = model.oob_score_ if hasattr(model, 'oob_score_') else None
        
        # 交叉验证
        try:
            cv_scores = cross_val_score(model, X, y, cv=min(5, len(X)), scoring='accuracy')
            cv_mean = np.mean(cv_scores)
        except:
            cv_mean = accuracy  # 如果交叉验证失败，使用准确率
        
        # 记录训练历史
        training_info = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'oob_score': oob_score,
            'cv_mean': cv_mean,
            'training_date': datetime.now(),
            'samples_used': len(X_train),
            'feature_count': X.shape[1],
            'class_distribution': y.value_counts().to_dict()
        }
        
        # 保存模型和信息
        self.models[model_key] = {
            'model': model,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'features': X.columns.tolist(),
            'training_info': training_info,
            'feature_importance': dict(zip(X.columns, model.feature_importances_))
        }
        
        # 更新模型元数据
        if model_key not in self.model_metadata:
            self.model_metadata[model_key] = {
                'accuracy_history': [],
                'precision_history': [],
                'total_predictions': 0,
                'correct_predictions': 0,
                'confidence_distribution': []
            }
        
        self.model_metadata[model_key].update({
            'last_trained': datetime.now(),
            'accuracy_history': self.model_metadata[model_key].get('accuracy_history', []) + [accuracy],
            'precision_history': self.model_metadata[model_key].get('precision_history', []) + [precision]
        })
        
        # 记录训练历史
        if model_key not in self.training_history:
            self.training_history[model_key] = []
        
        self.training_history[model_key].append(training_info)
        
        # 特征重要性
        self.feature_importance[model_key] = dict(zip(X.columns, model.feature_importances_))
        
        print(f"✅ 模型训练完成 {model_key}")
        print(f"   📊 准确率: {accuracy:.4f} | 精确率: {precision:.4f}")
        print(f"   🔄 召回率: {recall:.4f} | F1分数: {f1:.4f}")
        print(f"   🎯 交叉验证: {cv_mean:.4f} | OOB分数: {oob_score or 'N/A'}")
        
        return self.models[model_key]
    
    def incremental_learning(self, X_new: pd.DataFrame, y_new: pd.Series, symbol: str, timeframe: str, 
                           learning_rate: float = 0.1) -> Dict[str, Any]:
        """增量学习 - 使用新数据更新模型"""
        model_key = f"{symbol}_{timeframe}"
        
        if model_key not in self.models:
            print(f"未找到现有模型 {model_key}，训练新模型...")
            return self.train_model(X_new, y_new, symbol, timeframe)
        
        try:
            model_info = self.models[model_key]
            old_model = model_info['model']
            
            # 确保特征一致
            X_new_aligned = X_new[model_info['features']]
            
            # 使用加权训练：新数据权重更高
            sample_weights = np.ones(len(X_new_aligned))
            sample_weights[-len(X_new_aligned)//4:] = 2.0  # 最近25%的数据权重加倍
            
            # 在现有模型基础上继续训练
            old_model.n_estimators += 20  # 增加一些新的树
            old_model.warm_start = True
            
            old_model.fit(X_new_aligned, y_new, sample_weight=sample_weights)
            
            # 评估新模型
            y_pred = old_model.predict(X_new_aligned)
            new_accuracy = accuracy_score(y_new, y_pred)
            
            # 更新模型信息
            model_info.update({
                'accuracy': new_accuracy,
                'last_updated': datetime.now(),
                'incremental_learning_applied': True
            })
            
            print(f"🔄 增量学习完成 {model_key} - 新准确率: {new_accuracy:.4f}")
            
            return model_info
            
        except Exception as e:
            print(f"增量学习失败 {model_key}: {e}，回退到完整训练")
            return self.train_model(X_new, y_new, symbol, timeframe)
    
    def predict_with_confidence(self, X: pd.DataFrame, symbol: str, timeframe: str, 
                              confidence_threshold: float = 0.6) -> Tuple[int, float, bool]:
        """带置信度阈值的预测"""
        model_key = f"{symbol}_{timeframe}"
        
        if model_key not in self.models:
            raise ValueError(f"未找到模型 {model_key}")
        
        model_info = self.models[model_key]
        model = model_info['model']
        
        # 确保特征顺序一致
        available_features = [col for col in model_info['features'] if col in X.columns]
        if not available_features:
            raise ValueError(f"特征不匹配 {model_key}")
            
        X_aligned = X[available_features]
        
        # 检查数据是否足够
        if X_aligned.empty:
            raise ValueError(f"特征数据为空 {model_key}")
            
        prediction = model.predict(X_aligned.iloc[-1:].values.reshape(1, -1))[0]
        probability = model.predict_proba(X_aligned.iloc[-1:].values.reshape(1, -1))[0]
        
        confidence = probability[prediction]
        is_confident = confidence >= confidence_threshold
        
        # 更新预测统计
        if model_key in self.model_metadata:
            self.model_metadata[model_key]['total_predictions'] += 1
            self.model_metadata[model_key]['confidence_distribution'].append(confidence)
            
            # 保持最近1000个置信度记录
            if len(self.model_metadata[model_key]['confidence_distribution']) > 1000:
                self.model_metadata[model_key]['confidence_distribution'] = \
                    self.model_metadata[model_key]['confidence_distribution'][-1000:]
        
        return prediction, confidence, is_confident
    
    def predict(self, X: pd.DataFrame, symbol: str, timeframe: str) -> Tuple[int, float]:
        """向后兼容的预测方法"""
        prediction, confidence, _ = self.predict_with_confidence(X, symbol, timeframe, 0)
        return prediction, confidence
    
    def update_prediction_accuracy(self, symbol: str, timeframe: str, prediction: int, actual: int):
        """更新预测准确率统计"""
        model_key = f"{symbol}_{timeframe}"
        
        if model_key in self.model_metadata:
            is_correct = 1 if prediction == actual else 0
            self.model_metadata[model_key]['correct_predictions'] += is_correct
            
            # 更新准确率历史
            total = self.model_metadata[model_key]['total_predictions']
            correct = self.model_metadata[model_key]['correct_predictions']
            current_accuracy = correct / total if total > 0 else 0
            
            if 'accuracy_tracking' not in self.model_metadata[model_key]:
                self.model_metadata[model_key]['accuracy_tracking'] = []
            
            self.model_metadata[model_key]['accuracy_tracking'].append({
                'timestamp': datetime.now(),
                'accuracy': current_accuracy,
                'prediction': prediction,
                'actual': actual
            })
    
    def get_model_performance(self) -> Dict[str, Any]:
        """获取详细的模型性能统计"""
        performance: Dict[str, Any] = {}
        
        for model_key, metadata in self.model_metadata.items():
            total_pred = metadata.get('total_predictions', 0)
            correct_pred = metadata.get('correct_predictions', 0)
            accuracy = correct_pred / total_pred if total_pred > 0 else 0
            
            # 置信度统计
            confidence_data = metadata.get('confidence_distribution', [])
            avg_confidence = np.mean(confidence_data) if confidence_data else 0
            confidence_std = np.std(confidence_data) if confidence_data else 0
            
            performance[model_key] = {
                'total_predictions': total_pred,
                'correct_predictions': correct_pred,
                'accuracy': accuracy,
                'last_trained': metadata.get('last_trained'),
                'accuracy_history': metadata.get('accuracy_history', []),
                'precision_history': metadata.get('precision_history', []),
                'average_confidence': avg_confidence,
                'confidence_std': confidence_std,
                'recent_confidence': confidence_data[-10:] if len(confidence_data) >= 10 else confidence_data
            }
        
        return performance
    
    def get_feature_importance_analysis(self, symbol: str, timeframe: str, top_n: int = 10) -> Dict[str, Any]:
        """获取特征重要性分析"""
        model_key = f"{symbol}_{timeframe}"
        
        if model_key not in self.feature_importance:
            return {}
        
        importance_data = self.feature_importance[model_key]
        sorted_features = sorted(importance_data.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'top_features': sorted_features[:top_n],
            'feature_count': len(sorted_features),
            'importance_summary': {
                'max_importance': max(importance_data.values()) if importance_data else 0,
                'min_importance': min(importance_data.values()) if importance_data else 0,
                'avg_importance': np.mean(list(importance_data.values())) if importance_data else 0
            }
        }
    
    def get_model_health_report(self) -> Dict[str, Any]:
        """生成模型健康报告"""
        report: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat(),  # 转换为字符串
            'total_models': len(self.models),
            'model_details': {},
            'overall_health': '良好',
            'issues': []
        }
        
        for model_key, metadata in self.model_metadata.items():
            total_pred = metadata.get('total_predictions', 0)
            accuracy = metadata.get('accuracy_tracking', [{}])[-1].get('accuracy', 0) if metadata.get('accuracy_tracking') else 0
            
            # 评估模型健康状态
            health_status = '良好'
            issues = []
            
            if total_pred > 0 and accuracy < 0.5:
                health_status = '需关注'
                issues.append('准确率低于50%')
            
            if metadata.get('last_trained'):
                time_since_training = datetime.now() - metadata['last_trained']
                if time_since_training > timedelta(days=7):
                    health_status = '需更新'
                    issues.append('超过7天未训练')
            
            report['model_details'][model_key] = {
                'health_status': health_status,
                'accuracy': accuracy,
                'total_predictions': total_pred,
                'last_trained': metadata['last_trained'].isoformat() if metadata.get('last_trained') else None,
                'issues': issues
            }
            
            if health_status != '良好':
                report['overall_health'] = '需关注'
                report['issues'].extend([f"{model_key}: {issue}" for issue in issues])
        
        return report
    
    def save_models(self, directory: str = 'trained_models'):
        """保存训练好的模型和所有元数据"""
        if not os.path.exists(directory):
            os.makedirs(directory)
            
        saved_count = 0
        for model_key, model_info in self.models.items():
            try:
                # 保存模型
                model_filename = os.path.join(directory, f"{model_key}_model.joblib")
                joblib.dump(model_info, model_filename)
                saved_count += 1
            except Exception as e:
                print(f"保存模型失败 {model_key}: {e}")
        
        # 保存元数据
        try:
            # 转换datetime对象为字符串以便序列化
            serializable_metadata = {}
            for key, value in self.model_metadata.items():
                serializable_value = value.copy()
                if 'last_trained' in serializable_value and serializable_value['last_trained']:
                    serializable_value['last_trained'] = serializable_value['last_trained'].isoformat()
                serializable_metadata[key] = serializable_value
            
            metadata_filename = os.path.join(directory, 'model_metadata.joblib')
            joblib.dump(serializable_metadata, metadata_filename)
            
            training_history_filename = os.path.join(directory, 'training_history.joblib')
            joblib.dump(self.training_history, training_history_filename)
            
            feature_importance_filename = os.path.join(directory, 'feature_importance.joblib')
            joblib.dump(self.feature_importance, feature_importance_filename)
            
        except Exception as e:
            print(f"保存元数据失败: {e}")
        
        print(f"💾 保存了 {saved_count} 个模型到 {directory}")
    
    def load_models(self, directory: str = 'trained_models') -> bool:
        """加载已训练的模型和所有元数据"""
        if not os.path.exists(directory):
            print(f"目录不存在 {directory}")
            return False
            
        try:
            loaded_count = 0
            for filename in os.listdir(directory):
                if filename.endswith('_model.joblib'):
                    model_path = os.path.join(directory, filename)
                    model_info = joblib.load(model_path)
                    model_key = filename.replace('_model.joblib', '')
                    self.models[model_key] = model_info
                    loaded_count += 1
            
            # 加载所有元数据
            metadata_path = os.path.join(directory, 'model_metadata.joblib')
            if os.path.exists(metadata_path):
                loaded_metadata = joblib.load(metadata_path)
                # 转换字符串回datetime对象
                for key, value in loaded_metadata.items():
                    if 'last_trained' in value and value['last_trained']:
                        value['last_trained'] = datetime.fromisoformat(value['last_trained'])
                self.model_metadata = loaded_metadata
            
            training_history_path = os.path.join(directory, 'training_history.joblib')
            if os.path.exists(training_history_path):
                self.training_history = joblib.load(training_history_path)
            
            feature_importance_path = os.path.join(directory, 'feature_importance.joblib')
            if os.path.exists(feature_importance_path):
                self.feature_importance = joblib.load(feature_importance_path)
            
            print(f"🔍 从 {directory} 加载了 {loaded_count} 个模型和完整元数据")
            return loaded_count > 0
            
        except Exception as e:
            print(f"加载模型错误: {e}")
            return False
"""
LightGBM 负荷预测模型
"""
import numpy as np
import lightgbm as lgb
from sklearn.preprocessing import StandardScaler


class LightGBMPredictor:
    """LightGBM 时序预测器"""

    def __init__(self, output_horizon: int = 24):
        self.output_horizon = output_horizon
        self.models = []  # 每个预测小时一个模型
        self.scaler = StandardScaler()

    def _build_features(self, data: np.ndarray) -> np.ndarray:
        """
        构建特征
        data: (n_samples, features) - 包含时间编码的时序数据
        返回: (n_samples, n_features_engineered)
        """
        features = []

        # 基础特征
        features.append(data)

        # 统计特征 (滑动窗口)
        if len(data) >= 24:
            rolling_mean_6h = np.convolve(data[:, 0], np.ones(6) / 6, mode='same')
            rolling_mean_24h = np.convolve(data[:, 0], np.ones(24) / 24, mode='same')
            rolling_std_6h = np.array([np.std(data[max(0, i-6):i+1, 0]) for i in range(len(data))])

            features.append(rolling_mean_6h.reshape(-1, 1))
            features.append(rolling_mean_24h.reshape(-1, 1))
            features.append(rolling_std_6h.reshape(-1, 1))

        return np.hstack(features)

    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        训练模型
        X: (n_samples, seq_len, features) - 序列输入
        y: (n_samples, output_horizon) - 目标输出
        """
        n_samples, seq_len, n_features = X.shape

        # 展平序列 → (n_samples * seq_len, features)
        X_flat = X.reshape(-1, n_features)

        # 特征工程
        X_feat = self._build_features(X_flat)

        # 标准化
        X_scaled = self.scaler.fit_transform(X_feat)

        # 为每个预测小时训练独立模型
        self.models = []
        for h in range(self.output_horizon):
            # 使用序列最后一个时间步的特征
            last_step_features = X_scaled.reshape(n_samples, seq_len, -1)[:, -1, :]

            model = lgb.LGBMRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.05,
                num_leaves=31,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                verbose=-1,
            )
            model.fit(last_step_features, y[:, h])
            self.models.append(model)

        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        预测
        X: (seq_len, features) - 单个序列
        返回: (output_horizon,) - 24小时预测
        """
        X_flat = X.reshape(-1, X.shape[-1])
        X_feat = self._build_features(X_flat)
        X_scaled = self.scaler.transform(X_feat)

        # 取最后一个时间步
        last_step = X_scaled[-1:]

        predictions = []
        for h in range(self.output_horizon):
            pred = self.models[h].predict(last_step)
            predictions.append(pred[0])

        return np.array(predictions)


def build_lgbm_model(output_horizon: int = 24) -> LightGBMPredictor:
    """工厂函数"""
    return LightGBMPredictor(output_horizon=output_horizon)

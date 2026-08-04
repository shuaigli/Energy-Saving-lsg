"""
预测服务入口 - 数据加载、特征工程、模型调度
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from app.config import settings
from app.common.logger import setup_logger
from app.common.db import db
from app.predictor.inference import inference_engine

logger = setup_logger(__name__)


class PredictionService:
    """预测服务"""

    def __init__(self):
        self.engine = inference_engine
        self._load_models()

    def _load_models(self):
        """加载模型"""
        try:
            self.engine.load_models()
            logger.info("预测模型加载完成")
        except Exception as e:
            logger.warning("模型加载失败，将使用模拟预测", error=str(e))

    def predict_24h(self, device_ids: Optional[List[str]] = None) -> Dict:
        """
        预测未来24小时用电/用水
        """
        if device_ids is None:
            device_ids = ["ice_maker_01", "ac_01", "ac_02", "lighting_01", "boiler_01"]

        predictions = {}

        if not self.engine.is_ready():
            # 模型未就绪，返回模拟预测
            return self._generate_mock_prediction()

        for device_id in device_ids:
            # 获取历史数据
            hist = db.get_device_power_history(
                device_id, hours=settings.prediction.input_window_hours
            )

            if hist.empty:
                logger.warning(f"设备 {device_id} 无历史数据，使用模拟预测")
                predictions[device_id] = self._mock_device_prediction(device_id)
                continue

            # 准备输入特征
            features = self._prepare_features(hist)
            result = self.engine.predict(features)
            predictions[device_id] = result

        # 汇总总预测
        total_pred = np.zeros(24)
        for pred in predictions.values():
            if "predictions" in pred:
                total_pred += np.array(pred["predictions"])

        return {
            "device_predictions": predictions,
            "total_power_prediction": total_pred.tolist(),
            "timestamp": datetime.utcnow().isoformat(),
            "prediction_horizon_hours": 24,
            "model_ready": self.engine.is_ready(),
        }

    def _prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """特征工程"""
        # 提取功率列
        power_cols = [c for c in df.columns if c.startswith("power_") or c == "watts"]
        if not power_cols:
            power_cols = [c for c in df.columns if c not in ("timestamp", "_time", "_start", "_stop", "_measurement", "result", "table")]

        # 基础特征
        features = df[power_cols].values.astype(np.float32) if power_cols else np.zeros((len(df), 1))

        # 填充NaN
        features = np.nan_to_num(features, 0)

        # 时间特征
        if "timestamp" in df.columns or "_time" in df.columns:
            time_col = "timestamp" if "timestamp" in df.columns else "_time"
            hours = pd.to_datetime(df[time_col]).dt.hour.values
            hour_sin = np.sin(2 * np.pi * hours / 24)
            hour_cos = np.cos(2 * np.pi * hours / 24)
            features = np.column_stack([features, hour_sin, hour_cos])

        return features

    def _generate_mock_prediction(self) -> Dict:
        """生成模拟预测 (模型未就绪时)"""
        now = datetime.utcnow()
        hours = [(now + timedelta(hours=i)).hour for i in range(24)]

        # 模拟日间用电曲线
        base_power = 3000  # 基础功率
        predictions = []
        for h in hours:
            if 7 <= h < 23:
                # 营业时间: 峰谷分布
                if 10 <= h < 14 or 17 <= h < 20:
                    p = base_power * 1.3  # 高峰
                else:
                    p = base_power * 0.8  # 平峰
            else:
                p = base_power * 0.2  # 非营业
            predictions.append(p + np.random.normal(0, 100))

        return {
            "device_predictions": {},
            "total_power_prediction": predictions,
            "timestamp": now.isoformat(),
            "prediction_horizon_hours": 24,
            "model_ready": False,
            "note": "使用模拟预测 (模型未训练)",
        }

    def _mock_device_prediction(self, device_id: str) -> Dict:
        """单个设备模拟预测"""
        base = {
            "ice_maker_01": 900,
            "ac_01": 2100,
            "ac_02": 1500,
            "lighting_01": 280,
            "boiler_01": 900,
        }.get(device_id, 500)

        preds = [base * (0.7 + 0.3 * np.sin(np.pi * (h - 6) / 12)) for h in range(24)]
        return {
            "predictions": preds,
            "inference_time_ms": 0,
            "ensemble_weight": {"lstm": 0.6, "lgbm": 0.4},
            "note": "模拟预测",
        }


# 全局实例
prediction_service = PredictionService()

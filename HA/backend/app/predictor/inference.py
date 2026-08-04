"""
推理引擎 - 统一推理接口 (ONNX LSTM + Pickle LightGBM)
"""
import pickle
import time
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
import onnxruntime as ort

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class ONNXInferenceEngine:
    """混合推理引擎: ONNX(LSTM) + Pickle(LightGBM)"""

    def __init__(self):
        self.lstm_session: Optional[ort.InferenceSession] = None
        self.lgbm_model = None  # LightGBMPredictor (pickle)
        self.lstm_weight = settings.prediction.lstm_weight
        self.lgbm_weight = settings.prediction.lgbm_weight
        self.input_scaler_mean: Optional[np.ndarray] = None
        self.input_scaler_std: Optional[np.ndarray] = None
        self.output_scaler_mean: Optional[np.ndarray] = None
        self.output_scaler_std: Optional[np.ndarray] = None

    def load_models(self, model_dir: Optional[str] = None):
        """加载模型"""
        if model_dir is None:
            model_dir = settings.prediction.model_dir
        model_path = Path(model_dir)

        lstm_path = model_path / "lstm_model.onnx"
        lgbm_path = model_path / "lgbm_model.pkl"

        if lstm_path.exists():
            self.lstm_session = ort.InferenceSession(
                str(lstm_path),
                providers=["CPUExecutionProvider"],
            )
            logger.info("LSTM模型已加载", path=str(lstm_path))

        if lgbm_path.exists():
            with open(lgbm_path, "rb") as f:
                self.lgbm_model = pickle.load(f)
            logger.info("LightGBM模型已加载", path=str(lgbm_path))

        # 加载标准化参数
        scaler_path = model_path / "scaler_params.npz"
        if scaler_path.exists():
            params = np.load(scaler_path)
            self.input_scaler_mean = params["input_mean"]
            self.input_scaler_std = params["input_std"]
            self.output_scaler_mean = params["output_mean"]
            self.output_scaler_std = params["output_std"]

    def _normalize_input(self, x: np.ndarray) -> np.ndarray:
        """输入标准化"""
        if self.input_scaler_mean is not None:
            return (x - self.input_scaler_mean) / (self.input_scaler_std + 1e-8)
        return x

    def _denormalize_output(self, y: np.ndarray) -> np.ndarray:
        """输出反标准化"""
        if self.output_scaler_mean is not None:
            return y * (self.output_scaler_std + 1e-8) + self.output_scaler_mean
        return y

    def predict(self, x: np.ndarray) -> Dict:
        """
        统一推理接口
        Args:
            x: (seq_len, features) - 标准化后的输入序列
        Returns:
            {
                "predictions": np.ndarray (24,),  # 24小时预测
                "lstm_pred": np.ndarray (24,),
                "lgbm_pred": np.ndarray (24,),
                "inference_time_ms": float,
                "ensemble_weight": {"lstm": float, "lgbm": float},
            }
        """
        start_time = time.time()

        x_norm = self._normalize_input(x)
        x_batch = x_norm[np.newaxis, ...].astype(np.float32)  # (1, seq_len, features)

        lstm_pred = None
        lgbm_pred = None

        # LSTM推理
        if self.lstm_session is not None:
            lstm_input = {self.lstm_session.get_inputs()[0].name: x_batch}
            lstm_pred = self.lstm_session.run(None, lstm_input)[0].squeeze()

        # LightGBM推理 (pickle模型，直接用predict方法)
        if self.lgbm_model is not None:
            lgbm_pred = self.lgbm_model.predict(x)

        # 加权集成
        if lstm_pred is not None and lgbm_pred is not None:
            predictions = (
                self.lstm_weight * lstm_pred + self.lgbm_weight * lgbm_pred
            )
        elif lstm_pred is not None:
            predictions = lstm_pred
        elif lgbm_pred is not None:
            predictions = lgbm_pred
        else:
            raise RuntimeError("无可用模型")

        # 反标准化
        predictions = self._denormalize_output(predictions)

        inference_time = (time.time() - start_time) * 1000

        return {
            "predictions": predictions.tolist(),
            "lstm_pred": lstm_pred.tolist() if lstm_pred is not None else None,
            "lgbm_pred": lgbm_pred.tolist() if lgbm_pred is not None else None,
            "inference_time_ms": round(inference_time, 2),
            "ensemble_weight": {
                "lstm": self.lstm_weight,
                "lgbm": self.lgbm_weight,
            },
        }

    def is_ready(self) -> bool:
        """检查模型是否就绪"""
        return self.lstm_session is not None or self.lgbm_model is not None


# 全局实例
inference_engine = ONNXInferenceEngine()

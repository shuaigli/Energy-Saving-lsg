"""
模型训练脚本
"""
import json
import pickle
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler

from app.config import settings
from app.common.logger import setup_logger
from app.predictor.lstm_model import LSTMAttentionModel, build_lstm_model
from app.predictor.lgbm_model import build_lgbm_model

logger = setup_logger(__name__)


def prepare_training_data(
    df: pd.DataFrame,
    input_window: int = 168,
    output_horizon: int = 24,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    准备训练数据
    df: 包含 timestamp, power_*, water_*, temperature, humidity, customer_flow
    返回: X (n, input_window, features), y (n, output_horizon)
    """
    # 特征列
    power_cols = [c for c in df.columns if c.startswith("power_")]
    water_cols = [c for c in df.columns if c.startswith("water_")]
    env_cols = ["temperature", "humidity", "customer_flow"]
    env_cols = [c for c in env_cols if c in df.columns]

    feature_cols = power_cols + water_cols + env_cols
    data = df[feature_cols].values.astype(np.float32)

    # 标准化
    scaler = StandardScaler()
    data_scaled = scaler.fit_transform(data)

    # 构建滑动窗口
    X, y = [], []
    for i in range(input_window, len(data_scaled) - output_horizon):
        X.append(data_scaled[i - input_window : i])
        y.append(data_scaled[i : i + output_horizon, 0])  # 预测第一个设备(总功率)

    X = np.array(X)
    y = np.array(y)

    return X, y, scaler, feature_cols


def train_models(
    data_dir: str = "data/mock",
    model_dir: str = "data/models",
    epochs: int = 50,
    batch_size: int = 32,
):
    """完整训练流程"""
    logger.info("开始模型训练...")

    # 加载数据
    data_path = Path(data_dir) / "mock_data_hourly.csv"
    if not data_path.exists():
        # 尝试parquet
        data_path = Path(data_dir) / "mock_data_1min.parquet"
        if data_path.exists():
            df = pd.read_parquet(data_path)
            # 重采样到小时
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.set_index("timestamp").resample("1h").mean().reset_index()
        else:
            raise FileNotFoundError(f"数据文件不存在: {data_dir}")
    else:
        df = pd.read_csv(data_path)

    logger.info(f"数据加载完成: {len(df)} 行")

    # 准备训练数据
    X, y, scaler, feature_cols = prepare_training_data(
        df,
        input_window=settings.prediction.input_window_hours,
        output_horizon=settings.prediction.output_horizon_hours,
    )

    n_train = int(len(X) * 0.8)
    X_train, X_val = X[:n_train], X[n_train:]
    y_train, y_val = y[:n_train], y[n_train:]

    logger.info(f"训练集: {len(X_train)}, 验证集: {len(X_val)}")

    # 训练LSTM
    lstm_model = build_lstm_model(
        input_size=X.shape[2],
        hidden_size=128,
        num_layers=2,
        output_horizon=settings.prediction.output_horizon_hours,
    )

    optimizer = torch.optim.Adam(lstm_model.parameters(), lr=0.001)
    criterion = nn.MSELoss()

    X_train_t = torch.FloatTensor(X_train)
    y_train_t = torch.FloatTensor(y_train)
    X_val_t = torch.FloatTensor(X_val)
    y_val_t = torch.FloatTensor(y_val)

    best_val_loss = float("inf")
    for epoch in range(epochs):
        lstm_model.train()
        optimizer.zero_grad()

        # Mini-batch
        indices = np.random.choice(len(X_train_t), batch_size, replace=False)
        batch_X = X_train_t[indices]
        batch_y = y_train_t[indices]

        pred = lstm_model(batch_X)
        loss = criterion(pred, batch_y)
        loss.backward()
        optimizer.step()

        # 验证
        if (epoch + 1) % 10 == 0:
            lstm_model.eval()
            with torch.no_grad():
                val_pred = lstm_model(X_val_t)
                val_loss = criterion(val_pred, y_val_t)

                # 计算MAPE
                mape = torch.mean(
                    torch.abs((y_val_t - val_pred) / (y_val_t + 1e-8))
                ).item() * 100

                logger.info(
                    f"Epoch {epoch+1}/{epochs}",
                    train_loss=f"{loss.item():.4f}",
                    val_loss=f"{val_loss.item():.4f}",
                    mape=f"{mape:.2f}%",
                )

                if val_loss < best_val_loss:
                    best_val_loss = val_loss

    logger.info(f"LSTM训练完成, 最佳验证损失: {best_val_loss:.4f}")

    # 训练LightGBM
    logger.info("开始训练LightGBM...")
    lgbm_model = build_lgbm_model(
        output_horizon=settings.prediction.output_horizon_hours
    )
    lgbm_model.fit(X_train, y_train)

    # 评估
    lgbm_pred = np.array([lgbm_model.predict(x) for x in X_val])
    lgbm_mape = np.mean(np.abs((y_val - lgbm_pred) / (y_val + 1e-8))) * 100
    logger.info(f"LightGBM MAPE: {lgbm_mape:.2f}%")

    # 保存模型
    model_path = Path(model_dir)
    model_path.mkdir(parents=True, exist_ok=True)

    # 保存LSTM (导出ONNX)
    lstm_model.eval()
    dummy_input = torch.randn(1, X.shape[1], X.shape[2])
    torch.onnx.export(
        lstm_model,
        dummy_input,
        model_path / "lstm_model.onnx",
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
        opset_version=18,
        dynamo=False,  # 避免 dynamo 兼容性问题
    )
    logger.info(f"LSTM模型已导出: {model_path / 'lstm_model.onnx'}")

    # 保存LightGBM (pickle序列化，因为多模型结构不便导出ONNX)
    with open(model_path / "lgbm_model.pkl", "wb") as f:
        pickle.dump(lgbm_model, f)
    logger.info(f"LightGBM模型已保存: {model_path / 'lgbm_model.pkl'}")

    # 保存标准化参数（包含output的scaler，用y的实际统计量）
    output_mean = y.mean(axis=0) if len(y.shape) > 1 else np.array([y.mean()])
    output_std = y.std(axis=0) if len(y.shape) > 1 else np.array([y.std()])
    np.savez(
        model_path / "scaler_params.npz",
        input_mean=scaler.mean_,
        input_std=scaler.scale_,
        output_mean=output_mean,
        output_std=np.clip(output_std, 1e-8, None),  # 避免零方差
    )

    # 保存元数据
    metadata = {
        "input_features": feature_cols,
        "input_window": settings.prediction.input_window_hours,
        "output_horizon": settings.prediction.output_horizon_hours,
        "lstm_weight": settings.prediction.lstm_weight,
        "lgbm_weight": settings.prediction.lgbm_weight,
    }
    with open(model_path / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    logger.info("模型训练完成!")
    return lstm_model, lgbm_model

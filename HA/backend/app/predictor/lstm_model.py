"""
LSTM + Attention 电力负荷预测模型
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class AttentionLayer(nn.Module):
    """时序注意力机制"""

    def __init__(self, hidden_size: int):
        super().__init__()
        self.attention = nn.Linear(hidden_size, 1)

    def forward(self, lstm_outputs: torch.Tensor) -> torch.Tensor:
        """
        Args:
            lstm_outputs: (batch, seq_len, hidden_size)
        Returns:
            context: (batch, hidden_size)
        """
        # 计算注意力分数
        attn_scores = self.attention(lstm_outputs).squeeze(-1)  # (batch, seq_len)
        attn_weights = F.softmax(attn_scores, dim=-1)  # (batch, seq_len)

        # 加权求和
        context = torch.sum(
            lstm_outputs * attn_weights.unsqueeze(-1), dim=1
        )  # (batch, hidden_size)
        return context


class LSTMAttentionModel(nn.Module):
    """LSTM + Attention 负荷预测模型"""

    def __init__(
        self,
        input_size: int = 8,        # 特征数
        hidden_size: int = 128,
        num_layers: int = 2,
        output_horizon: int = 24,   # 预测24小时
        dropout: float = 0.2,
    ):
        super().__init__()
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.output_horizon = output_horizon

        # LSTM层
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0,
        )

        # 注意力层
        self.attention = AttentionLayer(hidden_size)

        # 输出层
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size // 2, output_horizon),
        )

        # 初始化权重
        self._init_weights()

    def _init_weights(self):
        for name, param in self.named_parameters():
            if "weight" in name and param.dim() > 1:
                nn.init.xavier_uniform_(param)
            elif "bias" in name:
                nn.init.zeros_(param)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (batch, seq_len, input_size) - 输入序列
        Returns:
            y: (batch, output_horizon) - 24小时预测
        """
        # LSTM
        lstm_out, _ = self.lstm(x)  # (batch, seq_len, hidden)

        # Attention
        context = self.attention(lstm_out)  # (batch, hidden)

        # 全连接输出
        y = self.fc(context)  # (batch, output_horizon)

        return y

    def predict(self, x: np.ndarray) -> np.ndarray:
        """推理接口"""
        self.eval()
        with torch.no_grad():
            x_tensor = torch.FloatTensor(x).unsqueeze(0)  # (1, seq_len, features)
            y_tensor = self.forward(x_tensor)
            return y_tensor.squeeze(0).numpy()


def build_lstm_model(
    input_size: int = 8,
    hidden_size: int = 128,
    num_layers: int = 2,
    output_horizon: int = 24,
    dropout: float = 0.2,
) -> LSTMAttentionModel:
    """工厂函数"""
    return LSTMAttentionModel(
        input_size=input_size,
        hidden_size=hidden_size,
        num_layers=num_layers,
        output_horizon=output_horizon,
        dropout=dropout,
    )

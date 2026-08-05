"""
API 请求/响应数据模型
"""
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """预测请求"""
    device_ids: Optional[List[str]] = None
    hours: int = Field(default=24, ge=1, le=168)


class PredictionResponse(BaseModel):
    """预测响应"""
    device_predictions: Dict[str, Dict]
    total_power_prediction: List[float]
    timestamp: str
    prediction_horizon_hours: int
    model_ready: bool


class OptimizationRequest(BaseModel):
    """优化请求"""
    strategy: str = Field(default="balanced", pattern="^(extreme_saving|balanced|comfort_first)$")


class OptimizationResponse(BaseModel):
    """优化响应"""
    status: str
    strategy: str
    strategy_name: str
    schedule: Dict[str, Dict]
    savings: Dict
    solve_time_seconds: float
    generated_at: str


class StrategyInfo(BaseModel):
    """策略信息"""
    name: str
    targets: Dict[str, float]
    description: str


class DeviceCommand(BaseModel):
    """设备控制指令"""
    device_id: str
    action: str
    params: Optional[Dict] = Field(default_factory=dict)


class AlertInfo(BaseModel):
    """告警信息"""
    id: str
    type: str
    severity: str
    message: str
    device_id: Optional[str] = None
    timestamp: str
    acknowledged: bool = False


class ReportRequest(BaseModel):
    """报告请求"""
    report_type: str = Field(default="daily", pattern="^(daily|weekly|monthly)$")
    date: Optional[str] = None


class AnomalyInfo(BaseModel):
    """异常信息"""
    device_id: str
    type: str  # spike, drop, leak
    value: float
    threshold: float
    timestamp: str
    severity: str


class LoginRequest(BaseModel):
    """登录请求"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """登录响应"""
    token: str
    username: str
    expires_in: int
    token_type: str = "Bearer"

"""
数据采集模块 - 数据模型
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class DeviceType(str, Enum):
    POWER = "power"
    WATER = "water"
    SENSOR = "sensor"


class PowerReading(BaseModel):
    """功率读数"""
    device_id: str
    store_id: str = "store_001"
    watts: float
    voltage: float = 220.0
    current: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class WaterReading(BaseModel):
    """水量读数"""
    device_id: str
    store_id: str = "store_001"
    liters: float
    flow_rate: float = 0.0  # L/min
    total_liters: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class EnvironmentReading(BaseModel):
    """环境读数"""
    device_id: str
    store_id: str = "store_001"
    temperature: float  # °C
    humidity: float     # %
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DeviceCommand(BaseModel):
    """设备控制指令"""
    device_id: str
    action: str  # turn_on, turn_off, set_temperature, set_valve
    params: dict = Field(default_factory=dict)
    priority: int = 0  # 0=normal, 1=high, 2=emergency
    timestamp: datetime = Field(default_factory=datetime.utcnow)

"""
Pydantic Settings 配置管理
支持 YAML + 环境变量双源配置
"""
import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """应用配置"""
    name: str = "智慧小店AI省电省水系统"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"


class InfluxDBSettings(BaseSettings):
    """InfluxDB配置"""
    url: str = "http://localhost:8086"
    token: str = "dev-token-123"
    org: str = "smartshop"
    bucket: str = "energy_data"
    batch_size: int = 500
    flush_interval_seconds: int = 10
    retention_days: int = 90


class MQTTSettings(BaseSettings):
    """MQTT配置"""
    model_config = {"extra": "allow"}
    host: str = "localhost"
    port: int = 1883
    client_id: str = "smartshop-energy-controller"
    keepalive: int = 60
    qos_telemetry: int = 0
    qos_command: int = 2
    topics: dict = {}


class RedisSettings(BaseSettings):
    """Redis配置"""
    url: str = "redis://localhost:6379/0"
    strategy_cache_ttl: int = 86400
    device_state_ttl: int = 300


class HASettings(BaseSettings):
    """HomeAssistant配置"""
    base_url: str = "http://localhost:8123"
    access_token: str = ""
    retry_count: int = 3
    retry_backoff_base: int = 2
    timeout_seconds: int = 30


class ElectricityPrice(BaseSettings):
    """电价配置"""
    peak: float = 1.20
    flat: float = 0.75
    valley: float = 0.35


class WaterPrice(BaseSettings):
    """水价配置"""
    commercial: float = 5.80
    sewage: float = 1.40


class PredictionSettings(BaseSettings):
    """预测模型配置"""
    model_config = {"extra": "allow"}
    model_dir: str = "data/models"
    input_window_hours: int = 168
    output_horizon_hours: int = 24
    lstm_weight: float = 0.6
    lgbm_weight: float = 0.4
    mape_threshold: float = 0.08
    inference_timeout: int = 5


class OptimizationSettings(BaseSettings):
    """优化求解配置"""
    solver_timeout: int = 30
    solver: str = "HIGH"
    warm_start: bool = True
    fallback: str = "greedy"


class AnomalySettings(BaseSettings):
    """异常检测配置"""
    sigma_threshold: float = 3.0
    min_flow_rate: float = 0.05
    leak_flow_threshold: float = 0.5
    leak_duration_minutes: int = 10
    alert_cooldown_minutes: int = 30
    escalation_threshold: int = 3


class AlertsSettings(BaseSettings):
    """告警通知配置"""
    webhook_enabled: bool = False
    wecom_webhook: str = ""
    dingtalk_webhook: str = ""


class ReportsSettings(BaseSettings):
    """报告配置"""
    output_dir: str = "data/reports"
    baseline_days: int = 14


class SchedulerSettings(BaseSettings):
    """调度器配置"""
    daily_trigger_cron: str = "0 2 * * *"
    timezone: str = "Asia/Shanghai"


class Equivalents(BaseSettings):
    """等值换算"""
    milk_tea_price: float = 15.0
    carbon_per_kwh: float = 0.785


class AuthSettings(BaseSettings):
    """登录认证配置"""
    model_config = {"extra": "allow"}
    username: str = "admin"
    password: str = "Abcd@1234"
    token_ttl_hours: int = 24


class Settings:
    """全局配置聚合 (非Pydantic, 使用普通类避免字段限制)"""

    def __init__(self):
        self._load_yaml()

    def _load_yaml(self):
        """从YAML加载配置，环境变量可覆盖"""
        config_path = os.environ.get(
            "CONFIG_PATH", "config/settings.yaml"
        )
        if Path(config_path).exists():
            with open(config_path, "r", encoding="utf-8") as f:
                yaml_config = yaml.safe_load(f) or {}

            # 解析各配置段
            self.app = AppSettings(**(yaml_config.get("app") or {}))
            self.influxdb = InfluxDBSettings(**(yaml_config.get("influxdb") or {}))
            self.mqtt = MQTTSettings(**(yaml_config.get("mqtt") or {}))
            self.redis = RedisSettings(**(yaml_config.get("redis") or {}))
            self.ha = HASettings(**(yaml_config.get("home_assistant") or {}))
            self.electricity = ElectricityPrice(**(yaml_config.get("electricity_price") or {}))
            self.water = WaterPrice(**(yaml_config.get("water_price") or {}))
            self.water_price = self.water  # 别名，兼容 reporter 等引用
            self.prediction = PredictionSettings(**(yaml_config.get("prediction") or {}))
            self.optimization = OptimizationSettings(**(yaml_config.get("optimization") or {}))
            self.anomaly = AnomalySettings(**(yaml_config.get("anomaly") or {}))
            self.alerts = AlertsSettings(**(yaml_config.get("alerts") or {}))
            self.reports = ReportsSettings(**(yaml_config.get("reports") or {}))
            self.scheduler = SchedulerSettings(**(yaml_config.get("scheduler") or {}))
            self.equivalents = Equivalents(**(yaml_config.get("equivalents") or {}))
            self.auth = AuthSettings(**(yaml_config.get("auth") or {}))

            # 控制模式
            self.control_mode = yaml_config.get("control_mode", "simulate")
        else:
            # 默认值
            self.app = AppSettings()
            self.influxdb = InfluxDBSettings()
            self.mqtt = MQTTSettings()
            self.redis = RedisSettings()
            self.ha = HASettings()
            self.electricity = ElectricityPrice()
            self.water = WaterPrice()
            self.water_price = self.water
            self.prediction = PredictionSettings()
            self.optimization = OptimizationSettings()
            self.anomaly = AnomalySettings()
            self.alerts = AlertsSettings()
            self.reports = ReportsSettings()
            self.scheduler = SchedulerSettings()
            self.equivalents = Equivalents()
            self.auth = AuthSettings()
            self.control_mode = "simulate"


# 全局单例
settings = Settings()

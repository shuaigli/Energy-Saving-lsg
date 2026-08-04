"""
数据采集服务 - MQTT订阅、数据清洗、批量写入InfluxDB
"""
import time
import threading
from collections import deque
from datetime import datetime
from typing import Dict, List

from app.config import settings
from app.common.logger import setup_logger
from app.common.mqtt import mqtt_client
from app.common.db import db
from app.collector.adapters import DeviceAdapterRegistry

logger = setup_logger(__name__)


class DataCollector:
    """数据采集调度器"""

    def __init__(self):
        self._buffer: deque = deque()
        self._lock = threading.Lock()
        self._flush_thread: threading.Thread = None
        self._running = False
        self.batch_size = settings.influxdb.batch_size
        self.flush_interval = settings.influxdb.flush_interval_seconds
        self.registry = DeviceAdapterRegistry()

    def start(self):
        """启动采集服务"""
        self._running = True

        # 订阅设备遥测主题
        mqtt_client.subscribe(
            settings.mqtt.topics["power"],
            self._handle_power_data,
            qos=settings.mqtt.qos_telemetry,
        )
        mqtt_client.subscribe(
            settings.mqtt.topics["water"],
            self._handle_water_data,
            qos=settings.mqtt.qos_telemetry,
        )
        mqtt_client.subscribe(
            settings.mqtt.topics["temperature"],
            self._handle_environment_data,
            qos=settings.mqtt.qos_telemetry,
        )

        # 启动批量写入线程
        self._flush_thread = threading.Thread(target=self._flush_loop, daemon=True)
        self._flush_thread.start()

        logger.info("数据采集服务已启动")

    def _handle_power_data(self, topic: str, payload: dict):
        """处理功率数据"""
        device_id = self._extract_device_id(topic)
        data = {
            "measurement": "power",
            "device_id": device_id,
            "store_id": payload.get("store_id", "store_001"),
            "fields": {
                "watts": self._safe_float(payload.get("power") or payload.get("watts", 0)),
                "voltage": self._safe_float(payload.get("voltage", 220)),
                "current": self._safe_float(payload.get("current", 0)),
            },
            "timestamp": datetime.utcnow(),
        }
        self._buffer_put(data)

    def _handle_water_data(self, topic: str, payload: dict):
        """处理水量数据"""
        device_id = self._extract_device_id(topic)
        data = {
            "measurement": "water",
            "device_id": device_id,
            "store_id": payload.get("store_id", "store_001"),
            "fields": {
                "liters": self._safe_float(payload.get("flow") or payload.get("liters", 0)),
                "flow_rate": self._safe_float(payload.get("flow_rate", 0)),
                "total_liters": self._safe_float(payload.get("total", 0)),
            },
            "timestamp": datetime.utcnow(),
        }
        self._buffer_put(data)

    def _handle_environment_data(self, topic: str, payload: dict):
        """处理环境数据"""
        device_id = self._extract_device_id(topic)
        data = {
            "measurement": "environment",
            "device_id": device_id,
            "store_id": payload.get("store_id", "store_001"),
            "fields": {
                "temperature": self._safe_float(payload.get("temperature", 25)),
                "humidity": self._safe_float(payload.get("humidity", 60)),
            },
            "timestamp": datetime.utcnow(),
        }
        self._buffer_put(data)

    def _buffer_put(self, data: dict):
        """写入缓冲区"""
        with self._lock:
            self._buffer.append(data)

    def _flush_loop(self):
        """批量写入循环"""
        while self._running:
            time.sleep(self.flush_interval)
            self._flush()

    def _flush(self):
        """批量写入InfluxDB"""
        with self._lock:
            if not self._buffer:
                return
            batch = list(self._buffer)
            self._buffer.clear()

        try:
            db.write_batch(batch)
            logger.debug("批量写入完成", count=len(batch))
        except Exception as e:
            logger.error("批量写入失败", error=str(e), count=len(batch))
            # 失败数据放回缓冲区（简化版，生产需考虑缓冲区上限）
            with self._lock:
                self._buffer.extendleft(reversed(batch))

    def stop(self):
        """停止采集"""
        self._running = False
        if self._flush_thread:
            self._flush_thread.join(timeout=10)
        self._flush()  # 最后刷新
        logger.info("数据采集服务已停止")

    @staticmethod
    def _extract_device_id(topic: str) -> str:
        """从MQTT主题提取设备ID: smartshop/{device_id}/power"""
        parts = topic.split("/")
        return parts[1] if len(parts) > 1 else "unknown"

    @staticmethod
    def _safe_float(value, default=0.0) -> float:
        """安全转换为浮点数"""
        try:
            return float(value)
        except (TypeError, ValueError):
            return default


# 全局实例
collector = DataCollector()

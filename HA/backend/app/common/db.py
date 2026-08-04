"""
InfluxDB 时序数据库连接与操作
"""
from datetime import datetime
from typing import List, Dict, Optional

import pandas as pd
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class InfluxDBManager:
    """InfluxDB 2.x 管理器"""

    def __init__(self):
        self.client = InfluxDBClient(
            url=settings.influxdb.url,
            token=settings.influxdb.token,
            org=settings.influxdb.org,
        )
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
        self.query_api = self.client.query_api()
        self.bucket = settings.influxdb.bucket
        self.org = settings.influxdb.org
        logger.info("InfluxDB 连接已建立", url=settings.influxdb.url)

    def write_power(
        self, device_id: str, store_id: str, watts: float, timestamp: Optional[datetime] = None
    ):
        """写入功率数据"""
        point = (
            Point("power")
            .tag("device_id", device_id)
            .tag("store_id", store_id)
            .field("watts", watts)
            .time(timestamp or datetime.utcnow(), WritePrecision.NS)
        )
        self.write_api.write(bucket=self.bucket, org=self.org, record=point)

    def write_water(
        self, device_id: str, store_id: str, liters: float, timestamp: Optional[datetime] = None
    ):
        """写入水量数据"""
        point = (
            Point("water")
            .tag("device_id", device_id)
            .tag("store_id", store_id)
            .field("liters", liters)
            .time(timestamp or datetime.utcnow(), WritePrecision.NS)
        )
        self.write_api.write(bucket=self.bucket, org=self.org, record=point)

    def write_temperature(
        self, device_id: str, store_id: str, celsius: float, humidity: float,
        timestamp: Optional[datetime] = None,
    ):
        """写入温湿度数据"""
        point = (
            Point("environment")
            .tag("device_id", device_id)
            .tag("store_id", store_id)
            .field("temperature", celsius)
            .field("humidity", humidity)
            .time(timestamp or datetime.utcnow(), WritePrecision.NS)
        )
        self.write_api.write(bucket=self.bucket, org=self.org, record=point)

    def write_batch(self, records: List[Dict]):
        """批量写入数据"""
        with self.client.write_api() as write_api:
            for record in records:
                point = (
                    Point(record["measurement"])
                    .tag("device_id", record["device_id"])
                    .tag("store_id", record.get("store_id", "store_001"))
                )
                for field_name, field_value in record.get("fields", {}).items():
                    point = point.field(field_name, field_value)
                if "timestamp" in record:
                    point = point.time(record["timestamp"], WritePrecision.NS)
                write_api.write(bucket=self.bucket, org=self.org, record=point)

    def query_range(self, measurement: str, start: str, stop: str,
                    device_id: Optional[str] = None) -> pd.DataFrame:
        """查询时间范围数据"""
        device_filter = ""
        if device_id:
            device_filter = f'|> filter(fn: (r) => r["device_id"] == "{device_id}")'

        query = f'''
        from(bucket: "{self.bucket}")
            |> range(start: {start}, stop: {stop})
            |> filter(fn: (r) => r["_measurement"] == "{measurement}")
            {device_filter}
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
        '''
        result = self.query_api.query_data_frame(query, org=self.org)
        if isinstance(result, list) and len(result) > 0:
            return result[0]
        return pd.DataFrame()

    def get_device_power_history(self, device_id: str, hours: int = 168) -> pd.DataFrame:
        """获取设备功率历史"""
        return self.query_range(
            "power",
            f"-{hours}h",
            "now()",
            device_id=device_id,
        )

    def get_device_water_history(self, device_id: str, hours: int = 168) -> pd.DataFrame:
        """获取设备用水历史"""
        return self.query_range(
            "water",
            f"-{hours}h",
            "now()",
            device_id=device_id,
        )

    def close(self):
        """关闭连接"""
        self.client.close()
        logger.info("InfluxDB 连接已关闭")


# 全局实例 (延迟初始化)
_db_instance = None


def get_db() -> InfluxDBManager:
    global _db_instance
    if _db_instance is None:
        _db_instance = InfluxDBManager()
    return _db_instance


# 兼容旧引用
@property
def _db_proxy():
    return get_db()


class _DBProxy:
    def __getattr__(self, name):
        return getattr(get_db(), name)


db = _DBProxy()

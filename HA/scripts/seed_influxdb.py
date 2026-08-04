#!/usr/bin/env python3
"""
将模拟数据批量导入InfluxDB
"""
import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

# InfluxDB配置
INFLUXDB_URL = "http://localhost:8086"
INFLUXDB_TOKEN = "dev-token-123"
INFLUXDB_ORG = "smartshop"
INFLUXDB_BUCKET = "energy_data"


def seed_influxdb(data_dir: str = "data/mock", batch_size: int = 5000):
    """导入模拟数据到InfluxDB"""
    data_path = Path(data_dir) / "mock_data_1min.parquet"

    if not data_path.exists():
        print(f"数据文件不存在: {data_path}")
        print("请先运行 generate_mock_data.py 生成模拟数据")
        return

    print(f"读取数据: {data_path}")
    df = pd.read_parquet(data_path)
    print(f"数据行数: {len(df)}")

    # 连接InfluxDB
    client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)
    write_api = client.write_api(write_options=SYNCHRONOUS)

    # 识别电力列
    power_cols = [c for c in df.columns if c.startswith("power_")]
    water_cols = [c for c in df.columns if c.startswith("water_")]

    print(f"电力设备: {len(power_cols)}")
    print(f"用水设备: {len(water_cols)}")

    # 批量写入
    total_points = 0
    for i in range(0, len(df), batch_size):
        batch = df.iloc[i : i + batch_size]
        points = []

        for _, row in batch.iterrows():
            ts = pd.Timestamp(row["timestamp"]).to_pydatetime()

            # 电力数据
            for col in power_cols:
                device_id = col.replace("power_", "")
                point = (
                    Point("power")
                    .tag("device_id", device_id)
                    .tag("store_id", "store_001")
                    .field("watts", float(row[col]))
                    .time(ts, WritePrecision.NS)
                )
                points.append(point)

            # 水量数据
            for col in water_cols:
                device_id = col.replace("water_", "")
                point = (
                    Point("water")
                    .tag("device_id", device_id)
                    .tag("store_id", "store_001")
                    .field("liters", float(row[col]))
                    .time(ts, WritePrecision.NS)
                )
                points.append(point)

            # 环境数据
            if "temperature" in row and "humidity" in row:
                point = (
                    Point("environment")
                    .tag("device_id", "weather_station")
                    .tag("store_id", "store_001")
                    .field("temperature", float(row["temperature"]))
                    .field("humidity", float(row["humidity"]))
                    .time(ts, WritePrecision.NS)
                )
                points.append(point)

        # 写入批次
        write_api.write(bucket=INFLUXDB_BUCKET, org=INFLUXDB_ORG, record=points)
        total_points += len(points)
        print(f"  进度: {min(i + batch_size, len(df))}/{len(df)} 行, "
              f"已写入 {total_points} 个数据点")

    client.close()
    print(f"完成! 共写入 {total_points} 个数据点到 InfluxDB")


def main():
    parser = argparse.ArgumentParser(description="导入模拟数据到InfluxDB")
    parser.add_argument("--data-dir", type=str, default="data/mock", help="数据目录")
    parser.add_argument("--batch-size", type=int, default=5000, help="批量大小")
    args = parser.parse_args()

    seed_influxdb(data_dir=args.data_dir, batch_size=args.batch_size)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
生成14天模拟用电/用水数据
包含周期性、随机波动、峰谷分布、天气/客流影响
"""
import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# 设置随机种子保证可复现
np.random.seed(42)
random.seed(42)

# ============================================================
# 设备参数
# ============================================================
DEVICES = {
    "ice_maker_01": {
        "name": "制冰机",
        "type": "power",
        "base_power_w": 1500,
        "duty_cycle": 0.6,       # 占空比
        "cycle_period_h": 2,     # 周期(小时)
        "peak_hours": [10, 20],  # 高峰时段
        "water_per_cycle_l": 15, # 每周期用水
    },
    "ac_01": {
        "name": "大厅空调",
        "type": "power",
        "base_power_w": 3500,
        "duty_cycle": 0.5,
        "temp_sensitivity": 200, # W/°C 温敏系数
        "operating_hours": [7, 23],
    },
    "ac_02": {
        "name": "后厨空调",
        "type": "power",
        "base_power_w": 2500,
        "duty_cycle": 0.6,
        "temp_sensitivity": 180,
        "operating_hours": [6, 23],
    },
    "lighting_01": {
        "name": "大厅照明",
        "type": "power",
        "base_power_w": 400,
        "dimming_curve": True,   # 亮度曲线
        "operating_hours": [6, 23],
    },
    "boiler_01": {
        "name": "开水器",
        "type": "power",
        "base_power_w": 3000,
        "duty_cycle": 0.3,
        "operating_hours": [6, 22],
    },
}

WATER_DEVICES = {
    "water_valve_main": {
        "name": "主水阀",
        "base_flow_lpm": 25,
        "usage_pattern": "continuous",
    },
    "water_valve_ice": {
        "name": "制冰机水阀",
        "base_flow_lpm": 8,
        "usage_pattern": "batch",  # 批量用水
    },
}


def generate_weather(days: int = 14) -> pd.DataFrame:
    """生成模拟天气数据（深圳夏季）"""
    dates = pd.date_range(
        start=datetime.now() - timedelta(days=days),
        periods=days * 24 * 60,  # 每分钟
        freq="1min",
    )

    # 基础温度曲线 (深圳夏季: 28-35°C)
    hour_of_day = dates.hour
    base_temp = 28 + 3 * np.sin(np.pi * (hour_of_day - 14) / 12)  # 下午2点最高

    # 日间随机波动
    daily_noise = np.random.normal(0, 1.5, len(dates))
    temperature = base_temp + daily_noise

    # 湿度 (60-90%)
    humidity = 75 + 10 * np.sin(np.pi * (hour_of_day - 6) / 12) + np.random.normal(0, 3, len(dates))
    humidity = np.clip(humidity, 55, 95)

    # 客流模拟 (营业时间7-23点)
    customer_flow = np.zeros(len(dates))
    is_business = (hour_of_day >= 7) & (hour_of_day < 23)
    peak_factor = np.exp(-0.5 * ((hour_of_day - 14) / 4) ** 2)  # 下午2点高峰
    customer_flow[is_business] = (
        20 * peak_factor[is_business] * (1 + 0.3 * np.random.randn(sum(is_business)))
    )
    customer_flow = np.maximum(customer_flow, 0)

    df = pd.DataFrame({
        "timestamp": dates,
        "temperature": temperature,
        "humidity": humidity,
        "customer_flow": customer_flow,
    })
    return df


def generate_device_power(weather_df: pd.DataFrame, device: dict) -> pd.Series:
    """生成设备功率时序"""
    n = len(weather_df)
    base = device["base_power_w"]
    hour = weather_df["timestamp"].dt.hour
    temp = weather_df["temperature"]
    customers = weather_df["customer_flow"]

    power = np.zeros(n)

    if "operating_hours" in device:
        op_start, op_end = device["operating_hours"]
        in_operation = (hour >= op_start) & (hour < op_end)
    else:
        in_operation = np.ones(n, dtype=bool)

    if device["type"] == "power":
        if "duty_cycle" in device:
            # 周期性设备（制冰机、开水器）
            dc = device["duty_cycle"]
            cycle = device.get("cycle_period_h", 2)
            phase = np.sin(2 * np.pi * hour / cycle)
            duty = dc * (0.5 + 0.5 * phase)
            # 客流影响
            customer_factor = 1 + 0.5 * (customers / customers.max() if customers.max() > 0 else 0)
            power[in_operation] = base * duty[in_operation] * customer_factor[in_operation]

            # 温度影响
            if "temp_sensitivity" in device:
                ts = device["temp_sensitivity"]
                temp_above_base = np.maximum(temp - 28, 0)
                power[in_operation] += ts * temp_above_base[in_operation]

        elif "dimming_curve" in device:
            # 照明设备
            # 早晚较暗时功率高，中午低
            brightness = 1.0 - 0.4 * np.sin(np.pi * (hour - 6) / 12)
            brightness = np.clip(brightness, 0.5, 1.0)
            power[in_operation] = base * brightness[in_operation]
        else:
            power[in_operation] = base

    # 添加随机噪声
    noise = np.random.normal(0, base * 0.05, n)
    power = power + noise
    power = np.maximum(power, 0)

    return pd.Series(power, index=weather_df.index)


def generate_water_data(weather_df: pd.DataFrame, device: dict) -> pd.Series:
    """生成用水数据"""
    n = len(weather_df)
    hour = weather_df["timestamp"].dt.hour
    customers = weather_df["customer_flow"]

    flow = np.zeros(n)

    if device["usage_pattern"] == "continuous":
        base_flow = device["base_flow_lpm"]
        # 营业时间用水
        in_business = (hour >= 7) & (hour < 23)
        customer_factor = 1 + 0.3 * (customers / max(customers.max(), 1))
        flow[in_business] = base_flow * customer_factor[in_business]
        # 清洗时段高流量 (营业结束后)
        cleaning_hour = (hour >= 22) & (hour < 23)
        flow[cleaning_hour] = base_flow * 2.0

    elif device["usage_pattern"] == "batch":
        # 制冰机水阀：错峰用水
        offpeak = (hour >= 2) & (hour < 6)
        flow[offpeak] = device["base_flow_lpm"] * 1.5  # 错峰满负荷
        # 白天零星用水
        daytime = (hour >= 7) & (hour < 23)
        customer_factor = 1 + 0.5 * (customers / max(customers.max(), 1))
        flow[daytime] = device["base_flow_lpm"] * 0.3 * customer_factor[daytime]

    # 噪声
    noise = np.random.normal(0, device["base_flow_lpm"] * 0.1, n)
    flow = flow + noise
    flow = np.maximum(flow, 0)

    return pd.Series(flow, index=weather_df.index)


def generate_mock_data(days: int = 14, output_dir: str = "data/mock"):
    """生成完整模拟数据集"""
    print(f"生成{days}天模拟数据...")

    weather_df = generate_weather(days)
    print(f"  天气数据: {len(weather_df)} 条记录")

    # 生成电力数据
    power_data = {}
    for dev_id, dev_config in DEVICES.items():
        power_data[dev_id] = generate_device_power(weather_df, dev_config)
        print(f"  电力-{dev_config['name']}: 均值={power_data[dev_id].mean():.0f}W")

    # 生成水量数据
    water_data = {}
    for dev_id, dev_config in WATER_DEVICES.items():
        water_data[dev_id] = generate_water_data(weather_df, dev_config)
        print(f"  水量-{dev_config['name']}: 均值={water_data[dev_id].mean():.1f}L/min")

    # 汇总
    total_power = sum(power_data.values())
    total_water = sum(water_data.values())

    # 按小时聚合
    hourly = pd.DataFrame({
        "timestamp": weather_df["timestamp"],
        "temperature": weather_df["temperature"],
        "humidity": weather_df["humidity"],
        "customer_flow": weather_df["customer_flow"],
        "total_power_w": total_power.values,
        "total_water_lpm": total_water.values,
    })

    for dev_id, series in power_data.items():
        hourly[f"power_{dev_id}"] = series.values
    for dev_id, series in water_data.items():
        hourly[f"water_{dev_id}"] = series.values

    hourly_h = hourly.set_index("timestamp").resample("1h").mean().reset_index()

    # 保存
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 保存分钟级数据 (Parquet)
    hourly.to_parquet(output_path / "mock_data_1min.parquet", index=False)
    # 保存小时级数据 (CSV便于查看)
    hourly_h.to_csv(output_path / "mock_data_hourly.csv", index=False)
    # 保存JSON格式
    hourly_h.to_json(output_path / "mock_data_hourly.json", orient="records", date_format="iso")

    # 统计信息
    stats = {
        "days": days,
        "total_records": len(weather_df),
        "average_total_power_w": float(total_power.mean()),
        "average_total_water_lpm": float(total_water.mean()),
        "total_energy_kwh": float(total_power.sum() / 1000 / 60),  # 每分钟数据
        "total_water_kl": float(total_water.sum() / 1000),  # 每分钟数据
        "peak_power_w": float(total_power.max()),
        "devices": {
            dev_id: {
                "name": DEVICES[dev_id]["name"],
                "avg_power_w": float(power_data[dev_id].mean()),
                "total_kwh": float(power_data[dev_id].sum() / 1000 / 60),
            }
            for dev_id in DEVICES
        },
        "water_devices": {
            dev_id: {
                "name": WATER_DEVICES[dev_id]["name"],
                "avg_flow_lpm": float(water_data[dev_id].mean()),
                "total_kl": float(water_data[dev_id].sum() / 1000),
            }
            for dev_id in WATER_DEVICES
        },
    }

    with open(output_path / "stats.json", "w") as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)

    print(f"\n数据统计:")
    print(f"  平均总功率: {stats['average_total_power_w']:.0f}W")
    print(f"  总用电量: {stats['total_energy_kwh']:.1f}kWh")
    print(f"  总用水量: {stats['total_water_kl']:.1f}m³")
    print(f"  峰值功率: {stats['peak_power_w']:.0f}W")
    print(f"数据已保存至: {output_path}")

    return hourly_h, stats


def main():
    parser = argparse.ArgumentParser(description="生成模拟用电/用水数据")
    parser.add_argument("--days", type=int, default=14, help="模拟天数")
    parser.add_argument("--output", type=str, default="data/mock", help="输出目录")
    args = parser.parse_args()

    generate_mock_data(days=args.days, output_dir=args.output)


if __name__ == "__main__":
    main()

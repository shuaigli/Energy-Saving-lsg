"""
设备适配器 - 涂鸦/Aqara Zigbee设备数据协议转换
"""
from abc import ABC, abstractmethod
from typing import Any, Dict

from app.common.logger import setup_logger

logger = setup_logger(__name__)


class DeviceAdapter(ABC):
    """设备适配器基类"""

    def __init__(self, device_config: Dict):
        self.config = device_config
        self.device_id = device_config["id"]
        self.device_type = device_config.get("type", "unknown")
        self.protocol = device_config.get("protocol", "unknown")

    @abstractmethod
    def parse_telemetry(self, raw_data: Dict) -> Dict:
        """解析设备遥测数据 → 统一格式"""
        pass

    @abstractmethod
    def build_command(self, action: str, params: Dict) -> Dict:
        """构建设备控制指令"""
        pass


class AqaraZigbeeAdapter(DeviceAdapter):
    """Aqara Zigbee 设备适配器"""

    def parse_telemetry(self, raw_data: Dict) -> Dict:
        """解析Aqara设备数据"""
        parsed = {
            "device_id": self.device_id,
            "protocol": "zigbee",
            "manufacturer": "Aqara",
        }

        if self.device_type == "power":
            parsed.update({
                "power_w": raw_data.get("power", raw_data.get("energy", 0)),
                "voltage": raw_data.get("voltage", 220),
                "current_ma": raw_data.get("current", 0),
                "state": raw_data.get("state", "unknown"),
            })
        elif self.device_type == "water":
            parsed.update({
                "flow_lpm": raw_data.get("flow_rate", raw_data.get("flow", 0)),
                "total_liters": raw_data.get("total", 0),
                "valve_position": raw_data.get("position", "unknown"),
            })
        elif self.device_type == "sensor":
            parsed.update({
                "temperature_c": raw_data.get("temperature", 0),
                "humidity_pct": raw_data.get("humidity", 0),
                "battery": raw_data.get("battery", 100),
            })

        return parsed

    def build_command(self, action: str, params: Dict) -> Dict:
        """构建Aqara设备指令"""
        commands = {
            "turn_on": {"state": "ON"},
            "turn_off": {"state": "OFF"},
            "set_temperature": {"target_temperature": params.get("temperature", 26)},
            "set_valve": {"position": params.get("position", "closed")},
            "set_brightness": {"brightness": params.get("brightness", 100)},
        }
        return {
            "protocol": "zigbee",
            "manufacturer": "Aqara",
            "device_id": self.device_id,
            "command": commands.get(action, {}),
        }


class TuyaZigbeeAdapter(DeviceAdapter):
    """涂鸦 Zigbee 设备适配器"""

    def parse_telemetry(self, raw_data: Dict) -> Dict:
        """解析涂鸦设备数据"""
        # Tuya协议: dps (Data Point) 格式
        dps = raw_data.get("dps", {})
        parsed = {
            "device_id": self.device_id,
            "protocol": "zigbee",
            "manufacturer": "Tuya",
        }

        if self.device_type == "power":
            parsed.update({
                "power_w": dps.get("18", dps.get("19", 0)) / 10.0,  # Tuya通常×10
                "voltage": dps.get("20", 2200) / 10.0,
                "current_ma": dps.get("18", 0),
                "state": "ON" if dps.get("1", False) else "OFF",
            })
        elif self.device_type == "sensor":
            parsed.update({
                "temperature_c": dps.get("1", 0) / 10.0,
                "humidity_pct": dps.get("2", 0),
            })

        return parsed

    def build_command(self, action: str, params: Dict) -> Dict:
        """构建涂鸦设备指令"""
        commands = {
            "turn_on": {"dps": {"1": True}},
            "turn_off": {"dps": {"1": False}},
        }
        return {
            "protocol": "zigbee",
            "manufacturer": "Tuya",
            "device_id": self.device_id,
            "command": commands.get(action, {}),
        }


class DeviceAdapterRegistry:
    """设备适配器注册表"""

    ADAPTERS = {
        ("Aqara", "zigbee"): AqaraZigbeeAdapter,
        ("Tuya", "zigbee"): TuyaZigbeeAdapter,
    }

    def get_adapter(self, device_config: Dict) -> DeviceAdapter:
        """获取设备适配器"""
        manufacturer = device_config.get("manufacturer", "Aqara")
        protocol = device_config.get("protocol", "zigbee")
        adapter_cls = self.ADAPTERS.get(
            (manufacturer, protocol), AqaraZigbeeAdapter
        )
        return adapter_cls(device_config)

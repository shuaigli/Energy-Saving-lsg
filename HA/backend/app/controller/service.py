"""
控制服务主入口
"""
from typing import Dict

from app.common.logger import setup_logger
from app.controller.ha_client import ha_client
from app.controller.valve_controller import valve_controller
from app.controller.safety import safety_manager
from app.controller.device_scheduler import DeviceScheduler

logger = setup_logger(__name__)


class ControlService:
    """设备控制服务"""

    def get_device_status(self) -> list:
        """获取所有设备状态"""
        states = ha_client.get_all_states()
        return [
            {
                "entity_id": s.get("entity_id"),
                "state": s.get("state"),
                "attributes": s.get("attributes", {}),
                "last_changed": s.get("last_changed"),
            }
            for s in states
        ]

    def control_device(self, device_id: str, action: str, params: Dict = None) -> Dict:
        """控制单个设备（将内部 device_id 映射为 HA 实体 ID）"""
        params = params or {}

        # 将内部设备ID（如 ice_maker_01）映射为 HA 实体（如 switch.ice_maker_01）
        entity_id = DeviceScheduler._get_ha_entity(device_id) or device_id

        if action == "turn_on":
            success = ha_client.turn_on(entity_id)
        elif action == "turn_off":
            success = ha_client.turn_off(entity_id)
        elif action == "set_temperature":
            temp = params.get("temperature", 26)
            success = ha_client.set_temperature(entity_id, temp)
        else:
            return {"success": False, "error": f"未知操作: {action}"}

        return {"success": success, "device_id": device_id, "entity_id": entity_id, "action": action}

    def check_leak(self, flow_rate: float, duration_minutes: float) -> Dict:
        """漏水检测"""
        return safety_manager.check_leak(flow_rate, duration_minutes)

    def emergency_shutoff(self, reason: str = "manual") -> Dict:
        """紧急关阀"""
        return valve_controller.emergency_shutoff(reason)


# 全局实例
control_service = ControlService()

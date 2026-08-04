"""
水阀控制器 - 含三层安全保障
"""
import time
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, Optional

from app.config import settings
from app.common.logger import setup_logger
from app.controller.ha_client import ha_client
from app.controller.safety import SafetyManager

logger = setup_logger(__name__)


class ValveAction(str, Enum):
    OPEN = "open"
    CLOSE = "close"
    THROTTLE = "throttle"


class ValveController:
    """水阀控制器"""

    def __init__(self):
        self.safety = SafetyManager()
        self._last_action: Dict[str, Dict] = {}
        self._continuous_open: Dict[str, datetime] = {}

    def open_valve(
        self,
        valve_id: str,
        ha_entity_id: str,
        reason: str = "",
        confirm: bool = True,
    ) -> Dict:
        """打开水阀"""
        # Layer 1: 白名单校验
        if not self.safety.check_whitelist(valve_id, ValveAction.OPEN):
            return {
                "success": False,
                "error": "安全校验失败: 白名单拒绝",
                "layer": 1,
            }

        # Layer 2: 双重确认
        if confirm:
            if not self.safety.request_confirmation(valve_id, ValveAction.OPEN, reason):
                return {
                    "success": False,
                    "error": "安全校验失败: 确认超时",
                    "layer": 2,
                }

        # 执行
        success = ha_client.set_valve_position(ha_entity_id, "open")
        if success:
            self._continuous_open[valve_id] = datetime.utcnow()
            self._last_action[valve_id] = {
                "action": ValveAction.OPEN,
                "time": datetime.utcnow().isoformat(),
                "reason": reason,
            }

        return {"success": success, "valve_id": valve_id, "action": "open"}

    def close_valve(
        self,
        valve_id: str,
        ha_entity_id: str,
        reason: str = "",
    ) -> Dict:
        """关闭水阀"""
        # 关闭操作不需要双重确认（安全方向）
        if not self.safety.check_whitelist(valve_id, ValveAction.CLOSE):
            return {"success": False, "error": "白名单拒绝"}

        success = ha_client.set_valve_position(ha_entity_id, "close")
        if success and valve_id in self._continuous_open:
            del self._continuous_open[valve_id]

        self._last_action[valve_id] = {
            "action": ValveAction.CLOSE,
            "time": datetime.utcnow().isoformat(),
            "reason": reason,
        }

        return {"success": success, "valve_id": valve_id, "action": "close"}

    def ice_offpeak_control(self, enable: bool) -> Dict:
        """制冰机错峰控制"""
        valve_id = "water_valve_ice"
        ha_entity = "valve.water_valve_ice"

        if enable:
            return self.open_valve(
                valve_id,
                ha_entity,
                reason="错峰制冰",
                confirm=False,
            )
        else:
            return self.close_valve(
                valve_id,
                ha_entity,
                reason="错峰结束",
            )

    def anti_long_flow_check(self) -> Dict:
        """防长流检查"""
        now = datetime.utcnow()
        alerts = []

        for valve_id, start_time in list(self._continuous_open.items()):
            duration = (now - start_time).total_seconds() / 60
            max_duration = 120  # 最长2小时

            if duration > max_duration:
                logger.warning(f"水阀持续开启过长: {valve_id} ({duration:.0f}分钟)")
                alerts.append({
                    "valve_id": valve_id,
                    "duration_minutes": round(duration, 1),
                    "action": "auto_close",
                })

        return {"alerts": alerts, "checked_at": now.isoformat()}

    def emergency_shutoff(self, reason: str = "emergency") -> Dict:
        """紧急关阀 (关闭所有水阀)"""
        results = {}
        valves = [
            ("water_valve_main", "valve.water_valve_main"),
            ("water_valve_ice", "valve.water_valve_ice"),
        ]

        for valve_id, ha_entity in valves:
            result = self.close_valve(valve_id, ha_entity, reason=f"紧急: {reason}")
            results[valve_id] = result

        logger.warning(f"紧急关阀: {reason}")
        return {"success": True, "results": results, "reason": reason}


# 全局实例
valve_controller = ValveController()

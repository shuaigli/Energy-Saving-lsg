"""
三层安全机制 - 白名单校验、双重确认、漏水自动断水
"""
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict

import yaml

from app.common.logger import setup_logger

logger = setup_logger(__name__)


class SafetyManager:
    """安全管理器 - 三层防护"""

    def __init__(self, config_path: str = "config/valve_whitelist.yaml"):
        self.config = self._load_config(config_path)
        self._pending_confirmations: Dict[str, Dict] = {}
        self._lock = threading.Lock()

    def _load_config(self, config_path: str) -> Dict:
        """加载安全配置"""
        path = Path(config_path)
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        return self._default_config()

    def _default_config(self) -> Dict:
        return {
            "safety": {
                "global": {
                    "max_continuous_open_minutes": 120,
                    "leak_shutoff_delay_seconds": 5,
                },
                "valves": [
                    {
                        "id": "water_valve_main",
                        "allowed_actions": ["open", "close"],
                        "require_confirmation": True,
                    },
                    {
                        "id": "water_valve_ice",
                        "allowed_actions": ["open", "close"],
                        "require_confirmation": True,
                    },
                ],
                "leak_detection": {
                    "enabled": True,
                    "flow_rate_threshold_m3h": 0.5,
                    "duration_threshold_minutes": 10,
                    "auto_shutoff": True,
                },
            }
        }

    # Layer 1: 白名单校验
    def check_whitelist(self, valve_id: str, action: str) -> bool:
        """检查水阀操作是否在白名单中"""
        valves = self.config.get("safety", {}).get("valves", [])
        for valve in valves:
            if valve["id"] == valve_id:
                if action in valve.get("allowed_actions", []):
                    logger.debug(f"白名单通过: {valve_id}/{action}")
                    return True
                else:
                    logger.warning(f"白名单拒绝: {valve_id}/{action}")
                    return False

        # 未在白名单中的水阀默认拒绝
        logger.warning(f"水阀不在白名单: {valve_id}")
        return False

    # Layer 2: 双重确认
    def request_confirmation(
        self,
        valve_id: str,
        action: str,
        reason: str = "",
        timeout: int = 5,
    ) -> bool:
        """请求操作确认"""
        if not self._requires_confirmation(valve_id):
            return True

        confirm_id = f"{valve_id}_{action}_{int(time.time())}"

        with self._lock:
            self._pending_confirmations[confirm_id] = {
                "valve_id": valve_id,
                "action": action,
                "reason": reason,
                "requested_at": datetime.utcnow().isoformat(),
                "confirmed": False,
            }

        # 等待确认 (实际生产环境通过MQTT/WebSocket发送确认请求)
        logger.info(f"等待确认: {valve_id}/{action} ({timeout}s)")
        time.sleep(min(timeout, 5))  # 最多等待5秒

        with self._lock:
            entry = self._pending_confirmations.pop(confirm_id, {})
            return entry.get("confirmed", False)

    def confirm_action(self, confirm_id: str) -> bool:
        """确认操作"""
        with self._lock:
            if confirm_id in self._pending_confirmations:
                self._pending_confirmations[confirm_id]["confirmed"] = True
                return True
        return False

    def _requires_confirmation(self, valve_id: str) -> bool:
        """检查是否需要确认"""
        valves = self.config.get("safety", {}).get("valves", [])
        for valve in valves:
            if valve["id"] == valve_id:
                return valve.get("require_confirmation", True)
        return True

    # Layer 3: 漏水自动断水
    def check_leak(
        self,
        flow_rate_m3h: float,
        duration_minutes: float,
    ) -> Dict:
        """检测漏水"""
        config = self.config.get("safety", {}).get("leak_detection", {})
        if not config.get("enabled", True):
            return {"leak_detected": False}

        threshold = config.get("flow_rate_threshold_m3h", 0.5)
        duration_threshold = config.get("duration_threshold_minutes", 10)

        is_leak = (
            flow_rate_m3h > threshold and duration_minutes > duration_threshold
        )

        result = {
            "leak_detected": is_leak,
            "flow_rate_m3h": flow_rate_m3h,
            "duration_minutes": duration_minutes,
            "threshold": threshold,
            "auto_shutoff": config.get("auto_shutoff", True) if is_leak else False,
        }

        if is_leak:
            logger.warning(
                "检测到漏水!",
                flow_rate=flow_rate_m3h,
                duration=duration_minutes,
            )

        return result


# 全局实例
safety_manager = SafetyManager()

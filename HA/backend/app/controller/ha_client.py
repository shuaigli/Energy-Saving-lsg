"""
HomeAssistant REST API 封装
"""
import time
from typing import Any, Dict, Optional

import httpx

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class HomeAssistantClient:
    """HomeAssistant API 客户端"""

    def __init__(self):
        self.base_url = settings.ha.base_url.rstrip("/")
        self.token = settings.ha.access_token
        self.retry_count = settings.ha.retry_count
        self.backoff_base = settings.ha.retry_backoff_base
        self.timeout = settings.ha.timeout_seconds
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            }
            self._client = httpx.Client(
                base_url=self.base_url,
                headers=headers,
                timeout=self.timeout,
            )
        return self._client

    def is_configured(self) -> bool:
        """是否已配置HA连接（未配置则跳过真实控制，避免无谓阻塞）"""
        return bool(self.token and self.base_url)

    def _request_with_retry(self, method: str, path: str, **kwargs) -> httpx.Response:
        """带重试的HTTP请求（HA未配置或不可达时快速失败）"""
        if not self.is_configured():
            raise httpx.ConnectError("HomeAssistant 未配置 access_token")

        last_error = None
        for attempt in range(self.retry_count + 1):
            try:
                response = self.client.request(method, path, **kwargs)
                if response.status_code < 500:
                    return response
            except httpx.RequestError as e:
                last_error = e

            if attempt < self.retry_count:
                wait = min(self.backoff_base ** attempt, 2)  # 退避最多2s，避免阻塞
                logger.debug(f"重试 {attempt+1}/{self.retry_count}, 等待 {wait}s")
                time.sleep(wait)

        raise last_error or RuntimeError(f"HA请求失败: {path}")

    def turn_on(self, entity_id: str) -> bool:
        """打开设备"""
        domain, obj_id = entity_id.split(".", 1)
        path = f"/api/services/{domain}/turn_on"
        try:
            response = self._request_with_retry(
                "POST", path, json={"entity_id": entity_id}
            )
            success = response.status_code == 200
            if success:
                logger.info(f"设备已开启: {entity_id}")
            return success
        except Exception as e:
            logger.error(f"开启设备失败: {entity_id}", error=str(e))
            return False

    def turn_off(self, entity_id: str) -> bool:
        """关闭设备"""
        domain, obj_id = entity_id.split(".", 1)
        path = f"/api/services/{domain}/turn_off"
        try:
            response = self._request_with_retry(
                "POST", path, json={"entity_id": entity_id}
            )
            success = response.status_code == 200
            if success:
                logger.info(f"设备已关闭: {entity_id}")
            return success
        except Exception as e:
            logger.error(f"关闭设备失败: {entity_id}", error=str(e))
            return False

    def set_temperature(self, entity_id: str, temperature: float) -> bool:
        """设置温度"""
        path = f"/api/services/climate/set_temperature"
        try:
            response = self._request_with_retry(
                "POST",
                path,
                json={
                    "entity_id": entity_id,
                    "temperature": temperature,
                },
            )
            success = response.status_code == 200
            if success:
                logger.info(f"温度已设置: {entity_id} → {temperature}°C")
            return success
        except Exception as e:
            logger.error(f"设置温度失败: {entity_id}", error=str(e))
            return False

    def set_valve_position(self, entity_id: str, position: str) -> bool:
        """控制水阀位置"""
        if position == "open":
            return self.turn_on(entity_id)
        elif position == "close":
            return self.turn_off(entity_id)
        return False

    def get_state(self, entity_id: str) -> Optional[Dict]:
        """获取设备状态"""
        path = f"/api/states/{entity_id}"
        try:
            response = self._request_with_retry("GET", path)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error(f"获取状态失败: {entity_id}", error=str(e))
        return None

    def get_all_states(self) -> list:
        """获取所有设备状态"""
        path = "/api/states"
        try:
            response = self._request_with_retry("GET", path)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error("获取所有状态失败", error=str(e))
        return []

    def execute_script(self, script_name: str) -> bool:
        """执行HA脚本"""
        path = f"/api/services/script/{script_name}"
        try:
            response = self._request_with_retry("POST", path)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"执行脚本失败: {script_name}", error=str(e))
            return False

    def health_check(self) -> bool:
        """健康检查"""
        try:
            response = self._request_with_retry("GET", "/api/")
            return response.status_code == 200
        except Exception:
            return False


# 全局实例
ha_client = HomeAssistantClient()

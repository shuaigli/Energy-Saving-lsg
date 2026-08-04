"""
告警推送 - 企微/钉钉 Webhook
"""
import json
from datetime import datetime
from typing import Dict, List

import httpx

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class Alerter:
    """告警推送器"""

    def __init__(self):
        self.wecom_webhook = settings.alerts.wecom_webhook
        self.dingtalk_webhook = settings.alerts.dingtalk_webhook
        self.cooldown_minutes = settings.anomaly.alert_cooldown_minutes
        self.escalation_threshold = settings.anomaly.escalation_threshold
        self._last_alert: Dict[str, datetime] = {}
        self._alert_counter: Dict[str, int] = {}

    def send_alert(self, anomaly: Dict) -> bool:
        """发送告警"""
        device_id = anomaly.get("device_id", "unknown")

        # 冷却检查
        if device_id in self._last_alert:
            elapsed = (datetime.utcnow() - self._last_alert[device_id]).total_seconds() / 60
            if elapsed < self.cooldown_minutes:
                logger.debug(f"告警冷却中: {device_id}")
                return False

        self._last_alert[device_id] = datetime.utcnow()

        # 计数和升级
        self._alert_counter[device_id] = self._alert_counter.get(device_id, 0) + 1
        if self._alert_counter[device_id] > self.escalation_threshold:
            anomaly["severity"] = "critical"
            anomaly["escalated"] = True

        # 构建消息
        message = self._build_message(anomaly)

        # 发送到各渠道
        sent = False
        if self.wecom_webhook:
            sent = self._send_wecom(message) or sent
        if self.dingtalk_webhook:
            sent = self._send_dingtalk(message) or sent

        if not sent:
            logger.info(f"告警 (无推送渠道): {message}")
        else:
            logger.info(f"告警已推送: {anomaly['type']} - {device_id}")

        return sent

    def _build_message(self, anomaly: Dict) -> str:
        """构建告警消息"""
        emoji = {
            "spike": "🔺",
            "drop": "🔻",
            "leak": "💧",
            "deviation": "⚠️",
        }.get(anomaly["type"], "⚠️")

        severity_emoji = "🔴" if anomaly.get("severity") == "critical" else "🟡"

        lines = [
            f"{emoji} {severity_emoji} **智慧小店异常告警**",
            f"- 设备: {anomaly.get('device_id', 'N/A')}",
            f"- 类型: {anomaly.get('type', 'N/A')}",
            f"- 当前值: {anomaly.get('value', 'N/A')}",
        ]

        if "baseline_mean" in anomaly:
            lines.append(f"- 基线均值: {anomaly['baseline_mean']}")
            lines.append(f"- Z-Score: {anomaly.get('z_score', 'N/A')}")

        lines.append(f"- 时间: {anomaly.get('timestamp', 'N/A')}")
        lines.append(f"- 级别: {anomaly.get('severity', 'warning')}")

        if anomaly.get("escalated"):
            lines.append("⚠️ 告警已升级为严重!")

        return "\n".join(lines)

    def _send_wecom(self, message: str) -> bool:
        """发送企微消息"""
        try:
            payload = {
                "msgtype": "markdown",
                "markdown": {"content": message},
            }
            response = httpx.post(
                self.wecom_webhook,
                json=payload,
                timeout=10,
            )
            return response.status_code == 200
        except Exception as e:
            logger.error("企微推送失败", error=str(e))
            return False

    def _send_dingtalk(self, message: str) -> bool:
        """发送钉钉消息"""
        try:
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": "智慧小店异常告警",
                    "text": message,
                },
            }
            response = httpx.post(
                self.dingtalk_webhook,
                json=payload,
                timeout=10,
            )
            return response.status_code == 200
        except Exception as e:
            logger.error("钉钉推送失败", error=str(e))
            return False

    def reset_counter(self, device_id: str):
        """重置告警计数"""
        self._alert_counter[device_id] = 0


# 全局实例
alerter = Alerter()

"""
MQTT 客户端封装
"""
import json
import threading
from typing import Callable, Dict, Optional

import paho.mqtt.client as mqtt

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class MQTTClient:
    """MQTT 客户端封装"""

    def __init__(self):
        self.client = mqtt.Client(
            client_id=settings.mqtt.client_id,
            protocol=mqtt.MQTTv311,
        )
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect

        self._message_handlers: Dict[str, Callable] = {}
        self._connected = False

    def connect(self):
        """连接MQTT Broker"""
        try:
            self.client.connect(settings.mqtt.host, settings.mqtt.port, 60)
            self.client.loop_start()
            logger.info("MQTT 已连接", host=settings.mqtt.host, port=settings.mqtt.port)
        except Exception as e:
            logger.error("MQTT 连接失败", error=str(e))

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            logger.info("MQTT Broker 连接成功")
            # 重新订阅
            for topic in self._message_handlers:
                self.client.subscribe(topic, qos=settings.mqtt.qos_telemetry)
        else:
            logger.error("MQTT 连接失败", rc=rc)

    def _on_message(self, client, userdata, msg):
        """消息回调（支持 MQTT 通配符 + 匹配）"""
        topic = msg.topic
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            payload = {"raw": msg.payload}

        handler = self._match_handler(topic)
        if handler:
            try:
                handler(topic, payload)
            except Exception as e:
                logger.error("消息处理异常", topic=topic, error=str(e))

    def _match_handler(self, topic: str):
        """将实际主题与订阅模式（含 + / # 通配符）匹配"""
        topic_parts = topic.split("/")

        for pattern, handler in self._message_handlers.items():
            pattern_parts = pattern.split("/")

            # 精确匹配
            if topic == pattern:
                return handler

            # 通配符匹配：逐段比较，+ 匹配任意单段
            matched = True
            for i, pp in enumerate(pattern_parts):
                if pp == "#":  # # 匹配剩余所有层级
                    return handler
                if i >= len(topic_parts):
                    matched = False
                    break
                if pp != "+" and pp != topic_parts[i]:
                    matched = False
                    break
            if matched and len(pattern_parts) == len(topic_parts):
                return handler

        return None

    def _on_disconnect(self, client, userdata, rc):
        self._connected = False
        if rc != 0:
            logger.warning("MQTT 意外断开", rc=rc)
            # 自动重连由 paho 处理

    def subscribe(self, topic: str, handler: Callable, qos: int = 0):
        """订阅主题"""
        self._message_handlers[topic] = handler
        if self._connected:
            self.client.subscribe(topic, qos=qos)
        logger.info("MQTT 订阅", topic=topic)

    def publish(self, topic: str, payload: dict, qos: Optional[int] = None):
        """发布消息"""
        if qos is None:
            qos = settings.mqtt.qos_command
        msg = json.dumps(payload, ensure_ascii=False)
        result = self.client.publish(topic, msg, qos=qos)
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            logger.debug("MQTT 发布成功", topic=topic)
        else:
            logger.error("MQTT 发布失败", topic=topic, rc=result.rc)
        return result

    def send_device_command(self, device_id: str, command: dict):
        """发送设备控制指令"""
        topic = settings.mqtt.topics["command"].format(device_id=device_id)
        self.publish(topic, command, qos=settings.mqtt.qos_command)

    def disconnect(self):
        """断开连接"""
        self.client.loop_stop()
        self.client.disconnect()
        logger.info("MQTT 已断开")


# 全局实例
mqtt_client = MQTTClient()

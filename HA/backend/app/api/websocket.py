"""
WebSocket 实时数据推送
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, Set

from fastapi import WebSocket, WebSocketDisconnect

from app.common.logger import setup_logger

logger = setup_logger(__name__)


class WebSocketManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        """接受连接"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info("WebSocket 已连接", total=len(self.active_connections))

    def disconnect(self, websocket: WebSocket):
        """断开连接"""
        self.active_connections.discard(websocket)
        logger.info("WebSocket 已断开", total=len(self.active_connections))

    async def broadcast(self, message: Dict):
        """广播消息"""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)

        # 清理断开的连接
        for conn in disconnected:
            self.active_connections.discard(conn)

    async def send_personal(self, message: Dict, websocket: WebSocket):
        """发送个人消息"""
        try:
            await websocket.send_json(message)
        except Exception:
            self.disconnect(websocket)

    async def stream_device_data(self, websocket: WebSocket):
        """流式推送设备数据"""
        try:
            while True:
                # 模拟实时数据推送
                data = {
                    "type": "device_update",
                    "timestamp": datetime.utcnow().isoformat(),
                    "devices": {
                        "ice_maker_01": {"power_w": 1200, "state": "on"},
                        "ac_01": {"power_w": 2800, "temperature": 26, "state": "on"},
                        "lighting_01": {"power_w": 350, "state": "on"},
                    },
                }
                await self.send_personal(data, websocket)
                await asyncio.sleep(5)  # 每5秒推送
        except WebSocketDisconnect:
            self.disconnect(websocket)
        except Exception as e:
            logger.error("数据流异常", error=str(e))
            self.disconnect(websocket)


# 全局实例
ws_manager = WebSocketManager()

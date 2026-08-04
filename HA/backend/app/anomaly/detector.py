"""
异常检测器 - 3σ偏离基线检测
"""
from collections import deque
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import numpy as np

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class AnomalyDetector:
    """异常检测器"""

    def __init__(self, window_size: int = 168):  # 7天窗口
        self.window_size = window_size
        self.sigma_threshold = settings.anomaly.sigma_threshold
        self.leak_flow = settings.anomaly.leak_flow_threshold
        self.leak_duration = settings.anomaly.leak_duration_minutes
        self._baselines: Dict[str, deque] = {}
        self._anomalies: List[Dict] = []

    def update_baseline(self, device_id: str, values: List[float]):
        """更新基线数据"""
        if device_id not in self._baselines:
            self._baselines[device_id] = deque(maxlen=self.window_size)

        self._baselines[device_id].extend(values)

    def detect(self, device_id: str, current_value: float, timestamp: str = None) -> Optional[Dict]:
        """检测异常"""
        if device_id not in self._baselines or len(self._baselines[device_id]) < 24:
            return None

        baseline = np.array(self._baselines[device_id])
        mean = np.mean(baseline)
        std = np.std(baseline)

        if std < 1e-6:
            return None

        z_score = abs(current_value - mean) / std

        if z_score > self.sigma_threshold:
            anomaly_type = self._classify_anomaly(current_value, mean)
            anomaly = {
                "id": f"anomaly_{device_id}_{int(datetime.utcnow().timestamp())}",
                "device_id": device_id,
                "type": anomaly_type,
                "value": current_value,
                "baseline_mean": round(float(mean), 2),
                "baseline_std": round(float(std), 2),
                "z_score": round(float(z_score), 2),
                "severity": "critical" if z_score > 5 else "warning",
                "timestamp": timestamp or datetime.utcnow().isoformat(),
                "acknowledged": False,
            }

            self._anomalies.append(anomaly)
            logger.warning(
                f"异常检测: {device_id}",
                type=anomaly_type,
                z_score=f"{z_score:.2f}",
            )
            return anomaly

        return None

    def detect_leak(self, flow_rate: float, duration_minutes: float) -> Optional[Dict]:
        """检测漏水"""
        if flow_rate > self.leak_flow and duration_minutes > self.leak_duration:
            return {
                "id": f"leak_{int(datetime.utcnow().timestamp())}",
                "type": "leak",
                "flow_rate_m3h": flow_rate,
                "duration_minutes": duration_minutes,
                "severity": "critical",
                "timestamp": datetime.utcnow().isoformat(),
                "auto_shutoff": True,
            }
        return None

    def _classify_anomaly(self, value: float, mean: float) -> str:
        """分类异常类型"""
        ratio = value / (mean + 1e-8)
        if ratio > 2:
            return "spike"  # 突增
        elif ratio < 0.3:
            return "drop"   # 突降
        else:
            return "deviation"

    def get_recent_anomalies(self, hours: int = 24, severity: str = None) -> List[Dict]:
        """获取最近异常"""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        recent = [
            a for a in self._anomalies
            if datetime.fromisoformat(a["timestamp"]) > cutoff
        ]

        if severity:
            recent = [a for a in recent if a["severity"] == severity]

        return recent

    def get_stats(self) -> Dict:
        """获取异常统计"""
        now = datetime.utcnow()
        last_24h = [
            a for a in self._anomalies
            if datetime.fromisoformat(a["timestamp"]) > now - timedelta(hours=24)
        ]

        return {
            "total_anomalies": len(self._anomalies),
            "last_24h": len(last_24h),
            "by_type": {
                "spike": len([a for a in last_24h if a["type"] == "spike"]),
                "drop": len([a for a in last_24h if a["type"] == "drop"]),
                "leak": len([a for a in last_24h if a["type"] == "leak"]),
            },
            "by_severity": {
                "warning": len([a for a in last_24h if a["severity"] == "warning"]),
                "critical": len([a for a in last_24h if a["severity"] == "critical"]),
            },
        }


# 全局实例
anomaly_detector = AnomalyDetector()

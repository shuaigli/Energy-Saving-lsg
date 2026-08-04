"""
约束条件声明式定义
"""
from typing import Dict, List, Optional

import cvxpy as cp
import numpy as np


class ConstraintBuilder:
    """约束条件构建器"""

    def build(
        self,
        x,
        devices: List[str],
        T: int,
        predictions: Dict[str, List[float]],
        device_constraints: Optional[Dict],
        strategy_params: Dict,
    ) -> List[cp.Constraint]:
        """构建所有约束条件"""
        constraints = []

        # 1. 设备功率上下限
        constraints.extend(self._power_bounds(x, devices, T, device_constraints))

        # 2. 总功率上限
        constraints.extend(self._total_power_limit(x, devices, T))

        # 3. 制冰量约束
        constraints.extend(self._ice_production(x, devices, T, device_constraints))

        # 4. 温度范围约束
        constraints.extend(self._temperature_range(x, devices, T, strategy_params))

        # 5. 照明约束
        constraints.extend(self._lighting_constraints(x, devices, T, strategy_params))

        # 6. 平滑约束 (避免功率突变)
        constraints.extend(self._smoothness(x, devices, T))

        return constraints

    def _power_bounds(self, x, devices, T, device_constraints):
        """设备功率上下限"""
        constraints = []
        for d, dev_id in enumerate(devices):
            max_power = 5000  # 默认
            min_power = 0

            if device_constraints and dev_id in device_constraints:
                dc = device_constraints[dev_id]
                max_power = dc.get("max_power_w", max_power)
                min_power = dc.get("min_power_w", min_power)

            constraints.append(x[d, :] >= min_power)
            constraints.append(x[d, :] <= max_power)

        return constraints

    def _total_power_limit(self, x, devices, T):
        """总功率上限 (防止过载)"""
        constraints = []
        total_max = 15000  # 总功率上限15kW
        for t in range(T):
            constraints.append(cp.sum(x[:, t]) <= total_max)
        return constraints

    def _ice_production(self, x, devices, T, device_constraints):
        """制冰量约束"""
        constraints = []
        for d, dev_id in enumerate(devices):
            if "ice" in dev_id:
                # 每日总制冰量满足需求
                daily_demand = 50  # kg/day
                production_rate = 15  # kg/kWh
                constraints.append(
                    cp.sum(x[d, :]) >= daily_demand * 1000 / production_rate
                )
        return constraints

    def _temperature_range(self, x, devices, T, strategy_params):
        """温度范围约束"""
        constraints = []
        temp_range = strategy_params.get("constraints", {}).get("temp_range", [22, 28])
        return constraints  # 空调约束由HA直接控制

    def _lighting_constraints(self, x, devices, T, strategy_params):
        """照明约束"""
        constraints = []
        dimming = strategy_params.get("parameters", {}).get("lighting_dimming", 0.8)
        for d, dev_id in enumerate(devices):
            if "light" in dev_id:
                # 营业时间最低亮度
                for t in range(6, 23):
                    constraints.append(x[d, t] >= 400 * dimming * 0.5)
        return constraints

    def _smoothness(self, x, devices, T):
        """功率平滑约束"""
        constraints = []
        max_change = 1000  # 相邻小时功率变化上限(W)
        for d in range(len(devices)):
            for t in range(T - 1):
                constraints.append(cp.abs(x[d, t + 1] - x[d, t]) <= max_change)
        return constraints

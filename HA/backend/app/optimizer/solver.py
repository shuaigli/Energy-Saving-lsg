"""
约束优化求解器 - CVXPY + HiGHS
"""
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
import cvxpy as cp

from app.config import settings
from app.common.logger import setup_logger
from app.optimizer.constraints import ConstraintBuilder
from app.optimizer.strategies import StrategyManager

logger = setup_logger(__name__)


class EnergyOptimizer:
    """能源优化求解器"""

    def __init__(self):
        self.solver_timeout = settings.optimization.solver_timeout
        self.constraint_builder = ConstraintBuilder()
        self.strategy_manager = StrategyManager()

    def solve(
        self,
        predictions: Dict[str, List[float]],
        strategy: str = "balanced",
        device_constraints: Optional[Dict] = None,
    ) -> Dict:
        """
        求解最优设备调度方案

        Args:
            predictions: 设备级24h预测功率 {"device_id": [24个值]}
            strategy: 策略名称 (extreme_saving, balanced, comfort_first)
            device_constraints: 设备约束
        Returns:
            调度方案
        """
        start_time = time.time()

        # 获取策略参数
        strategy_params = self.strategy_manager.get_strategy(strategy)

        # 设备列表
        devices = list(predictions.keys())
        T = 24  # 24小时

        # 构建决策变量
        # x[d, t]: 设备d在小时t的功率 (连续变量)
        x = cp.Variable((len(devices), T), nonneg=True)

        # 目标函数: 最小化电费 + 舒适度惩罚
        electricity_cost = self._build_cost_objective(x, devices, T)
        comfort_penalty = self._build_comfort_penalty(x, predictions, devices, T, strategy_params)

        objective = cp.Minimize(electricity_cost + strategy_params["comfort_weight"] * comfort_penalty)

        # 约束条件
        constraints = self.constraint_builder.build(
            x, devices, T, predictions, device_constraints, strategy_params
        )

        # 求解
        problem = cp.Problem(objective, constraints)
        logger.info(f"优化问题: {len(devices)}设备 × {T}小时, {len(constraints)}个约束")

        try:
            # 尝试使用CLARABEL (支持QP), 备选OSQP
            for solver_name in [cp.CLARABEL, cp.OSQP]:
                try:
                    problem.solve(
                        solver=solver_name,
                        warm_start=settings.optimization.warm_start,
                    )
                    break
                except cp.error.SolverError:
                    continue
            solve_time = time.time() - start_time

            if problem.status in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
                schedule = self._extract_schedule(x, devices, T)
                savings = self._calculate_savings(predictions, schedule, strategy_params)

                logger.info(
                    "优化完成",
                    status=problem.status,
                    solve_time=f"{solve_time:.2f}s",
                    objective=f"{problem.value:.2f}",
                )

                return {
                    "status": "optimal",
                    "strategy": strategy,
                    "schedule": schedule,
                    "savings": savings,
                    "objective_value": float(problem.value) if problem.value else None,
                    "solve_time_seconds": round(solve_time, 2),
                }
            else:
                logger.warning(f"优化未收敛: {problem.status}")
                return self._fallback_greedy(predictions, strategy, devices, T)

        except cp.error.SolverError as e:
            logger.error(f"求解器错误: {e}")
            return self._fallback_greedy(predictions, strategy, devices, T)

    def _build_cost_objective(self, x, devices: List[str], T: int) -> cp.Expression:
        """构建电费成本目标"""
        # 峰谷电价
        peak_hours = [8, 9, 10, 11, 17, 18, 19, 20]
        flat_hours = [12, 13, 14, 15, 16, 21, 22, 23]
        valley_hours = [0, 1, 2, 3, 4, 5, 6, 7]

        cost = 0
        for t in range(T):
            if t in peak_hours:
                price = settings.electricity.peak
            elif t in flat_hours:
                price = settings.electricity.flat
            else:
                price = settings.electricity.valley

            cost += price * cp.sum(x[:, t]) / 1000  # 转换为kWh

        return cost

    def _build_comfort_penalty(
        self, x, predictions: Dict, devices: List[str], T: int, params: Dict
    ) -> cp.Expression:
        """构建舒适度惩罚"""
        penalty = 0
        for d, dev_id in enumerate(devices):
            pred = np.array(predictions.get(dev_id, [0] * T))
            for t in range(T):
                # 偏离预测值的惩罚
                if pred[t] > 0:
                    penalty += cp.square(x[d, t] - pred[t]) / (pred[t] + 1)

        return penalty

    def _extract_schedule(self, x, devices: List[str], T: int) -> Dict:
        """提取调度计划"""
        x_value = x.value
        if x_value is None:
            return {}

        schedule = {}
        for d, dev_id in enumerate(devices):
            schedule[dev_id] = {
                "power_plan": [max(0, round(float(x_value[d, t]), 1)) for t in range(T)],
                "total_kwh": round(float(np.sum(x_value[d, :])) / 1000, 2),
            }
        return schedule

    def _calculate_savings(
        self,
        predictions: Dict,
        schedule: Dict,
        params: Dict,
    ) -> Dict:
        """计算节省量"""
        original_total = 0
        optimized_total = 0

        for dev_id in predictions:
            pred_power = np.sum(predictions[dev_id])
            opt_power = np.sum(schedule.get(dev_id, {}).get("power_plan", [0] * 24))
            original_total += pred_power
            optimized_total += opt_power

        saving_pct = (1 - optimized_total / original_total) * 100 if original_total > 0 else 0
        energy_saved_kwh = (original_total - optimized_total) / 1000

        # 费用换算
        avg_price = (settings.electricity.peak + settings.electricity.flat + settings.electricity.valley) / 3
        money_saved = energy_saved_kwh * avg_price

        return {
            "electricity_saving_pct": round(saving_pct, 1),
            "energy_saved_kwh": round(energy_saved_kwh, 2),
            "money_saved_yuan": round(money_saved, 2),
            "target_saving_pct": params.get("targets", {}).get("electricity_saving_pct", 15),
        }

    def _fallback_greedy(
        self,
        predictions: Dict,
        strategy: str,
        devices: List[str],
        T: int,
    ) -> Dict:
        """贪心降级策略"""
        logger.info("使用贪心降级策略")
        params = self.strategy_manager.get_strategy(strategy)
        schedule = {}

        for dev_id in devices:
            pred = np.array(predictions.get(dev_id, [0] * T))
            # 简单降低功率
            reduction = 1 - params["targets"]["electricity_saving_pct"] / 100
            opt_power = (pred * reduction).tolist()
            schedule[dev_id] = {
                "power_plan": [round(p, 1) for p in opt_power],
                "total_kwh": round(sum(opt_power) / 1000, 2),
            }

        return {
            "status": "fallback_greedy",
            "strategy": strategy,
            "schedule": schedule,
            "savings": {
                "electricity_saving_pct": params["targets"]["electricity_saving_pct"],
                "note": "近似解 (贪心降级)",
            },
            "solve_time_seconds": 0,
            "warning": "求解器未收敛，使用贪心策略",
        }


# 全局实例
optimizer = EnergyOptimizer()

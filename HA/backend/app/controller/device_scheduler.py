"""
设备调度计划执行器 - APScheduler定时任务
"""
from datetime import datetime
from typing import Dict, Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.common.logger import setup_logger
from app.predictor.service import prediction_service
from app.optimizer.service import optimization_service
from app.controller.ha_client import ha_client
from app.controller.valve_controller import valve_controller

logger = setup_logger(__name__)


class DeviceScheduler:
    """设备调度执行器"""

    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=settings.scheduler.timezone)
        self._current_plan: Optional[Dict] = None
        self._active_strategy: str = "balanced"
        self.control_mode = settings.control_mode

    def start(self):
        """启动调度器"""
        # 每日凌晨2点执行: 预测 → 优化 → 下发
        self.scheduler.add_job(
            self.daily_optimization_cycle,
            CronTrigger.from_crontab(settings.scheduler.daily_trigger_cron),
            id="daily_optimization",
            name="每日优化调度",
        )

        # 每小时检查异常
        self.scheduler.add_job(
            self.hourly_health_check,
            CronTrigger(minute=0),
            id="hourly_health",
            name="每小时健康检查",
        )

        # 防长流检查 (每5分钟)
        self.scheduler.add_job(
            self.anti_long_flow_check,
            "interval",
            minutes=5,
            id="anti_long_flow",
            name="防长流检查",
        )

        self.scheduler.start()
        logger.info("设备调度器已启动")

        # 启动时立即执行一次
        self.scheduler.add_job(
            self.daily_optimization_cycle,
            "date",
            run_date=datetime.utcnow(),
            id="initial_run",
        )

    def daily_optimization_cycle(self):
        """每日优化循环: 预测 → 优化 → 下发控制"""
        logger.info("开始每日优化循环...")

        try:
            # 1. 预测
            predictions = prediction_service.predict_24h()
            logger.info("预测完成")

            # 2. 优化
            plan = optimization_service.run_optimization(
                strategy=self._active_strategy,
                predictions=predictions.get("device_predictions"),
            )
            logger.info("优化完成", strategy=self._active_strategy)

            # 3. 下发控制 (根据控制模式)
            if self.control_mode == "simulate":
                logger.info("模拟模式: 不下发控制指令")
            elif self.control_mode == "dry_run":
                logger.info("干运行模式: 仅验证通信")
                self._dry_run_commands(plan)
            elif self.control_mode == "live":
                logger.info("真实模式: 下发控制指令")
                self._execute_plan(plan)

            self._current_plan = plan

        except Exception as e:
            logger.error("每日优化循环失败", error=str(e))

    def _execute_plan(self, plan: Dict):
        """执行调度计划"""
        schedule = plan.get("schedule", {})
        executed = 0

        for device_id, device_plan in schedule.items():
            # 获取设备映射
            ha_entity = self._get_ha_entity(device_id)
            if not ha_entity:
                continue

            power_plan = device_plan.get("power_plan", [])

            # 只执行当前小时的指令
            current_hour = datetime.utcnow().hour
            if current_hour < len(power_plan):
                target_power = power_plan[current_hour]

                if target_power > 0:
                    ha_client.turn_on(ha_entity)
                else:
                    ha_client.turn_off(ha_entity)

                executed += 1

        logger.info(f"控制指令已下发: {executed} 个设备")

    def _dry_run_commands(self, plan: Dict):
        """干运行模式: 验证通信但不执行"""
        if ha_client.health_check():
            logger.info("干运行: HA通信正常")
        else:
            logger.warning("干运行: HA通信异常!")

    def hourly_health_check(self):
        """每小时健康检查"""
        ha_healthy = ha_client.health_check()
        if not ha_healthy:
            logger.warning("HA健康检查失败!")

    def anti_long_flow_check(self):
        """防长流检查"""
        result = valve_controller.anti_long_flow_check()
        for alert in result.get("alerts", []):
            logger.warning(f"长流告警: {alert['valve_id']}")

    def set_strategy(self, strategy: str):
        """切换策略"""
        if strategy in ("extreme_saving", "balanced", "comfort_first"):
            self._active_strategy = strategy
            logger.info(f"策略已切换: {strategy}")
            # 立即重新优化
            self.daily_optimization_cycle()
        else:
            raise ValueError(f"无效策略: {strategy}")

    def get_status(self) -> Dict:
        """获取调度器状态"""
        return {
            "active_strategy": self._active_strategy,
            "control_mode": self.control_mode,
            "current_plan": self._current_plan,
            "scheduler_running": self.scheduler.running,
        }

    def shutdown(self):
        """关闭调度器"""
        self.scheduler.shutdown(wait=False)
        logger.info("设备调度器已关闭")

    @staticmethod
    def _get_ha_entity(device_id: str) -> Optional[str]:
        """获取HA实体ID映射"""
        mapping = {
            "ice_maker_01": "switch.ice_maker_01",
            "ac_01": "climate.ac_01",
            "ac_02": "climate.ac_02",
            "lighting_01": "light.lighting_01",
            "boiler_01": "switch.boiler_01",
            "water_valve_main": "valve.water_valve_main",
            "water_valve_ice": "valve.water_valve_ice",
        }
        return mapping.get(device_id)

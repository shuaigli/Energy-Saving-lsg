"""
优化调度服务
"""
from typing import Dict, Optional

from app.config import settings
from app.common.logger import setup_logger
from app.optimizer.solver import optimizer
from app.optimizer.strategies import strategy_manager
from app.predictor.service import prediction_service

logger = setup_logger(__name__)


class OptimizationService:
    """优化调度服务"""

    def run_optimization(
        self,
        strategy: str = "balanced",
        predictions: Optional[Dict] = None,
    ) -> Dict:
        """
        执行优化调度

        Args:
            strategy: 策略名称
            predictions: 预测数据 (None则自动获取)
        Returns:
            调度方案
        """
        logger.info(f"开始优化: 策略={strategy}")

        # 获取预测
        if predictions is None:
            pred_result = prediction_service.predict_24h()
            predictions = {}
            if "device_predictions" in pred_result:
                for dev_id, pred in pred_result["device_predictions"].items():
                    predictions[dev_id] = pred.get("predictions", [0] * 24)

        if not predictions:
            logger.warning("无预测数据，使用默认值")
            # 使用模拟预测
            pred_result = prediction_service._generate_mock_prediction()
            predictions = {"total": pred_result["total_power_prediction"]}

        # 求解
        result = optimizer.solve(
            predictions=predictions,
            strategy=strategy,
        )

        # 添加元信息
        result["strategy_name"] = strategy_manager.get_strategy(strategy)["name"]
        result["generated_at"] = __import__("datetime").datetime.utcnow().isoformat()

        logger.info(
            "优化完成",
            strategy=strategy,
            status=result.get("status"),
            saving_pct=result.get("savings", {}).get("electricity_saving_pct"),
        )

        return result

    def compare_strategies(self) -> Dict:
        """对比三套策略"""
        results = {}
        for strategy in ["extreme_saving", "balanced", "comfort_first"]:
            results[strategy] = self.run_optimization(strategy=strategy)

        return {
            "comparison": results,
            "recommendation": "balanced",
            "generated_at": __import__("datetime").datetime.utcnow().isoformat(),
        }


# 全局实例
optimization_service = OptimizationService()

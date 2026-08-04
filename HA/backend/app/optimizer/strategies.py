"""
三套省电省水策略参数化生成
"""
from pathlib import Path
from typing import Dict

import yaml

from app.common.logger import setup_logger

logger = setup_logger(__name__)


class StrategyManager:
    """策略管理器"""

    DEFAULT_STRATEGIES = {
        "extreme_saving": {
            "name": "极致省电",
            "comfort_weight": 0.1,
            "parameters": {
                "temp_offset_c": 2.0,
                "lighting_dimming": 0.6,
                "ice_offpeak_ratio": 0.9,
                "boiler_preheat_margin": 0.1,
            },
            "targets": {
                "electricity_saving_pct": 25,
                "water_saving_pct": 20,
            },
            "constraints": {
                "temp_range": [24, 28],
            },
        },
        "balanced": {
            "name": "平衡推荐",
            "comfort_weight": 0.5,
            "parameters": {
                "temp_offset_c": 1.0,
                "lighting_dimming": 0.8,
                "ice_offpeak_ratio": 0.7,
                "boiler_preheat_margin": 0.2,
            },
            "targets": {
                "electricity_saving_pct": 18,
                "water_saving_pct": 12,
            },
            "constraints": {
                "temp_range": [23, 27],
            },
        },
        "comfort_first": {
            "name": "舒适优先",
            "comfort_weight": 0.9,
            "parameters": {
                "temp_offset_c": 0.5,
                "lighting_dimming": 1.0,
                "ice_offpeak_ratio": 0.5,
                "boiler_preheat_margin": 0.3,
            },
            "targets": {
                "electricity_saving_pct": 10,
                "water_saving_pct": 5,
            },
            "constraints": {
                "temp_range": [22, 26],
            },
        },
    }

    def __init__(self, config_path: str = "config/strategies.yaml"):
        self.strategies = self.DEFAULT_STRATEGIES.copy()
        self._load_config(config_path)

    def _load_config(self, config_path: str):
        """从YAML加载策略配置"""
        path = Path(config_path)
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                if config and "strategies" in config:
                    for key, params in config["strategies"].items():
                        if key in self.strategies:
                            # 合并参数
                            self.strategies[key].update({
                                "name": params.get("name", self.strategies[key]["name"]),
                                "comfort_weight": params["parameters"]["comfort_weight"],
                                "parameters": params["parameters"],
                                "targets": params["targets"],
                                "constraints": params.get("constraints", {}),
                            })
                logger.info("策略配置已加载", path=str(path))
            except Exception as e:
                logger.warning("策略配置加载失败，使用默认值", error=str(e))

    def get_strategy(self, name: str = "balanced") -> Dict:
        """获取策略参数"""
        return self.strategies.get(name, self.strategies["balanced"])

    def list_strategies(self) -> Dict:
        """列出所有策略"""
        return {
            key: {
                "name": val["name"],
                "targets": val["targets"],
                "description": self._get_description(key),
            }
            for key, val in self.strategies.items()
        }

    @staticmethod
    def _get_description(key: str) -> str:
        descriptions = {
            "extreme_saving": "最大化降低电费和水费，可能略微影响舒适度",
            "balanced": "兼顾省电省水与舒适体验，推荐日常使用",
            "comfort_first": "在保持最佳舒适度的前提下适度节能",
        }
        return descriptions.get(key, "")


# 全局实例
strategy_manager = StrategyManager()

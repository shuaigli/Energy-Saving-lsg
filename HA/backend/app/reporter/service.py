"""
省钱省水报告��成服务
"""
from datetime import datetime, timedelta
from typing import Dict, Optional

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


class ReportService:
    """报告生成服务"""

    def generate_report(
        self,
        report_type: str = "daily",
        date: Optional[str] = None,
    ) -> Dict:
        """
        生成省钱省水报告

        Args:
            report_type: daily, weekly, monthly
            date: 报告日期 (默认今天)
        """
        if date:
            report_date = datetime.fromisoformat(date)
        else:
            report_date = datetime.utcnow()

        # 模拟数据 (实际从InfluxDB查询)
        if report_type == "daily":
            data = self._generate_daily_report(report_date)
        elif report_type == "weekly":
            data = self._generate_weekly_report(report_date)
        elif report_type == "monthly":
            data = self._generate_monthly_report(report_date)
        else:
            raise ValueError(f"无效报告类型: {report_type}")

        return data

    def _generate_daily_report(self, date: datetime) -> Dict:
        """日报"""
        # 模拟数据
        electricity_saved = 15.2  # kWh
        water_saved = 0.8  # m³
        electricity_cost = electricity_saved * 0.8  # 均价
        water_cost = water_saved * settings.water_price.commercial

        return {
            "report_type": "daily",
            "date": date.strftime("%Y-%m-%d"),
            "generated_at": datetime.utcnow().isoformat(),
            "savings": {
                "electricity": {
                    "kwh_saved": electricity_saved,
                    "cost_saved_yuan": round(electricity_cost, 2),
                    "saving_pct": 18.5,
                },
                "water": {
                    "kl_saved": water_saved,
                    "cost_saved_yuan": round(water_cost, 2),
                    "saving_pct": 12.0,
                },
                "total_money_saved_yuan": round(electricity_cost + water_cost, 2),
            },
            "equivalents": {
                "milk_tea_cups": round(
                    (electricity_cost + water_cost) / settings.equivalents.milk_tea_price, 1
                ),
                "carbon_reduced_kg": round(
                    electricity_saved * settings.equivalents.carbon_per_kwh, 2
                ),
            },
            "device_ranking": [
                {"device": "大厅空调", "saved_kwh": 6.5, "contribution_pct": 42.8},
                {"device": "制冰机", "saved_kwh": 4.2, "contribution_pct": 27.6},
                {"device": "后厨空调", "saved_kwh": 2.8, "contribution_pct": 18.4},
                {"device": "开水器", "saved_kwh": 1.1, "contribution_pct": 7.2},
                {"device": "大厅照明", "saved_kwh": 0.6, "contribution_pct": 4.0},
            ],
            "strategy_used": "balanced",
        }

    def _generate_weekly_report(self, date: datetime) -> Dict:
        """周报"""
        daily_data = []
        for i in range(7):
            d = date - timedelta(days=6 - i)
            daily_data.append({
                "date": d.strftime("%Y-%m-%d"),
                "electricity_saved_kwh": round(14 + i * 0.5, 1),
                "water_saved_kl": round(0.7 + i * 0.05, 2),
                "money_saved_yuan": round(16 + i * 0.5, 1),
            })

        total_electricity = sum(d["electricity_saved_kwh"] for d in daily_data)
        total_water = sum(d["water_saved_kl"] for d in daily_data)
        total_money = sum(d["money_saved_yuan"] for d in daily_data)

        return {
            "report_type": "weekly",
            "week_start": (date - timedelta(days=6)).strftime("%Y-%m-%d"),
            "week_end": date.strftime("%Y-%m-%d"),
            "generated_at": datetime.utcnow().isoformat(),
            "daily_breakdown": daily_data,
            "totals": {
                "electricity_saved_kwh": round(total_electricity, 1),
                "water_saved_kl": round(total_water, 2),
                "money_saved_yuan": round(total_money, 1),
            },
            "equivalents": {
                "milk_tea_cups": round(total_money / settings.equivalents.milk_tea_price, 1),
                "carbon_reduced_kg": round(
                    total_electricity * settings.equivalents.carbon_per_kwh, 2
                ),
            },
            "comparison": {
                "vs_last_week_pct": 5.2,
                "trend": "improving",
            },
        }

    def _generate_monthly_report(self, date: datetime) -> Dict:
        """月报"""
        total_electricity = 450
        total_water = 22
        total_money = total_electricity * 0.8 + total_water * settings.water_price.commercial

        return {
            "report_type": "monthly",
            "month": date.strftime("%Y-%m"),
            "generated_at": datetime.utcnow().isoformat(),
            "totals": {
                "electricity_saved_kwh": total_electricity,
                "water_saved_kl": total_water,
                "money_saved_yuan": round(total_money, 1),
                "electricity_bill_reduction_pct": 20.3,
                "water_bill_reduction_pct": 15.8,
            },
            "equivalents": {
                "milk_tea_cups": round(total_money / settings.equivalents.milk_tea_price, 1),
                "carbon_reduced_kg": round(
                    total_electricity * settings.equivalents.carbon_per_kwh, 2
                ),
                "trees_equivalent": round(
                    total_electricity * settings.equivalents.carbon_per_kwh / 21.7, 1
                ),
            },
            "strategy_breakdown": {
                "extreme_saving_days": 5,
                "balanced_days": 18,
                "comfort_first_days": 7,
            },
            "recommendations": [
                "制冰机错峰策略效果显著，建议保持",
                "空调温度可再优化0.5°C，预计额外省电3%",
                "建议关注周末客流波动，动态调整策略",
            ],
        }

    def get_latest_report(self) -> Dict:
        """获取最新报告"""
        return self.generate_report("daily")


# 全局实例
report_service = ReportService()

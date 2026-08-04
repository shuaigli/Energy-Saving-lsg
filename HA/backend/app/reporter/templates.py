"""
报告模板
"""
from datetime import datetime
from typing import Dict


def daily_report_template(data: Dict) -> str:
    """日报模板"""
    s = data["savings"]
    e = data["equivalents"]
    return f"""
╔═══════════════════════════════════╗
║   智慧小店 每日省电省水报告       ║
║   {data['date']}                    ║
╠═══════════════════════════════════╣
║ 📊 今日节省                       ║
║   省电: {s['electricity']['kwh_saved']} kWh (↓{s['electricity']['saving_pct']}%)  ║
║   省水: {s['water']['kl_saved']} m³ (↓{s['water']['saving_pct']}%)   ║
║   省钱: ¥{s['total_money_saved_yuan']}               ║
╠═══════════════════════════════════╣
║ 🧋 等值换算                       ║
║   省了 {e['milk_tea_cups']} 杯奶茶            ║
║   减排 {e['carbon_reduced_kg']} kg CO₂          ║
╠═══════════════════════════════════╣
║ 📋 当前策略: {data['strategy_used']}              ║
╚═══════════════════════════════════╝
"""


def weekly_report_template(data: Dict) -> str:
    """周报模板"""
    t = data["totals"]
    e = data["equivalents"]
    return f"""
╔═══════════════════════════════════╗
║   智慧小店 每周省电省水报告       ║
║   {data['week_start']} ~ {data['week_end']}  ║
╠═══════════════════════════════════╣
║ 📊 本周总计                       ║
║   省电: {t['electricity_saved_kwh']} kWh        ║
║   省水: {t['water_saved_kl']} m³              ║
║   省钱: ¥{t['money_saved_yuan']}               ║
╠═══════════════════════════════════╣
║ 🧋 省了 {e['milk_tea_cups']} 杯奶茶            ║
║ 🌳 减排 {e['carbon_reduced_kg']} kg CO₂          ║
╠═══════════════════════════════════╣
║ 📈 环比上周: +{data['comparison']['vs_last_week_pct']}%             ║
╚═══════════════════════════════════╝
"""

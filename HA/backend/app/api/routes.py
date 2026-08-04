"""
API 路由定义
"""
from datetime import datetime, timedelta
from typing import Dict, List

from fastapi import APIRouter, HTTPException, Query

from app.api.schemas import (
    PredictionRequest,
    OptimizationRequest,
    DeviceCommand,
    ReportRequest,
)
from app.predictor.service import prediction_service
from app.optimizer.service import optimization_service
from app.optimizer.strategies import strategy_manager
from app.controller.service import control_service
from app.anomaly.detector import anomaly_detector
from app.reporter.service import report_service
from app.common.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()


# ==================== 预测 ====================
@router.post("/prediction")
async def predict(request: PredictionRequest):
    """预测未来24小时用电/用水"""
    try:
        result = prediction_service.predict_24h(device_ids=request.device_ids)
        return result
    except Exception as e:
        logger.error("预测失败", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/prediction")
async def get_prediction(device_ids: str = None):
    """获取最新预测"""
    ids = device_ids.split(",") if device_ids else None
    return prediction_service.predict_24h(device_ids=ids)


# ==================== 优化 ====================
@router.post("/optimize")
async def optimize(request: OptimizationRequest):
    """执行优化调度"""
    try:
        result = optimization_service.run_optimization(strategy=request.strategy)
        return result
    except Exception as e:
        logger.error("优化失败", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/optimize/compare")
async def compare_strategies():
    """对比三套策略"""
    return optimization_service.compare_strategies()


# ==================== 策略 ====================
@router.get("/strategies")
async def list_strategies():
    """获取策略列表"""
    return strategy_manager.list_strategies()


@router.get("/strategies/{strategy_name}")
async def get_strategy(strategy_name: str):
    """获取策略详情"""
    strategy = strategy_manager.get_strategy(strategy_name)
    if not strategy:
        raise HTTPException(status_code=404, detail="策略不存在")
    return strategy


# ==================== 设备控制 ====================
@router.get("/devices")
async def list_devices():
    """获取设备状态列表"""
    return control_service.get_device_status()


@router.post("/devices/control")
async def control_device(command: DeviceCommand):
    """控制设备"""
    result = control_service.control_device(
        command.device_id,
        command.action,
        command.params,
    )
    return result


@router.post("/devices/emergency-shutoff")
async def emergency_shutoff(reason: str = "manual"):
    """紧急关阀"""
    return control_service.emergency_shutoff(reason)


# ==================== 异常检测 ====================
@router.get("/anomalies")
async def get_anomalies(
    hours: int = Query(default=24, ge=1, le=168),
    severity: str = None,
):
    """获取异常列表"""
    return anomaly_detector.get_recent_anomalies(hours=hours, severity=severity)


@router.get("/anomalies/stats")
async def get_anomaly_stats():
    """获取异常统计"""
    return anomaly_detector.get_stats()


# ==================== 报告 ====================
@router.post("/reports")
async def generate_report(request: ReportRequest):
    """生成省钱省水报告"""
    return report_service.generate_report(
        report_type=request.report_type,
        date=request.date,
    )


@router.get("/reports/latest")
async def get_latest_report():
    """获取最新报告"""
    return report_service.get_latest_report()


# ==================== 系统 ====================
@router.get("/status")
async def system_status():
    """系统状态"""
    return {
        "status": "running",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "运行中",
    }


@router.get("/dashboard")
async def dashboard():
    """仪表盘数据"""
    return {
        "today_savings": {
            "electricity_kwh": 15.2,
            "water_kl": 0.8,
            "money_yuan": 18.5,
            "milk_tea_equivalent": 1.2,
        },
        "active_strategy": "balanced",
        "device_count": 8,
        "alert_count": 0,
        "prediction_accuracy": "94.2%",
    }

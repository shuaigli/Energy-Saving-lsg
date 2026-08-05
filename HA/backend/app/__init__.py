"""
智慧小店 AI省电省水系统 - FastAPI 主入口
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("启动智慧小店AI省电省水系统...")
    logger.info(f"控制模式: {settings.control_mode}")

    # 延迟导入，避免循环依赖
    try:
        from app.controller.device_scheduler import DeviceScheduler
        scheduler = DeviceScheduler()
        scheduler.start()
    except Exception as e:
        logger.warning(f"设备调度器启动失败 (非致命): {e}")

    # 数据采集服务（MQTT → InfluxDB）。需先连接 MQTT，再启动订阅与批量写入。
    try:
        from app.common.mqtt import mqtt_client
        from app.collector.service import collector
        mqtt_client.connect()
        collector.start()
    except Exception as e:
        logger.warning(f"数据采集服务启动失败 (非致命): {e}")

    yield

    logger.info("系统正在关闭...")


app = FastAPI(
    title="智慧小店 AI省电省水系统",
    version="1.0.0",
    description="智能用电用水管理与优化平台",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 登录认证中间件 ====================
# 保护 /api/v1 下除白名单外的接口：请求需携带有效 Bearer token
# 白名单：登录接口、健康检查等无需认证的路径
_AUTH_WHITELIST = {
    "/api/v1/auth/login",
    "/api/v1/auth/logout",
}


@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # 仅拦截 /api/v1 下的请求
    path = request.url.path
    if path.startswith("/api/v1") and path not in _AUTH_WHITELIST:
        authorization = request.headers.get("Authorization", "")
        token = ""
        if authorization.startswith("Bearer "):
            token = authorization[len("Bearer "):].strip()

        if not token:
            return JSONResponse(status_code=401, content={"detail": "未登录或登录已过期"})

        # 延迟导入避免循环
        from app.auth.service import auth_service
        if not auth_service.verify(token):
            return JSONResponse(status_code=401, content={"detail": "未登录或登录已过期"})

    return await call_next(request)


# 注意: 路由在 app.api.routes 中通过 router 定义
# 这里只创建 app 实例, routes 在 main.py 启动时通过 include_router 注册
# 避免在模块导入阶段触发大量依赖加载


@app.get("/")
async def root():
    return {
        "service": "智慧小店AI省电省水系统",
        "version": "1.0.0",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}

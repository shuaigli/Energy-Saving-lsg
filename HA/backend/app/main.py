"""
FastAPI 主入口模块
"""
from app.__init__ import app
from app.api.routes import router

# 注册路由
app.include_router(router, prefix="/api/v1")

__all__ = ["app"]

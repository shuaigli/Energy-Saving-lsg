"""
FastAPI 主入口模块
"""
from app.__init__ import app
from app.api.routes import router
from app.api.auth_routes import router as auth_router

# 注册路由
app.include_router(router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")

__all__ = ["app"]

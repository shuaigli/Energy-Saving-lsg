"""
登录认证路由
"""
from fastapi import APIRouter, HTTPException, Header

from app.api.schemas import LoginRequest, LoginResponse
from app.auth.service import auth_service, require_auth
from app.common.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """登录，返回 token"""
    result = auth_service.login(request.username, request.password)
    if not result:
        raise HTTPException(status_code=401, detail="账号或密码错误")
    return result


@router.post("/logout")
async def logout(authorization: str = Header(default="")):
    """注销，使 token 失效"""
    token = authorization[len("Bearer "):].strip() if authorization.startswith("Bearer ") else ""
    auth_service.logout(token)
    return {"success": True}


@router.get("/verify")
async def verify(authorization: str = Header(default="")):
    """校验 token 是否有效"""
    username = require_auth(authorization)
    return {"valid": True, "username": username}

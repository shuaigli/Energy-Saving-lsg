"""
登录认证服务 - 账号密码校验 + Token 管理（Redis 存储）
"""
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional

from fastapi import Header, HTTPException

from app.config import settings
from app.common.logger import setup_logger

logger = setup_logger(__name__)

# Redis key 前缀
_TOKEN_KEY_PREFIX = "auth_token:"


def _get_redis():
    """延迟获取 Redis 连接（避免 import 循环）"""
    import redis
    return redis.Redis.from_url(settings.redis.url, decode_responses=True)


class AuthService:
    """登录认证服务"""

    def login(self, username: str, password: str) -> Optional[Dict]:
        """
        校验账号密码，成功返回 token 信息，失败返回 None
        """
        # 校验凭据（从配置读取，支持环境变量覆盖）
        if username != settings.auth.username or password != settings.auth.password:
            logger.warning("登录失败：账号或密码错误", username=username)
            return None

        # 生成 token
        token = secrets.token_hex(32)
        ttl_seconds = settings.auth.token_ttl_hours * 3600

        # 存入 Redis
        try:
            r = _get_redis()
            r.setex(
                f"{_TOKEN_KEY_PREFIX}{token}",
                ttl_seconds,
                username,
            )
        except Exception as e:
            logger.error("Token 写入 Redis 失败", error=str(e))
            raise HTTPException(status_code=500, detail="认证服务异常")

        logger.info("登录成功", username=username)
        return {
            "token": token,
            "username": username,
            "expires_in": ttl_seconds,
            "token_type": "Bearer",
        }

    def verify(self, token: str) -> Optional[str]:
        """
        校验 token 有效性，返回关联的 username，无效返回 None
        """
        if not token:
            return None
        try:
            r = _get_redis()
            username = r.get(f"{_TOKEN_KEY_PREFIX}{token}")
            return username
        except Exception as e:
            logger.error("Token 校验异常", error=str(e))
            return None

    def logout(self, token: str) -> bool:
        """注销 token"""
        if not token:
            return False
        try:
            r = _get_redis()
            r.delete(f"{_TOKEN_KEY_PREFIX}{token}")
            return True
        except Exception:
            return False


# 全局单例
auth_service = AuthService()


def verify_token(token: str) -> Optional[str]:
    """验证 Bearer token，返回 username"""
    return auth_service.verify(token)


def require_auth(authorization: Optional[str] = Header(default=None)):
    """
    FastAPI 依赖：校验 Authorization: Bearer <token>
    无效则抛 401，有效则返回 username
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录或登录已过期")

    token = authorization[len("Bearer "):].strip()
    username = auth_service.verify(token)
    if not username:
        raise HTTPException(status_code=401, detail="未登录或登录已过期")

    return username

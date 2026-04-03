from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.utils.db_session import get_db
from backend.app.services.auth_service import AuthService
from backend.app.schemas.user import UserRegister, UserLogin, TokenResponse, RefreshTokenRequest
from backend.app.core.security import decode_token
from backend.app.utils.redis_client import get_redis
import redis.asyncio as redis

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: AsyncSession = Depends(get_db)):
    print(f"Received password length: {len(user_data.password)}")
    print(f"Received password bytes: {user_data.password.encode('utf-8')}")
    """
    用户注册，注册成功后自动登录并返回 token
    """
    service = AuthService(db)
    try:
        new_user = await service.register(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 注册成功，生成 token
    tokens = service.create_tokens(new_user.id, new_user.username, new_user.role)
    return tokens


@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    用户登录，返回 access_token 和 refresh_token
    """
    service = AuthService(db)
    user = await service.authenticate(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    tokens = service.create_tokens(user.id, user.username, user.role)
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_data: RefreshTokenRequest, redis_client: redis.Redis = Depends(get_redis)):
    """
    使用 refresh_token 换取新的 access_token
    """
    payload = decode_token(refresh_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="无效的 refresh_token")

    # 检查 Redis 黑名单（如果用户登出过，该 token 会被加入黑名单）
    token_key = f"blacklist:refresh:{refresh_data.refresh_token}"
    if await redis_client.exists(token_key):
        raise HTTPException(status_code=401, detail="该 token 已失效")

    user_id = payload.get("sub")
    username = payload.get("username")
    role = payload.get("role")
    if not user_id or not username:
        raise HTTPException(status_code=401, detail="token 数据不完整")

    # 生成新 token
    service = AuthService(db=None)  # 这里不需要 db 操作，仅调用静态方法
    new_tokens = service.create_tokens(int(user_id), username, role)
    return new_tokens


@router.post("/logout")
async def logout(refresh_data: RefreshTokenRequest, redis_client: redis.Redis = Depends(get_redis)):
    """
    登出：将 refresh_token 加入黑名单，使其无法再刷新
    """
    # 获取 token 的过期时间，计算剩余有效期，存入 Redis 黑名单
    payload = decode_token(refresh_data.refresh_token)
    if payload and payload.get("type") == "refresh":
        exp = payload.get("exp")
        if exp:
            import time
            ttl = max(0, int(exp - time.time()))
            if ttl > 0:
                token_key = f"blacklist:refresh:{refresh_data.refresh_token}"
                await redis_client.setex(token_key, ttl, "1")
    return {"msg": "登出成功"}
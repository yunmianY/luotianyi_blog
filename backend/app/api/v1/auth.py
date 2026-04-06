from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.db_session import get_db
from app.services.auth_service import AuthService
from app.schemas.user import UserRegister, UserLogin, TokenResponse, RefreshTokenRequest
from app.core.security import decode_token
from app.utils.redis_client import get_redis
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


# ---------- 用户管理接口 ----------
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserOut, UserCreate, UserUpdate, UserStatusUpdate
from fastapi import Query

@router.get("/users", response_model=list[UserOut])
async def get_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户列表（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    users, _ = await service.get_users(page, size)
    return [UserOut.model_validate(user) for user in users]

@router.get("/users/{user_id}", response_model=UserOut)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户详情（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    user = await service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserOut.model_validate(user)

@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    创建用户（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    try:
        user = await service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return UserOut.model_validate(user)

@router.put("/users/{user_id}", response_model=UserOut)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户信息（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    user = await service.update_user(user_id, user_data)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return UserOut.model_validate(user)

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    删除用户（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    deleted = await service.delete_user(user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="用户不存在")

@router.patch("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户状态（仅管理员）
    """
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足")
    service = AuthService(db)
    user = await service.update_user_status(user_id, status_data.status)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {"msg": "状态更新成功"}

@router.post("/avatar")
async def upload_avatar(
    request: Request,
    avatar: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    上传用户头像
    """
    import os
    import uuid
    from PIL import Image
    
    # 1. 验证文件类型
    if not avatar.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片文件")
    
    # 2. 验证文件大小
    content = await avatar.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过 5MB")
    
    # 3. 验证文件扩展名
    file_ext = os.path.splitext(avatar.filename)[1].lower()
    if file_ext not in ['.jpg', '.jpeg', '.png', '.gif']:
        raise HTTPException(status_code=400, detail="只支持 jpg/png/gif 格式")
    
    # 4. 保存文件
    AVATAR_DIR = "static/avatars"
    os.makedirs(AVATAR_DIR, exist_ok=True)
    
    file_name = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(AVATAR_DIR, file_name)
    
    await avatar.seek(0)
    with open(file_path, "wb") as buffer:
        import shutil
        shutil.copyfileobj(avatar.file, buffer)
    
    # 5. 生成缩略图
    thumb_name = f"thumb_{file_name}"
    thumb_path = os.path.join(AVATAR_DIR, thumb_name)
    try:
        with Image.open(file_path) as img:
            img.thumbnail((200, 200))
            img.save(thumb_path)
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"生成缩略图失败: {str(e)}")
    
    # 6. 获取完整 URL
    base_url = str(request.base_url).rstrip('/')
    avatar_url = f"{base_url}/static/avatars/{file_name}"
    
    # 7. 更新用户头像
    service = AuthService(db)
    user = await service.update_user_avatar(current_user.id, avatar_url)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {"avatar_url": avatar_url}
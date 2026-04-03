from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.app.models.user import User, UserStatus
from backend.app.schemas.user import UserRegister, UserOut
from backend.app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from datetime import timedelta
from backend.app.config import settings


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, user_data: UserRegister) -> UserOut:
        """注册新用户"""
        # 检查用户名或邮箱是否已存在
        stmt = select(User).where(
            (User.username == user_data.username) | (User.email == user_data.email)
        )
        result = await self.db.execute(stmt)
        existing = result.scalar_one_or_none()
        if existing:
            raise ValueError("用户名或邮箱已被注册")

        # 创建用户
        hashed_pw = get_password_hash(user_data.password)
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hashed_pw,
            role="user",  # 默认普通用户
            status="active"
        )
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        return UserOut.model_validate(new_user)

    async def authenticate(self, username: str, password: str) -> User | None:
        """验证用户名密码，返回用户对象或 None"""
        stmt = select(User).where(User.username == username, User.status == UserStatus.ACTIVE)
        result = await self.db.execute(stmt)
        user = result.scalar_one_or_none()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    def create_tokens(user_id: int, username: str, role: str) -> dict:
        """生成 access 和 refresh token"""
        access_token = create_access_token(
            data={"sub": str(user_id), "username": username, "role": role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user_id), "username": username, "role": role}
        )
        return {"access_token": access_token, "refresh_token": refresh_token}
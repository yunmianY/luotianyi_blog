from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, UserStatus
from app.schemas.user import UserRegister, UserOut
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from datetime import timedelta
from app.config import settings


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

    async def get_users(self, page: int = 1, size: int = 10):
        """获取用户列表"""
        from sqlalchemy import func
        offset = (page - 1) * size
        stmt = select(User).order_by(User.created_at.desc())
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()
        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        users = result.scalars().all()
        return users, total

    async def get_user_by_id(self, user_id: int):
        """根据 ID 获取用户详情"""
        stmt = select(User).where(User.id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, user_data):
        """创建新用户"""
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
            role=user_data.role or "user",
            status="active"
        )
        self.db.add(new_user)
        await self.db.commit()
        await self.db.refresh(new_user)
        return new_user

    async def update_user(self, user_id: int, user_data):
        """更新用户信息"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return None

        update_data = user_data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

        for key, value in update_data.items():
            setattr(user, key, value)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete_user(self, user_id: int):
        """删除用户"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        await self.db.delete(user)
        await self.db.commit()
        return True

    async def update_user_status(self, user_id: int, status: str):
        """更新用户状态"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return None

        user.status = status
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update_user_avatar(self, user_id: int, avatar_url: str):
        """更新用户头像"""
        user = await self.get_user_by_id(user_id)
        if not user:
            return None

        user.avatar_url = avatar_url
        await self.db.commit()
        await self.db.refresh(user)
        return user
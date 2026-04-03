好的，我将按照你提供的设计文档，**分步实现这个项目**。今天我们先完成 **第一阶段：搭建后端基础框架 + 实现用户认证模块（注册、登录、JWT）**。这是一个完整可运行的小模块，后面可以在此基础上逐步添加文章、音乐、AI 等功能。

## 🧭 项目实现步骤规划（全貌）

1. **后端基础与用户认证**（当前步骤）  
   - 初始化项目目录，配置 FastAPI、SQLAlchemy、Redis  
   - 实现用户模型、JWT 生成/验证、注册/登录 API  
   - 使用 Docker Compose 启动 MySQL、Redis  

2. **前台基础与文章模块**  
   - 搭建 Vue3 + Vite 前台框架  
   - 实现文章列表、详情、Markdown 渲染  

3. **后台管理基础**  
   - 搭建后台布局、路由守卫  
   - 实现文章管理（CRUD）  

4. **AI 集成**  
   - 接入 Chroma + LangChain，实现 RAG 问答助手  
   - 实现文章自动摘要、标签推荐  

5. **音乐、图库、评论模块**  
   - 按照设计文档补充剩余功能  

6. **性能优化与部署**  

---

## 📦 第一步：搭建后端基础 + 用户认证模块

我们将严格按照设计文档中的目录结构创建文件。**所有代码均已包含详细注释**，你可以直接复制使用。

### 1. 创建项目根目录和后端目录

```bash
mkdir luotianyi-blog
cd luotianyi-blog
mkdir -p backend/app/{api/v1,core,models,schemas,services,utils}
mkdir backend/migrations backend/tests
```

### 2. 后端依赖文件 `backend/requirements.txt`

```text
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
aiomysql==0.2.0
pymysql==1.1.0
alembic==1.12.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pydantic==2.5.0
pydantic-settings==2.1.0
redis==5.0.1
python-dotenv==1.0.0
```

### 3. 环境变量模板 `backend/.env.example`

```env
# 数据库
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=luotianyi

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 4. 配置管理 `backend/app/config.py`

```python
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    # 数据库
    DB_HOST: str = Field("localhost", env="DB_HOST")
    DB_PORT: int = Field(3306, env="DB_PORT")
    DB_USER: str = Field("root", env="DB_USER")
    DB_PASSWORD: str = Field("", env="DB_PASSWORD")
    DB_NAME: str = Field("luotianyi", env="DB_NAME")
    
    @property
    def DATABASE_URL(self) -> str:
        # 使用 aiomysql 异步驱动
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # Redis
    REDIS_HOST: str = Field("localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(6379, env="REDIS_PORT")
    REDIS_DB: int = Field(0, env="REDIS_DB")
    
    # JWT
    SECRET_KEY: str = Field("change_this_in_production", env="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### 5. 数据库会话管理 `backend/app/utils/db_session.py`

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from backend.app.config import settings

# 创建异步引擎
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,               # 开发时打印SQL，生产环境改为False
    future=True,
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db() -> AsyncSession:
    """依赖注入：获取数据库会话"""
    async with AsyncSessionLocal() as session:
        yield session
```

### 6. Redis 客户端 `backend/app/utils/redis_client.py`

```python
import redis.asyncio as redis
from backend.app.config import settings

# 创建 Redis 连接池
redis_pool = redis.ConnectionPool(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True
)

async def get_redis() -> redis.Redis:
    """依赖注入：获取 Redis 客户端"""
    return redis.Redis(connection_pool=redis_pool)
```

### 7. 用户模型 `backend/app/models/user.py`

```python
from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    EDITOR = "editor"
    USER = "user"

class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    BANNED = "banned"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.USER)
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

### 8. 安全工具 `backend/app/core/security.py`

```python
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
from backend.app.config import settings

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证明文密码与哈希是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """对明文密码进行哈希"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """创建短期访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(data: dict) -> str:
    """创建长期刷新令牌"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> dict | None:
    """解码并验证 JWT，返回 payload，失败返回 None"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
```

### 9. Pydantic 模型（请求/响应）`backend/app/schemas/user.py`

```python
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from backend.app.models.user import UserRole

# ---------- 请求模型 ----------
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# ---------- 响应模型 ----------
class UserOut(BaseModel):
    id: int
    username: str
    email: str
    avatar_url: Optional[str] = None
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True   # 允许从 ORM 对象转换

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
```

### 10. 用户服务（业务逻辑）`backend/app/services/auth_service.py`

```python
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
            role="user",        # 默认普通用户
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
```

### 11. 认证相关 API 路由 `backend/app/api/v1/auth.py`

```python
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
```

### 12. 依赖注入（获取当前用户）`backend/app/dependencies.py`

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.app.core.security import decode_token
from backend.app.utils.db_session import get_db
from backend.app.models.user import User

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """从请求头提取 JWT，验证并返回当前用户对象"""
    token = credentials.credentials
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="令牌缺少用户标识")
    
    # 查询用户是否存在且状态正常
    stmt = select(User).where(User.id == int(user_id), User.status == "active")
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在或已被封禁")
    
    return user

async def get_current_active_superuser(current_user: User = Depends(get_current_user)) -> User:
    """仅超级管理员可访问的依赖"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="权限不足，需要管理员权限")
    return current_user
```

### 13. FastAPI 应用入口 `backend/app/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.v1 import auth
from backend.app.utils.db_session import engine
from backend.app.models.user import Base  # 导入所有模型，确保元数据注册

# 创建数据库表（开发环境使用，生产应使用 Alembic 迁移）
async def init_db():
    async with engine.begin() as conn:
        # 注意：create_all 不会覆盖已有表，但会检查模型是否匹配
        await conn.run_sync(Base.metadata.create_all)

app = FastAPI(
    title="洛天依博客 API",
    description="天依云间 - 主题博客后端",
    version="0.1.0"
)

# CORS 配置，允许前端域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # 开发环境 Vue 默认端口
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    await init_db()
    # 可在此处初始化 Redis 连接池等

@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

### 14. 运行脚本 `backend/run.py`（可选，直接用 uvicorn）

```python
import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

### 15. Docker Compose 快速启动 MySQL 和 Redis `docker-compose.yml`（项目根目录）

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8
    container_name: luotianyi-mysql
    environment:
      MYSQL_ROOT_PASSWORD: yourpassword
      MYSQL_DATABASE: luotianyi
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: luotianyi-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

volumes:
  mysql_data:
  redis_data:
```

---

## 🚀 如何运行当前模块

1. **启动 MySQL 和 Redis**  
   在项目根目录执行：
   ```bash
   docker-compose up -d
   ```

2. **创建虚拟环境并安装依赖**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **配置环境变量**  
   复制 `.env.example` 为 `.env`，并修改其中的数据库密码等（保持与 docker-compose 一致）。

4. **运行后端服务**
   ```bash
   python run.py
   ```
   或者直接：
   ```bash
   uvicorn app.main:app --reload
   ```

5. **测试 API**  
   访问 http://localhost:8000/docs 查看自动生成的 Swagger 文档。  
   - 注册：`POST /api/v1/auth/register`  
   - 登录：`POST /api/v1/auth/login`  
   - 刷新：`POST /api/v1/auth/refresh`  
   - 登出：`POST /api/v1/auth/logout`

   示例注册请求体：
   ```json
   {
     "username": "tianyi_fan",
     "email": "fan@example.com",
     "password": "123456"
   }
   ```

---

## ✅ 总结

我们已经完成了：
- 后端完整的基础结构（配置、数据库、Redis、安全、服务层、API路由）
- **用户认证模块**（注册、登录、JWT 刷新、登出黑名单）
- 使用 Docker Compose 管理 MySQL 和 Redis

这个小模块已经可以独立运行和测试。下一步我将继续实现 **文章模块（CRUD + Markdown）** 或 **前台 Vue 框架搭建**。请告诉我你想先进行哪个部分，我会继续提供带注释的完整代码。
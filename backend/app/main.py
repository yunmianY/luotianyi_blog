import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth
from app.utils.db_session import engine
# 导入所有模型，确保元数据注册
import app.models
from app.api.v1 import auth, posts,tags,comments,dashboard,music,gallery,upload # 添加 posts
from fastapi.staticfiles import StaticFiles

# 创建数据库表（开发环境使用，生产应使用 Alembic 迁移）
async def init_db():
    async with engine.begin() as conn:
        from app.models.base import Base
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
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],  # 开发环境 Vue 默认端口
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(posts.router, prefix="/api/v1")
app.include_router(tags.router, prefix="/api/v1")
app.include_router(comments.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(music.router, prefix="/api/v1")
app.include_router(gallery.router, prefix="/api/v1")   # 新增
app.include_router(upload.router, prefix="/api/v1")


static_dir = "static"
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
    os.makedirs(os.path.join(static_dir, "uploads"), exist_ok=True)
    os.makedirs(os.path.join(static_dir, "thumbnails"), exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup():
    await init_db()
    # 可在此处初始化 Redis 连接池等

@app.get("/health")
async def health_check():
    return {"status": "ok"}
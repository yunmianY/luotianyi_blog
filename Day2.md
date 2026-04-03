## ✅ 实现后端文章模块（完整 CRUD + 分页 + 权限）

我们将严格按照设计文档的目录结构，逐步添加文章模块所需的所有文件。

### 📁 新增文件清单
```
backend/app/
├── models/post.py                 # 文章模型
├── schemas/post.py                # 文章 Pydantic 模型
├── services/post_service.py       # 文章业务逻辑
├── api/v1/posts.py                # 文章 API 路由
└── utils/slugify.py               # 生成 URL slug 工具函数
```



```python
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.user import User
from app.models.base import Base
import enum

class PostStatus(str, enum.Enum):
    PUBLISHED = "published"
    DRAFT = "draft"
    PENDING = "pending"

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    content_md = Column(Text, nullable=False)          # Markdown 原文
    summary = Column(String(500), nullable=True)       # AI 自动生成摘要（预留）
    cover_image = Column(String(500), nullable=True)   # 封面图 URL
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT)
    
    # 外键：作者
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    author = relationship("User", backref="posts")
    
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True,), onupdate=func.now())
```

---

## 2. Pydantic 模型 `backend/app/schemas/post.py`

```python
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime
from app.models.post import PostStatus

# ---------- 请求模型 ----------
class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content_md: str = Field(..., min_length=1)
    summary: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[HttpUrl] = None
    status: PostStatus = PostStatus.DRAFT
    published_at: Optional[datetime] = None
    # slug 可选，不提供则自动从 title 生成

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content_md: Optional[str] = None
    summary: Optional[str] = Field(None, max_length=500)
    cover_image: Optional[HttpUrl] = None
    status: Optional[PostStatus] = None
    published_at: Optional[datetime] = None

# ---------- 响应模型 ----------
class PostOut(BaseModel):
    id: int
    title: str
    slug: str
    summary: Optional[str]
    cover_image: Optional[str]
    views: int
    likes: int
    status: PostStatus
    author_id: int
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 详情响应（包含完整 Markdown 内容）
class PostDetailOut(PostOut):
    content_md: str

# 分页响应包装器（通用）
class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    size: int
    pages: int
```

---

## 3. Slug 工具函数 `backend/app/utils/slugify.py`

```python
import re
import unicodedata

def slugify(text: str) -> str:
    """
    将标题转换为 URL 友好的 slug
    例如: "Hello World!" -> "hello-world"
    """
    # 标准化为 NFKD 形式（分解带音调字符）
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    # 转为小写
    text = text.lower()
    # 移除标点符号，只保留字母、数字、空格、连字符
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    # 将空格和连续连字符替换为单个连字符
    text = re.sub(r'[-\s]+', '-', text)
    # 去除首尾连字符
    text = text.strip('-')
    return text
```

---

## 4. 文章服务层 `backend/app/services/post_service.py`

```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from sqlalchemy.orm import selectinload
from typing import Optional, Tuple, List
from datetime import datetime
from app.models.post import Post, PostStatus
from app.schemas.post import PostCreate, PostUpdate
from app.utils.slugify import slugify

class PostService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def _generate_unique_slug(self, base_slug: str) -> str:
        """确保 slug 唯一，如果冲突则添加数字后缀"""
        slug = base_slug
        counter = 1
        while True:
            stmt = select(Post).where(Post.slug == slug)
            result = await self.db.execute(stmt)
            existing = result.scalar_one_or_none()
            if not existing:
                return slug
            slug = f"{base_slug}-{counter}"
            counter += 1
    
    async def create_post(self, post_data: PostCreate, author_id: int) -> Post:
        """创建文章（草稿或发布）"""
        # 生成 slug
        if not post_data.title:
            raise ValueError("文章标题不能为空")
        base_slug = slugify(post_data.title)
        if not base_slug:
            base_slug = "post"
        slug = await self._generate_unique_slug(base_slug)
        
        # 处理发布时间：如果状态为 published 且未提供 published_at，则设为当前时间
        published_at = post_data.published_at
        if post_data.status == PostStatus.PUBLISHED and not published_at:
            published_at = datetime.now()
        
        new_post = Post(
            title=post_data.title,
            slug=slug,
            content_md=post_data.content_md,
            summary=post_data.summary,
            cover_image=str(post_data.cover_image) if post_data.cover_image else None,
            status=post_data.status,
            author_id=author_id,
            published_at=published_at,
            views=0,
            likes=0
        )
        self.db.add(new_post)
        await self.db.commit()
        await self.db.refresh(new_post)
        return new_post
    
    async def get_post_by_id(self, post_id: int, require_published: bool = False) -> Optional[Post]:
        """根据 ID 获取文章（可选仅已发布）"""
        stmt = select(Post).where(Post.id == post_id)
        if require_published:
            stmt = stmt.where(Post.status == PostStatus.PUBLISHED)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_post_by_slug(self, slug: str, require_published: bool = False) -> Optional[Post]:
        """根据 slug 获取文章"""
        stmt = select(Post).where(Post.slug == slug)
        if require_published:
            stmt = stmt.where(Post.status == PostStatus.PUBLISHED)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_post(self, post_id: int, post_data: PostUpdate, author_id: int, is_admin: bool = False) -> Optional[Post]:
        """更新文章（非作者本人需要管理员权限）"""
        post = await self.get_post_by_id(post_id)
        if not post:
            return None
        # 权限检查：非作者且非管理员不能修改
        if post.author_id != author_id and not is_admin:
            raise PermissionError("您没有权限修改此文章")
        
        update_data = post_data.model_dump(exclude_unset=True)
        if "title" in update_data:
            # 如果标题变了，需要重新生成 slug
            new_slug = slugify(update_data["title"])
            if new_slug != post.slug:
                update_data["slug"] = await self._generate_unique_slug(new_slug)
        
        # 处理状态变更：如果改为 published 且没有 published_at，则设置当前时间
        if "status" in update_data and update_data["status"] == PostStatus.PUBLISHED and post.published_at is None:
            update_data["published_at"] = datetime.now()
        
        for key, value in update_data.items():
            setattr(post, key, value)
        
        await self.db.commit()
        await self.db.refresh(post)
        return post
    
    async def delete_post(self, post_id: int, author_id: int, is_admin: bool = False) -> bool:
        """删除文章（权限同更新）"""
        post = await self.get_post_by_id(post_id)
        if not post:
            return False
        if post.author_id != author_id and not is_admin:
            raise PermissionError("您没有权限删除此文章")
        await self.db.delete(post)
        await self.db.commit()
        return True
    
    async def increment_views(self, post_id: int) -> None:
        """增加阅读量（异步，不阻塞）"""
        await self.db.execute(
            update(Post).where(Post.id == post_id).values(views=Post.views + 1)
        )
        await self.db.commit()
    
    async def get_paginated_posts(
        self,
        page: int = 1,
        size: int = 10,
        status: Optional[PostStatus] = None,
        author_id: Optional[int] = None,
        require_published: bool = False
    ) -> Tuple[List[Post], int]:
        """
        获取分页文章列表
        - require_published: 如果为 True，则只查询 status=PUBLISHED 的文章（前台用）
        - status: 可选按状态过滤（后台管理用）
        """
        offset = (page - 1) * size
        
        # 构建查询
        stmt = select(Post)
        if require_published:
            stmt = stmt.where(Post.status == PostStatus.PUBLISHED)
        elif status is not None:
            stmt = stmt.where(Post.status == status)
        
        if author_id is not None:
            stmt = stmt.where(Post.author_id == author_id)
        
        # 按发布时间倒序（已发布的按 published_at，未发布的按 created_at）
        stmt = stmt.order_by(Post.published_at.desc().nullslast(), Post.created_at.desc())
        
        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()
        
        # 分页
        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        posts = result.scalars().all()
        
        return posts, total
```

---

## 5. 文章 API 路由 `backend/app/api/v1/posts.py`

```python
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.utils.db_session import get_db
from app.services.post_service import PostService
from app.schemas.post import PostCreate, PostUpdate, PostOut, PostDetailOut, PaginatedResponse
from app.models.post import PostStatus
from app.dependencies import get_current_user, get_current_active_superuser
from app.models.user import User

router = APIRouter(prefix="/posts", tags=["文章"])

# ---------- 前台公开接口 ----------
@router.get("/", response_model=PaginatedResponse)
async def list_posts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """前台：获取已发布的文章列表（分页）"""
    service = PostService(db)
    posts, total = await service.get_paginated_posts(
        page=page,
        size=size,
        require_published=True
    )
    pages = (total + size - 1) // size
    return {
        "items": [PostOut.model_validate(p) for p in posts],
        "total": total,
        "page": page,
        "size": size,
        "pages": pages
    }

@router.get("/{slug}", response_model=PostDetailOut)
async def get_post_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    """前台：根据 slug 获取文章详情（自动增加阅读量）"""
    service = PostService(db)
    post = await service.get_post_by_slug(slug, require_published=True)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在或未发布")
    # 增加阅读量（异步，不等待结果）
    await service.increment_views(post.id)
    return PostDetailOut.model_validate(post)

# ---------- 后台管理接口（需要登录，且角色为 editor 或 admin）----------
@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建文章（仅编辑/管理员）"""
    # 只有 editor 或 admin 可以创建
    if current_user.role not in ["admin", "editor"]:
        raise HTTPException(status_code=403, detail="权限不足，需要编辑或管理员权限")
    
    service = PostService(db)
    try:
        new_post = await service.create_post(post_data, current_user.id)
        return PostOut.model_validate(new_post)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{post_id}", response_model=PostOut)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新文章（仅作者本人或管理员）"""
    service = PostService(db)
    is_admin = current_user.role == "admin"
    try:
        updated = await service.update_post(post_id, post_data, current_user.id, is_admin)
        if not updated:
            raise HTTPException(status_code=404, detail="文章不存在")
        return PostOut.model_validate(updated)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除文章（仅作者本人或管理员）"""
    service = PostService(db)
    is_admin = current_user.role == "admin"
    try:
        deleted = await service.delete_post(post_id, current_user.id, is_admin)
        if not deleted:
            raise HTTPException(status_code=404, detail="文章不存在")
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

# 管理员专用：获取所有状态的文章（包括草稿、待审核）
@router.get("/admin/list", response_model=PaginatedResponse)
async def admin_list_posts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    status_filter: Optional[PostStatus] = Query(None, description="按状态筛选"),
    current_user: User = Depends(get_current_active_superuser),  # 仅超级管理员
    db: AsyncSession = Depends(get_db)
):
    """后台：管理员查看所有文章（可按状态筛选）"""
    service = PostService(db)
    posts, total = await service.get_paginated_posts(
        page=page,
        size=size,
        status=status_filter,
        require_published=False
    )
    pages = (total + size - 1) // size
    return {
        "items": [PostOut.model_validate(p) for p in posts],
        "total": total,
        "page": page,
        "size": size,
        "pages": pages
    }
```

---

## 6. 注册路由到主应用 `backend/app/main.py`

在 `main.py` 中引入并注册 `posts` 路由：

```python
# 在文件头部导入
from app.api.v1 import auth, posts   # 添加 posts

# 在注册路由处添加
app.include_router(auth.router, prefix="/api/v1")
app.include_router(posts.router, prefix="/api/v1")   # 新增
```

---

## 7. 更新模型导入（确保 Base 包含 Post）

修改 `backend/app/models/__init__.py`（新建文件）：

```python
from app.models.user import User
from app.models.post import Post

__all__ = ["User", "Post"]
```

然后在 `main.py` 的 `init_db` 中导入 models 包以确保所有模型注册到 Base：

```python
# 在 init_db 函数前添加
import app.models  # 这会触发所有模型的导入
```

---

## 🚀 测试文章模块

### 启动服务
确保已启动 MySQL 和 Redis，然后运行：
```bash
cd backend
uvicorn app.main:app --reload
```

### 使用 Swagger 测试
访问 http://localhost:8000/docs

#### 1. 先登录获取 token
`POST /api/v1/auth/login`

#### 2. 点击右上角 "Authorize" 按钮，填入 `Bearer <你的access_token>`

#### 3. 创建文章
`POST /api/v1/posts/`
请求体示例：
```json
{
  "title": "洛天依首张专辑发布",
  "content_md": "# 洛天依新专辑《依梦》\n\n今日正式上线...",
  "status": "published"
}
```

#### 4. 获取文章列表（前台）
`GET /api/v1/posts/?page=1&size=10`

#### 5. 根据 slug 获取详情
`GET /api/v1/posts/luo-tian-yi-shou-zhang-zhuan-ji-fa-bu`

#### 6. 更新、删除操作（需作者或管理员）

---

## ✅ 总结

现在我们已经完成了：
- 文章模型、Schema、服务层、API 路由
- 自动生成唯一 slug
- 分页查询（前台仅已发布，后台可筛选状态）
- 阅读量计数
- 权限控制（编辑/管理员可写，作者可修改/删除自己的文章）

下一步你可以选择：
- **搭建 Vue3 前台并对接这些接口**，展示文章列表和详情页
- **实现后台管理界面**（文章管理表格 + Markdown 编辑器）
- **添加标签系统**（多对多关联）
- **集成 AI 摘要生成**（发布文章后自动调用 LangChain）

请告诉我你想继续哪个方向，我会提供完整的前端代码或后端扩展。
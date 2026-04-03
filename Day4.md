## ✅ 下一步：实现标签系统（多对多关联）

标签系统是博客的重要功能，支持文章分类、筛选和后续的推荐系统。我将按照设计文档实现完整功能。

---

## 📁 新增文件清单
```
backend/app/
├── models/tag.py                    # 标签模型
├── schemas/tag.py                   # 标签 Pydantic 模型
├── services/tag_service.py          # 标签业务逻辑
├── api/v1/tags.py                   # 标签 API 路由
└── (修改) models/post.py            # 添加与 Tag 的多对多关系
```

---

## 1. 标签模型 `backend/app/models/tag.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, Table, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.base import Base

# 文章-标签关联表（多对多）
post_tag_association = Table(
    "post_tags",
    Base.metadata,
    Column("post_id", Integer, ForeignKey("posts.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)

class Tag(Base):
    __tablename__ = "tags"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    slug = Column(String(60), unique=True, nullable=False, index=True)  # URL友好格式
    description = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 反向关系：通过 posts 访问关联的文章
    posts = relationship("Post", secondary=post_tag_association, back_populates="tags")
```

---

## 2. 修改文章模型，添加多对多关系

在 `backend/app/models/post.py` 中，添加 `tags` 字段（需要在导入 Tag 后）：

```python
# 在文件顶部导入关联表（避免循环导入）
from app.models.tag import post_tag_association, Tag

class Post(Base):
    # ... 原有字段保持不变 ...
    
    # 多对多关系：标签
    tags = relationship("Tag", secondary=post_tag_association, back_populates="posts",lazy="selectin" )
```

**注意**：需要在 `models/__init__.py` 中导入 `Tag` 和 `Post`，确保 Base 能识别所有模型。

---

## 3. 标签 Pydantic 模型 `backend/app/schemas/tag.py`

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)

class TagCreate(TagBase):
    pass

class TagUpdate(TagBase):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None

class TagOut(TagBase):
    id: int
    slug: str
    created_at: datetime
    
    class Config:
        from_attributes = True
```

---

## 4. 标签服务层 `backend/app/services/tag_service.py`

```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Tuple
from slugify import slugify
from app.models.tag import Tag
from app.models.post import Post
from app.schemas.tag import TagCreate, TagUpdate

class TagService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def _generate_unique_slug(self, name: str) -> str:
        """生成唯一的 slug（基于标签名）"""
        base_slug = slugify(name)
        if not base_slug:
            base_slug = "tag"
        slug = base_slug
        counter = 1
        while True:
            stmt = select(Tag).where(Tag.slug == slug)
            result = await self.db.execute(stmt)
            existing = result.scalar_one_or_none()
            if not existing:
                return slug
            slug = f"{base_slug}-{counter}"
            counter += 1
    
    async def create_tag(self, tag_data: TagCreate) -> Tag:
        """创建新标签"""
        # 检查是否已存在同名标签
        stmt = select(Tag).where(Tag.name == tag_data.name)
        result = await self.db.execute(stmt)
        existing = result.scalar_one_or_none()
        if existing:
            raise ValueError(f"标签 '{tag_data.name}' 已存在")
        
        slug = await self._generate_unique_slug(tag_data.name)
        new_tag = Tag(
            name=tag_data.name,
            slug=slug,
            description=tag_data.description
        )
        self.db.add(new_tag)
        await self.db.commit()
        await self.db.refresh(new_tag)
        return new_tag
    
    async def get_tag_by_id(self, tag_id: int) -> Optional[Tag]:
        stmt = select(Tag).where(Tag.id == tag_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_tag_by_slug(self, slug: str) -> Optional[Tag]:
        stmt = select(Tag).where(Tag.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_all_tags(self, limit: int = 100) -> List[Tag]:
        """获取所有标签（按名称排序）"""
        stmt = select(Tag).order_by(Tag.name).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()
    
    async def update_tag(self, tag_id: int, tag_data: TagUpdate) -> Optional[Tag]:
        tag = await self.get_tag_by_id(tag_id)
        if not tag:
            return None
        
        update_data = tag_data.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"] != tag.name:
            # 检查新名称是否冲突
            stmt = select(Tag).where(Tag.name == update_data["name"])
            result = await self.db.execute(stmt)
            if result.scalar_one_or_none():
                raise ValueError(f"标签名 '{update_data['name']}' 已被使用")
            # 重新生成 slug
            update_data["slug"] = await self._generate_unique_slug(update_data["name"])
        
        for key, value in update_data.items():
            setattr(tag, key, value)
        
        await self.db.commit()
        await self.db.refresh(tag)
        return tag
    
    async def delete_tag(self, tag_id: int) -> bool:
        tag = await self.get_tag_by_id(tag_id)
        if not tag:
            return False
        await self.db.delete(tag)
        await self.db.commit()
        return True
    
    # ---------- 文章-标签关联操作 ----------
    async def add_tags_to_post(self, post_id: int, tag_ids: List[int]) -> List[Tag]:
        """为文章添加多个标签（自动去重）"""
        post_stmt = select(Post).where(Post.id == post_id)
        post_result = await self.db.execute(post_stmt)
        post = post_result.scalar_one_or_none()
        if not post:
            raise ValueError("文章不存在")
        
        # 获取标签对象
        tag_stmt = select(Tag).where(Tag.id.in_(tag_ids))
        tag_result = await self.db.execute(tag_stmt)
        tags = tag_result.scalars().all()
        
        # 添加不重复的标签
        existing_ids = {tag.id for tag in post.tags}
        new_tags = [tag for tag in tags if tag.id not in existing_ids]
        post.tags.extend(new_tags)
        await self.db.commit()
        await self.db.refresh(post)
        return new_tags
    
    async def remove_tag_from_post(self, post_id: int, tag_id: int) -> bool:
        """从文章中移除某个标签"""
        post_stmt = select(Post).where(Post.id == post_id)
        post_result = await self.db.execute(post_stmt)
        post = post_result.scalar_one_or_none()
        if not post:
            return False
        
        tag_stmt = select(Tag).where(Tag.id == tag_id)
        tag_result = await self.db.execute(tag_stmt)
        tag = tag_result.scalar_one_or_none()
        if not tag or tag not in post.tags:
            return False
        
        post.tags.remove(tag)
        await self.db.commit()
        return True
    
    async def get_posts_by_tag(self, tag_slug: str, page: int = 1, size: int = 10) -> Tuple[List[Post], int]:
        """根据标签 slug 获取已发布的文章（分页）"""
        offset = (page - 1) * size
        
        # 获取标签
        tag = await self.get_tag_by_slug(tag_slug)
        if not tag:
            return [], 0
        
        # 查询该标签下的已发布文章
        stmt = select(Post).where(Post.tags.any(id=tag.id), Post.status == "published")
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()
        
        stmt = stmt.offset(offset).limit(size).order_by(Post.published_at.desc())
        result = await self.db.execute(stmt)
        posts = result.scalars().all()
        
        return posts, total
```

---

## 5. 标签 API 路由 `backend/app/api/v1/tags.py`

```python
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.utils.db_session import get_db
from app.services.tag_service import TagService
from app.schemas.tag import TagCreate, TagUpdate, TagOut
from app.schemas.post import PostOut, PaginatedResponse
from app.dependencies import get_current_active_superuser, get_current_user
from app.models.user import User

router = APIRouter(prefix="/tags", tags=["标签"])

# ---------- 公开接口 ----------
@router.get("/", response_model=List[TagOut])
async def get_all_tags(
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """获取所有标签（公开）"""
    service = TagService(db)
    tags = await service.get_all_tags(limit)
    return [TagOut.model_validate(t) for t in tags]

@router.get("/{slug}/posts", response_model=PaginatedResponse)
async def get_posts_by_tag(
    slug: str,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """根据标签 slug 获取该标签下的文章列表（仅已发布）"""
    service = TagService(db)
    posts, total = await service.get_posts_by_tag(slug, page, size)
    pages = (total + size - 1) // size
    return {
        "items": [PostOut.model_validate(p) for p in posts],
        "total": total,
        "page": page,
        "size": size,
        "pages": pages
    }

# ---------- 管理接口（需要管理员权限）----------
@router.post("/", response_model=TagOut, status_code=status.HTTP_201_CREATED)
async def create_tag(
    tag_data: TagCreate,
    current_user: User = Depends(get_current_active_superuser),  # 仅管理员
    db: AsyncSession = Depends(get_db)
):
    """创建新标签（管理员）"""
    service = TagService(db)
    try:
        tag = await service.create_tag(tag_data)
        return TagOut.model_validate(tag)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/{tag_id}", response_model=TagOut)
async def update_tag(
    tag_id: int,
    tag_data: TagUpdate,
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    """更新标签（管理员）"""
    service = TagService(db)
    try:
        tag = await service.update_tag(tag_id, tag_data)
        if not tag:
            raise HTTPException(status_code=404, detail="标签不存在")
        return TagOut.model_validate(tag)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int,
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    """删除标签（同时解除所有文章关联）"""
    service = TagService(db)
    deleted = await service.delete_tag(tag_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="标签不存在")

# ---------- 文章-标签关联接口 ----------
@router.post("/posts/{post_id}/tags", response_model=List[TagOut])
async def add_tags_to_post(
    post_id: int,
    tag_ids: List[int],
    current_user: User = Depends(get_current_user),  # 需要登录（作者或管理员）
    db: AsyncSession = Depends(get_db)
):
    """为文章添加标签（需要文章作者或管理员权限）"""
    # 简单权限检查：如果是普通用户，只能修改自己的文章；管理员可以修改任何文章
    from app.services.post_service import PostService
    post_service = PostService(db)
    post = await post_service.get_post_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在")
    if current_user.role != "admin" and post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="您没有权限修改此文章")
    
    tag_service = TagService(db)
    try:
        tags = await tag_service.add_tags_to_post(post_id, tag_ids)
        return [TagOut.model_validate(t) for t in tags]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/posts/{post_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_tag_from_post(
    post_id: int,
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """从文章中移除某个标签"""
    from app.services.post_service import PostService
    post_service = PostService(db)
    post = await post_service.get_post_by_id(post_id)
    if not post:
        raise HTTPException(status_code=404, detail="文章不存在")
    if current_user.role != "admin" and post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="您没有权限修改此文章")
    
    tag_service = TagService(db)
    removed = await tag_service.remove_tag_from_post(post_id, tag_id)
    if not removed:
        raise HTTPException(status_code=404, detail="文章或标签不存在，或标签未关联")
```

---

## 6. 注册路由到主应用

在 `backend/app/main.py` 中添加：

```python
from app.api.v1 import tags   # 导入

# 注册路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(posts.router, prefix="/api/v1")
app.include_router(tags.router, prefix="/api/v1")   # 新增
```

---

## 7. 更新 `models/__init__.py`

```python
from app.models.user import User
from app.models.post import Post
from app.models.tag import Tag

__all__ = ["User", "Post", "Tag"]
```

---

## 8. 安装依赖（如果尚未安装 python-slugify）

```bash
pip install python-slugify
```

---

## 🚀 测试标签模块

### 重启后端服务

```bash
cd backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### 使用 Swagger 测试

访问 `http://localhost:8000/docs`

#### 1. 创建标签（需要 admin 权限）
- 先将你的用户 role 设为 `admin`（如果之前不是）
- `POST /api/v1/tags/`
  ```json
  {
    "name": "洛天依",
    "description": "洛天依相关歌曲"
  }
  ```
- 再创建几个标签：`古风`、`电子`、`原创`

#### 2. 为文章添加标签
- `POST /api/v1/tags/posts/{post_id}/tags`
  ```json
  [1, 2]   # 标签 ID 数组
  ```

#### 3. 根据标签获取文章列表
- `GET /api/v1/tags/{slug}/posts?page=1&size=10`

#### 4. 获取所有标签
- `GET /api/v1/tags/`

---

## ✅ 总结

现在我们已经完成：
- 标签的完整 CRUD（仅管理员）
- 文章-标签多对多关联（添加、移除）
- 按标签获取文章列表（前台公开）

标签系统是推荐系统和内容聚合的基础，接下来可以：
- **实现音乐模块**（类似文章结构，但包含 B 站视频嵌入）
- **评论模块**（含情感分析预留）
- **AI 集成**（自动标签推荐、RAG 问答）

请告诉我你想继续哪一部分，我会继续提供完整代码。
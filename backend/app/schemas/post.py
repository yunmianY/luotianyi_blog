from pydantic import BaseModel, Field, HttpUrl
from typing import Optional,List
from datetime import datetime
from app.models.post import PostStatus
from app.schemas.tag import TagOut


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
    tags: List[TagOut] = []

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
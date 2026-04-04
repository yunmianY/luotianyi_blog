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
        "pages": pages,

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
@router.get("/id/{post_id}", response_model=PostDetailOut)
async def get_post_by_id(
    post_id: int,
    current_user: User = Depends(get_current_user),  # 后台需要登录
    db: AsyncSession = Depends(get_db)
):
    service = PostService(db)
    post = await service.get_post_by_id(post_id, require_published=False)
    if not post:
        raise HTTPException(404, "文章不存在")
    return PostDetailOut.model_validate(post)
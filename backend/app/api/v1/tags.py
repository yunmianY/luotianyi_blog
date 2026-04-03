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
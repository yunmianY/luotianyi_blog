from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.utils.db_session import get_db
from app.services.comment_service import CommentService
from app.schemas.comment import CommentCreate, CommentUpdate, CommentOut, CommentAdminOut
from app.models.comment import TargetType, CommentStatus
from app.dependencies import get_current_user, get_current_active_superuser
from app.models.user import User

router = APIRouter(prefix="/comments", tags=["评论"])

# ---------- 公开接口（读取）----------
from app.schemas.comment import CommentPaginatedResponse

@router.get("/", response_model=CommentPaginatedResponse)
async def get_comments(
    target_type: TargetType,
    target_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    service = CommentService(db)
    comments, total = await service.get_comments_for_target(
        target_type=target_type,
        target_id=target_id,
        page=page,
        size=size,
        only_approved=True
    )
    # 构建 CommentOut 列表（需要填充用户名）
    items = []
    for c in comments:
        # 如果预加载了 user 关系，使用 c.user.username
        username = c.user.username if hasattr(c, 'user') and c.user else f"user_{c.user_id}"
        items.append(CommentOut(
            id=c.id,
            user_id=c.user_id,
            username=username,
            target_type=c.target_type,
            target_id=c.target_id,
            content=c.content,
            sentiment=c.sentiment,
            status=c.status,
            created_at=c.created_at,
            updated_at=c.updated_at
        ))
    pages = (total + size - 1) // size
    return CommentPaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages
    )

# ---------- 需要登录的接口（发表、修改、删除自己的）----------
@router.post("/", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """发表评论（自动进入待审核）"""
    service = CommentService(db)
    comment = await service.create_comment(comment_data, current_user.id)
    return CommentOut(
        id=comment.id,
        user_id=comment.user_id,
        username=current_user.username,
        target_type=comment.target_type,
        target_id=comment.target_id,
        content=comment.content,
        sentiment=comment.sentiment,
        status=comment.status,
        created_at=comment.created_at,
        updated_at=comment.updated_at
    )

@router.put("/{comment_id}", response_model=CommentOut)
async def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """修改评论（仅作者本人，管理员可修改状态）"""
    service = CommentService(db)
    is_admin = current_user.role == "admin"
    try:
        comment = await service.update_comment(comment_id, comment_data, is_admin)
        if not comment:
            raise HTTPException(status_code=404, detail="评论不存在")
        # 检查权限：如果是普通用户且不是作者，应拒绝（在 service 中已处理，但为了友好提示）
        if not is_admin and comment.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="您没有权限修改此评论")
        return CommentOut(
            id=comment.id,
            user_id=comment.user_id,
            username=current_user.username,
            target_type=comment.target_type,
            target_id=comment.target_id,
            content=comment.content,
            sentiment=comment.sentiment,
            status=comment.status,
            created_at=comment.created_at,
            updated_at=comment.updated_at
        )
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除评论（作者本人或管理员）"""
    service = CommentService(db)
    is_admin = current_user.role == "admin"
    try:
        deleted = await service.delete_comment(comment_id, current_user.id, is_admin)
        if not deleted:
            raise HTTPException(status_code=404, detail="评论不存在")
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

# ---------- 管理员专用接口 ----------
@router.get("/admin/pending", response_model=List[CommentOut])
async def get_pending_comments(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    """获取待审核评论列表（管理员）"""
    service = CommentService(db)
    comments, _ = await service.get_pending_comments(page, size)
    # 这里应关联用户信息，简单返回
    result = []
    for c in comments:
        result.append(CommentOut(
            id=c.id,
            user_id=c.user_id,
            username=f"user_{c.user_id}",
            target_type=c.target_type,
            target_id=c.target_id,
            content=c.content,
            sentiment=c.sentiment,
            status=c.status,
            created_at=c.created_at,
            updated_at=c.updated_at
        ))
    return result

@router.patch("/{comment_id}/status", response_model=CommentOut)
async def review_comment(
    comment_id: int,
    status: CommentStatus,
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    """审核评论（通过/拒绝/标记垃圾）"""
    service = CommentService(db)
    comment = await service.update_comment_status(comment_id, status)
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    return CommentOut(
        id=comment.id,
        user_id=comment.user_id,
        username=f"user_{comment.user_id}",
        target_type=comment.target_type,
        target_id=comment.target_id,
        content=comment.content,
        sentiment=comment.sentiment,
        status=comment.status,
        created_at=comment.created_at,
        updated_at=comment.updated_at
    )

from app.schemas.comment import CommentPaginatedResponse

@router.get("/admin/list", response_model=CommentPaginatedResponse)
async def admin_list_comments(
    status: Optional[CommentStatus] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    service = CommentService(db)
    comments, total = await service.get_comments_by_status(status, page, size)
    result = []
    for c in comments:
        # 如果 user 关系已加载，使用 c.user.username
        username = c.user.username if hasattr(c, 'user') and c.user else f"user_{c.user_id}"
        result.append(CommentOut(
            id=c.id,
            user_id=c.user_id,
            username=username,
            target_type=c.target_type,
            target_id=c.target_id,
            content=c.content,
            sentiment=c.sentiment,
            status=c.status,
            created_at=c.created_at,
            updated_at=c.updated_at
        ))
    pages = (total + size - 1) // size
    return CommentPaginatedResponse(
        items=result,
        total=total,
        page=page,
        size=size,
        pages=pages
    )


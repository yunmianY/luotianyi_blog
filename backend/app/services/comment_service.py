from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from typing import List, Tuple, Optional

from sqlalchemy.orm import selectinload

from app.models.comment import Comment, CommentStatus, TargetType
from app.schemas.comment import CommentCreate, CommentUpdate
from app.utils.sentiment import analyze_sentiment


class CommentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_comment(self, comment_data: CommentCreate, user_id: int) -> Comment:
        """创建新评论（状态为 pending，自动情感分析）"""
        # 情感分析（异步）
        sentiment = await analyze_sentiment(comment_data.content)

        new_comment = Comment(
            user_id=user_id,
            target_type=comment_data.target_type,
            target_id=comment_data.target_id,
            content=comment_data.content,
            sentiment=sentiment,
            status=CommentStatus.PENDING  # 默认待审核
        )
        self.db.add(new_comment)
        await self.db.commit()
        await self.db.refresh(new_comment)
        return new_comment

    async def get_comment_by_id(self, comment_id: int) -> Optional[Comment]:
        stmt = select(Comment).where(Comment.id == comment_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_comments_for_target(
            self,
            target_type: TargetType,
            target_id: int,
            page: int = 1,
            size: int = 10,
            only_approved: bool = True
    ) -> Tuple[List[Comment], int]:
        """获取某个目标的所有评论（分页），默认只返回已审核通过的"""
        offset = (page - 1) * size

        # 基础过滤条件
        base_filters = [
            Comment.target_type == target_type,
            Comment.target_id == target_id
        ]
        if only_approved:
            base_filters.append(Comment.status == CommentStatus.APPROVED)

        # 1. 查询总数（独立构造，不带 options 和 order_by）
        count_stmt = select(func.count()).select_from(Comment).where(*base_filters)
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        # 2. 查询评论列表（预加载 user 关系）
        stmt = (
            select(Comment)
            .options(selectinload(Comment.user))  # 关键：预加载 user
            .where(*base_filters)
            .order_by(Comment.created_at.desc())
            .offset(offset)
            .limit(size)
        )
        result = await self.db.execute(stmt)
        comments = result.scalars().all()

        return comments, total

    async def update_comment(self, comment_id: int, comment_data: CommentUpdate, is_admin: bool = False) -> Optional[
        Comment]:
        """更新评论（普通用户只能更新自己的内容，管理员可修改状态/情感）"""
        comment = await self.get_comment_by_id(comment_id)
        if not comment:
            return None

        update_data = comment_data.model_dump(exclude_unset=True)
        if not is_admin:
            # 普通用户只能修改 content
            allowed_fields = ["content"]
            update_data = {k: v for k, v in update_data.items() if k in allowed_fields}

        for key, value in update_data.items():
            setattr(comment, key, value)

        # 如果 content 被修改，重新分析情感（异步，简单实现）
        if "content" in update_data:
            comment.sentiment = await analyze_sentiment(comment.content)

        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def delete_comment(self, comment_id: int, user_id: int, is_admin: bool = False) -> bool:
        """删除评论（普通用户只能删除自己的，管理员可删除任意）"""
        comment = await self.get_comment_by_id(comment_id)
        if not comment:
            return False
        if not is_admin and comment.user_id != user_id:
            raise PermissionError("您没有权限删除此评论")
        await self.db.delete(comment)
        await self.db.commit()
        return True

    # 管理员专用方法
    async def update_comment_status(self, comment_id: int, status: CommentStatus) -> Optional[Comment]:
        """审核评论（仅管理员）"""
        comment = await self.get_comment_by_id(comment_id)
        if not comment:
            return None
        comment.status = status
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def get_pending_comments(self, page: int = 1, size: int = 20) -> Tuple[List[Comment], int]:
        """获取待审核评论列表（仅管理员）"""
        offset = (page - 1) * size
        stmt = select(Comment).where(Comment.status == CommentStatus.PENDING)
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        stmt = stmt.order_by(Comment.created_at).offset(offset).limit(size)
        result = await self.db.execute(stmt)
        comments = result.scalars().all()
        return comments, total

    # 在 backend/app/services/comment_service.py 中添加
    async def get_comments_by_status(
            self,
            status: Optional[CommentStatus] = None,
            page: int = 1,
            size: int = 20
    ) -> Tuple[List[Comment], int]:
        offset = (page - 1) * size

        # 主查询：添加 selectinload 预加载 user 关系
        stmt = select(Comment).options(selectinload(Comment.user))
        if status:
            stmt = stmt.where(Comment.status == status)
        stmt = stmt.order_by(Comment.created_at.desc())

        # 计数查询：基于过滤条件，不包含 options 和分页
        count_stmt = select(func.count()).select_from(Comment)
        if status:
            count_stmt = count_stmt.where(Comment.status == status)
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        # 分页
        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        comments = result.scalars().unique().all()  # 使用 unique() 避免重复
        return comments, total
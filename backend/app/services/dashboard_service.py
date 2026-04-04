from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime, timedelta, date
from app.models.post import Post, PostStatus
from app.models.comment import Comment, CommentStatus
from typing import List, Tuple

class DashboardService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_total_posts(self) -> int:
        stmt = select(func.count()).select_from(Post)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_total_comments(self) -> int:
        stmt = select(func.count()).select_from(Comment)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_pending_comments(self) -> int:
        stmt = select(func.count()).where(Comment.status == CommentStatus.PENDING)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_post_trend(self, days: int = 7) -> List[Tuple[date, int]]:
        """获取最近 days 天每天发布的文章数量（已发布）"""
        start_date = datetime.now().date() - timedelta(days=days-1)
        # 按天分组统计
        results = []
        for i in range(days):
            target_date = start_date + timedelta(days=i)
            next_date = target_date + timedelta(days=1)
            stmt = select(func.count()).where(
                and_(
                    Post.status == PostStatus.PUBLISHED,
                    Post.published_at >= target_date,
                    Post.published_at < next_date
                )
            )
            result = await self.db.execute(stmt)
            count = result.scalar_one()
            results.append((target_date.isoformat(), count))
        return results

    async def get_comment_trend(self, days: int = 7) -> List[Tuple[str, int]]:
        """获取最近 days 天每天评论数量（所有状态）"""
        start_date = datetime.now().date() - timedelta(days=days-1)
        results = []
        for i in range(days):
            target_date = start_date + timedelta(days=i)
            next_date = target_date + timedelta(days=1)
            stmt = select(func.count()).where(
                and_(
                    Comment.created_at >= target_date,
                    Comment.created_at < next_date
                )
            )
            result = await self.db.execute(stmt)
            count = result.scalar_one()
            results.append((target_date.isoformat(), count))
        return results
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
        stmt = select(Post).where(Post.id == post_id).options(selectinload(Post.tags))
        if require_published:
            stmt = stmt.where(Post.status == PostStatus.PUBLISHED)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_post_by_slug(self, slug: str, require_published: bool = False) -> Optional[Post]:
        """根据 slug 获取文章"""
        stmt = select(Post).where(Post.slug == slug).options(selectinload(Post.tags))
        if require_published:
            stmt = stmt.where(Post.status == PostStatus.PUBLISHED)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_post(self, post_id: int, post_data: PostUpdate, author_id: int, is_admin: bool = False) -> \
    Optional[Post]:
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
        # 排序：已发布的按 published_at 降序（NULL 值排在最后），再按 created_at 降序
        stmt = stmt.order_by(
            Post.published_at.is_(None).asc(),  # NULL 值的行排到后面
            Post.published_at.desc(),
            Post.created_at.desc()
        )

        # 获取总数
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        # 分页
        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        posts = result.scalars().all()

        return posts, total
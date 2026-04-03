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
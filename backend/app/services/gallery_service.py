from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from typing import List, Optional, Tuple
from app.models.gallery import Gallery
from app.schemas.gallery import GalleryCreate, GalleryUpdate


class GalleryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_image(self, data: GalleryCreate) -> Gallery:
        new_image = Gallery(**data.model_dump())
        self.db.add(new_image)
        await self.db.commit()
        await self.db.refresh(new_image)
        return new_image

    async def get_image_by_id(self, image_id: int) -> Optional[Gallery]:
        stmt = select(Gallery).where(Gallery.id == image_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_image(self, image_id: int, data: GalleryUpdate) -> Optional[Gallery]:
        image = await self.get_image_by_id(image_id)
        if not image:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(image, key, value)
        await self.db.commit()
        await self.db.refresh(image)
        return image

    async def delete_image(self, image_id: int) -> bool:
        image = await self.get_image_by_id(image_id)
        if not image:
            return False
        await self.db.delete(image)
        await self.db.commit()
        return True

    async def get_paginated_images(self, page: int = 1, size: int = 12, carousel_only: bool = False) -> Tuple[
        List[Gallery], int]:
        offset = (page - 1) * size
        stmt = select(Gallery)
        if carousel_only:
            stmt = stmt.where(Gallery.is_carousel == True)
        stmt = stmt.order_by(Gallery.created_at.desc())

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()

        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        return images, total

    async def increment_likes(self, image_id: int) -> None:
        await self.db.execute(
            update(Gallery).where(Gallery.id == image_id).values(likes=Gallery.likes + 1)
        )
        await self.db.commit()
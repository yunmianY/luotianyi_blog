from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from typing import Optional, Tuple, List
from app.models.music import Music
from app.schemas.music import MusicCreate, MusicUpdate
from app.utils.slugify import slugify

class MusicService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _generate_unique_slug(self, base_slug: str) -> str:
        slug = base_slug
        counter = 1
        while True:
            stmt = select(Music).where(Music.slug == slug)
            result = await self.db.execute(stmt)
            existing = result.scalar_one_or_none()
            if not existing:
                return slug
            slug = f"{base_slug}-{counter}"
            counter += 1

    async def create_music(self, music_data: MusicCreate) -> Music:
        base_slug = slugify(music_data.title)
        if not base_slug:
            base_slug = "music"
        slug = await self._generate_unique_slug(base_slug)
        new_music = Music(
            title=music_data.title,
            slug=slug,
            producer=music_data.producer,
            style=music_data.style,
            bilibili_id=music_data.bilibili_id,
            cover=str(music_data.cover) if music_data.cover else None,
            lyrics=music_data.lyrics,
            release_date=music_data.release_date,
        )
        self.db.add(new_music)
        await self.db.commit()
        await self.db.refresh(new_music)
        return new_music

    async def get_music_by_id(self, music_id: int) -> Optional[Music]:
        stmt = select(Music).where(Music.id == music_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_music_by_slug(self, slug: str) -> Optional[Music]:
        stmt = select(Music).where(Music.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_music(self, music_id: int, music_data: MusicUpdate) -> Optional[Music]:
        music = await self.get_music_by_id(music_id)
        if not music:
            return None
        update_data = music_data.model_dump(exclude_unset=True)
        if "title" in update_data:
            new_slug = slugify(update_data["title"])
            if new_slug != music.slug:
                update_data["slug"] = await self._generate_unique_slug(new_slug)
        for key, value in update_data.items():
            setattr(music, key, value)
        await self.db.commit()
        await self.db.refresh(music)
        return music

    async def delete_music(self, music_id: int) -> bool:
        music = await self.get_music_by_id(music_id)
        if not music:
            return False
        await self.db.delete(music)
        await self.db.commit()
        return True

    async def increment_plays(self, music_id: int) -> None:
        await self.db.execute(update(Music).where(Music.id == music_id).values(plays=Music.plays + 1))
        await self.db.commit()

    async def get_paginated_music(self, page: int = 1, size: int = 10) -> Tuple[List[Music], int]:
        offset = (page - 1) * size
        stmt = select(Music).order_by(Music.created_at.desc())
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(count_stmt)
        total = total_result.scalar_one()
        stmt = stmt.offset(offset).limit(size)
        result = await self.db.execute(stmt)
        music_list = result.scalars().all()
        return music_list, total
# backend/app/schemas/gallery.py
from pydantic import BaseModel, HttpUrl, Field  # ✅ 保留 HttpUrl 用于其他地方
from typing import Optional
from datetime import datetime


class GalleryBase(BaseModel):
    description: Optional[str] = None
    artist: Optional[str] = None
    is_carousel: bool = False


class GalleryCreate(GalleryBase):
    # ✅ 修改：使用 str 而不是 HttpUrl
    image_url: str = Field(..., max_length=500)
    thumbnail_url: Optional[str] = Field(None, max_length=500)


class GalleryUpdate(GalleryBase):
    # ✅ 修改：使用 Optional[str]
    image_url: Optional[str] = Field(None, max_length=500)
    thumbnail_url: Optional[str] = Field(None, max_length=500)


class GalleryOut(GalleryBase):
    id: int
    image_url: str  # ✅ 修改
    thumbnail_url: Optional[str]  # ✅ 修改
    likes: int
    created_at: datetime

    class Config:
        from_attributes = True
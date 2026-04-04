from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import date, datetime
from app.models.music import MusicStyle

class MusicBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    producer: Optional[str] = Field(None, max_length=100)
    style: MusicStyle = MusicStyle.OTHER
    bilibili_id: Optional[str] = Field(None, max_length=20)
    cover: Optional[HttpUrl] = None
    lyrics: Optional[str] = None
    release_date: Optional[date] = None

class MusicCreate(MusicBase):
    pass

class MusicUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    producer: Optional[str] = None
    style: Optional[MusicStyle] = None
    bilibili_id: Optional[str] = None
    cover: Optional[HttpUrl] = None
    lyrics: Optional[str] = None
    release_date: Optional[date] = None

class MusicOut(MusicBase):
    id: int
    slug: str
    plays: int
    likes: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
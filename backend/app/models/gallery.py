from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.models.base import Base


class Gallery(Base):
    __tablename__ = "gallery"

    id = Column(Integer, primary_key=True, index=True)
    image_url = Column(String(500), nullable=False)
    thumbnail_url = Column(String(500), nullable=True)  # 缩略图
    description = Column(String(500), nullable=True)
    artist = Column(String(100), nullable=True)
    likes = Column(Integer, default=0)
    is_carousel = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
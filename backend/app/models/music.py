from sqlalchemy import Column, Integer, String, Text, DateTime, Date, Enum
from sqlalchemy.sql import func
from app.models.base import Base
import enum

class MusicStyle(str, enum.Enum):
    GU_FENG = "古风"
    DIAN_ZI = "电子"
    LIU_XING = "流行"
    YAO_GUN = "摇滚"
    OTHER = "其他"

class Music(Base):
    __tablename__ = "music"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    producer = Column(String(100), nullable=True)  # P主
    style = Column(Enum(MusicStyle), default=MusicStyle.OTHER)
    bilibili_id = Column(String(20), nullable=True)  # BV号
    cover = Column(String(500), nullable=True)
    lyrics = Column(Text, nullable=True)  # 歌词文本
    release_date = Column(Date, nullable=True)
    plays = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.base import Base
import enum


class TargetType(str, enum.Enum):
    POST = "post"
    MUSIC = "music"
    GALLERY = "gallery"


class Sentiment(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class CommentStatus(str, enum.Enum):
    APPROVED = "approved"
    PENDING = "pending"
    SPAM = "spam"


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_type = Column(Enum(TargetType), nullable=False)
    target_id = Column(Integer, nullable=False)  # 对应文章/音乐/图库的 ID
    content = Column(Text, nullable=False)
    sentiment = Column(Enum(Sentiment), default=Sentiment.NEUTRAL)
    status = Column(Enum(CommentStatus), default=CommentStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关联用户
    user = relationship("User", backref="comments")
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.user import User
from app.models.base import Base
import enum

# 在文件顶部导入关联表（避免循环导入）
from app.models.tag import post_tag_association, Tag

class PostStatus(str, enum.Enum):
    PUBLISHED = "published"
    DRAFT = "draft"
    PENDING = "pending"


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    content_md = Column(Text, nullable=False)  # Markdown 原文
    summary = Column(String(500), nullable=True)  # AI 自动生成摘要（预留）
    cover_image = Column(String(500), nullable=True)  # 封面图 URL
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT)

    # 外键：作者
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    author = relationship("User", backref="posts")

    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True, ), default=func.now(), server_default=func.now(),onupdate=func.now())

    # 多对多关系：标签
    tags = relationship("Tag",
                        secondary=post_tag_association,
                        back_populates="posts",
                        lazy="selectin")
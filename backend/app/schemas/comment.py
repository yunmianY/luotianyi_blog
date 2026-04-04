from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.comment import TargetType, Sentiment, CommentStatus


# ---------- 请求模型 ----------
class CommentCreate(BaseModel):
    target_type: TargetType
    target_id: int
    content: str = Field(..., min_length=1, max_length=2000)


class CommentUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    sentiment: Optional[Sentiment] = None
    status: Optional[CommentStatus] = None


# ---------- 响应模型 ----------
class CommentOut(BaseModel):
    id: int
    user_id: int
    username: str = Field(..., alias="user_name")  # 需要从关联用户获取
    target_type: TargetType
    target_id: int
    content: str
    sentiment: Sentiment
    status: CommentStatus
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
        populate_by_name = True


# 管理员专用（包含更多信息）
class CommentAdminOut(CommentOut):
    user_email: str = Field(..., alias="user_email")


from typing import List
from pydantic import BaseModel

class CommentPaginatedResponse(BaseModel):
    items: List[CommentOut]
    total: int
    page: int
    size: int
    pages: int

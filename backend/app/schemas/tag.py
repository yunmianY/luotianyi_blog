from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)


class TagCreate(TagBase):
    pass


class TagUpdate(TagBase):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None


class TagOut(TagBase):
    id: int
    slug: str
    created_at: datetime

    class Config:
        from_attributes = True
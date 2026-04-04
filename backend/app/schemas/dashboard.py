from pydantic import BaseModel
from typing import List
from datetime import date

class DashboardStats(BaseModel):
    total_posts: int
    total_comments: int
    today_visitors: int  # 暂时返回0或后期实现
    pending_comments: int

class DailyCount(BaseModel):
    date: str
    count: int

class DashboardData(BaseModel):
    stats: DashboardStats
    post_trend: List[DailyCount]
    comment_trend: List[DailyCount]
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.db_session import get_db
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import DashboardData, DashboardStats, DailyCount
from app.dependencies import get_current_active_superuser
from app.models.user import User

router = APIRouter(prefix="/admin/dashboard", tags=["仪表盘"])

@router.get("/stats", response_model=DashboardData)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_active_superuser),
    db: AsyncSession = Depends(get_db)
):
    service = DashboardService(db)
    total_posts = await service.get_total_posts()
    total_comments = await service.get_total_comments()
    pending_comments = await service.get_pending_comments()
    # 今日访客暂未实现，返回0
    today_visitors = 0

    post_trend_data = await service.get_post_trend(7)
    comment_trend_data = await service.get_comment_trend(7)

    stats = DashboardStats(
        total_posts=total_posts,
        total_comments=total_comments,
        today_visitors=today_visitors,
        pending_comments=pending_comments
    )

    return DashboardData(
        stats=stats,
        post_trend=[DailyCount(date=d, count=c) for d, c in post_trend_data],
        comment_trend=[DailyCount(date=d, count=c) for d, c in comment_trend_data]
    )
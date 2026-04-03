import redis.asyncio as redis
from backend.app.config import settings

# 创建 Redis 连接池
redis_pool = redis.ConnectionPool(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True
)

async def get_redis() -> redis.Redis:
    """依赖注入：获取 Redis 客户端"""
    return redis.Redis(connection_pool=redis_pool)
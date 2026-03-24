"""缓存服务"""

import logging
import pickle
from typing import Any, Optional
from contextlib import asynccontextmanager

import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from app.core.config import settings

logger = logging.getLogger(__name__)

# Redis连接池
_redis_pool: Optional[ConnectionPool] = None
_redis_client: Optional[redis.Redis] = None


class CacheService:
    """缓存服务类"""

    def __init__(self, redis_client: Optional[redis.Redis] = None):
        self.client = redis_client

    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if not self.client or not settings.ENABLE_CACHE:
            return None

        try:
            data = await self.client.get(key)
            if data:
                return pickle.loads(data)
        except Exception as e:
            logger.error(f"Failed to get cache key {key}: {str(e)}")
        return None

    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """设置缓存值"""
        if not self.client or not settings.ENABLE_CACHE:
            return False

        try:
            data = pickle.dumps(value)
            await self.client.setex(key, expire, data)
            return True
        except Exception as e:
            logger.error(f"Failed to set cache key {key}: {str(e)}")
            return False

    async def delete(self, key: str) -> bool:
        """删除缓存键"""
        if not self.client or not settings.ENABLE_CACHE:
            return False

        try:
            await self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Failed to delete cache key {key}: {str(e)}")
            return False

    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if not self.client or not settings.ENABLE_CACHE:
            return False

        try:
            return await self.client.exists(key) == 1
        except Exception as e:
            logger.error(f"Failed to check cache key {key}: {str(e)}")
            return False

    async def clear_pattern(self, pattern: str) -> int:
        """清除匹配模式的键"""
        if not self.client or not settings.ENABLE_CACHE:
            return 0

        try:
            keys = await self.client.keys(pattern)
            if keys:
                await self.client.delete(*keys)
                return len(keys)
            return 0
        except Exception as e:
            logger.error(f"Failed to clear cache pattern {pattern}: {str(e)}")
            return 0


async def get_redis_client() -> Optional[redis.Redis]:
    """获取Redis客户端"""
    global _redis_client, _redis_pool

    if not settings.ENABLE_CACHE:
        return None

    if _redis_client is None:
        try:
            _redis_pool = ConnectionPool.from_url(
                settings.REDIS_URL,
                max_connections=10,
                decode_responses=False,
            )
            _redis_client = redis.Redis(connection_pool=_redis_pool)
            logger.info("Redis client created")
        except Exception as e:
            logger.error(f"Failed to create Redis client: {str(e)}")
            return None

    return _redis_client


async def init_cache():
    """初始化缓存"""
    global _redis_client

    if not settings.ENABLE_CACHE:
        logger.info("Cache is disabled. Skipping initialization.")
        return

    client = await get_redis_client()
    if client:
        try:
            # 测试连接
            await client.ping()
            logger.info("Cache initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize cache: {str(e)}")
            _redis_client = None
            raise


async def close_cache():
    """关闭缓存连接"""
    global _redis_client, _redis_pool

    if _redis_client:
        await _redis_client.close()
        _redis_client = None
        logger.info("Redis client closed")

    if _redis_pool:
        await _redis_pool.disconnect()
        _redis_pool = None
        logger.info("Redis connection pool disconnected")


async def get_cache() -> CacheService:
    """获取缓存服务实例（依赖注入）"""
    client = await get_redis_client()
    return CacheService(client)


# 全局缓存服务实例
cache_service = CacheService()
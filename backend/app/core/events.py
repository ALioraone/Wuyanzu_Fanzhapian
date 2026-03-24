"""应用启动和关闭事件处理"""

import logging
from typing import Callable, Awaitable

from fastapi import FastAPI

from app.core.config import settings
from app.database.session import init_db, close_db
from app.services.cache_service import init_cache, close_cache

logger = logging.getLogger(__name__)


def create_startup_handler() -> Callable[[FastAPI], Awaitable[None]]:
    """创建启动事件处理器"""
    async def startup(app: FastAPI) -> None:
        logger.info("Application startup")

        # 初始化数据库
        if settings.ENABLE_DATABASE:
            await init_db()
            logger.info("Database initialized")

        # 初始化缓存
        if settings.ENABLE_CACHE:
            await init_cache()
            logger.info("Cache initialized")

        # 初始化存储目录
        if settings.STORAGE_TYPE == "local":
            import os
            os.makedirs(settings.LOCAL_STORAGE_PATH, exist_ok=True)
            logger.info(f"Storage directory created: {settings.LOCAL_STORAGE_PATH}")

        logger.info("Application startup completed")

    return startup


def create_shutdown_handler() -> Callable[[FastAPI], Awaitable[None]]:
    """创建关闭事件处理器"""
    async def shutdown(app: FastAPI) -> None:
        logger.info("Application shutdown")

        # 关闭数据库连接
        if settings.ENABLE_DATABASE:
            await close_db()
            logger.info("Database connections closed")

        # 关闭缓存连接
        if settings.ENABLE_CACHE:
            await close_cache()
            logger.info("Cache connections closed")

        logger.info("Application shutdown completed")

    return shutdown
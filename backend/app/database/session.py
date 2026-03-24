"""数据库会话管理"""

import logging
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# SQLAlchemy基础类
Base = declarative_base()

# 数据库引擎和会话工厂
_async_engine = None
_async_session_factory = None
_sync_engine = None
_sync_session_factory = None


def get_async_engine():
    """获取异步数据库引擎"""
    global _async_engine
    if _async_engine is None and settings.ENABLE_DATABASE:
        try:
            # 根据数据库URL创建异步引擎
            _async_engine = create_async_engine(
                settings.DATABASE_URL,
                echo=settings.DEBUG,
                pool_pre_ping=True,
                pool_recycle=300,
            )
            logger.info("Async database engine created")
        except Exception as e:
            logger.error(f"Failed to create async database engine: {str(e)}")
            raise
    return _async_engine


def get_async_session_factory():
    """获取异步会话工厂"""
    global _async_session_factory
    if _async_session_factory is None and settings.ENABLE_DATABASE:
        engine = get_async_engine()
        if engine:
            _async_session_factory = async_sessionmaker(
                engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autocommit=False,
                autoflush=False,
            )
            logger.info("Async session factory created")
    return _async_session_factory


def get_sync_engine():
    """获取同步数据库引擎（用于迁移等）"""
    global _sync_engine
    if _sync_engine is None and settings.ENABLE_DATABASE:
        try:
            # 将异步URL转换为同步URL（如果使用的是postgresql+asyncpg）
            sync_url = settings.DATABASE_URL.replace("+asyncpg", "").replace("+aiosqlite", "")
            _sync_engine = create_engine(
                sync_url,
                echo=settings.DEBUG,
                pool_pre_ping=True,
                pool_recycle=300,
            )
            logger.info("Sync database engine created")
        except Exception as e:
            logger.error(f"Failed to create sync database engine: {str(e)}")
            raise
    return _sync_engine


def get_sync_session_factory():
    """获取同步会话工厂"""
    global _sync_session_factory
    if _sync_session_factory is None and settings.ENABLE_DATABASE:
        engine = get_sync_engine()
        if engine:
            _sync_session_factory = sessionmaker(
                engine,
                autocommit=False,
                autoflush=False,
            )
            logger.info("Sync session factory created")
    return _sync_session_factory


async def get_async_session() -> Optional[AsyncSession]:
    """获取异步数据库会话（依赖注入）"""
    if not settings.ENABLE_DATABASE:
        #return None
        return

    session_factory = get_async_session_factory()
    if not session_factory:
        #return None
        return
    
    async with session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """初始化数据库"""
    if not settings.ENABLE_DATABASE:
        logger.info("Database is disabled. Skipping initialization.")
        return

    try:
        # 导入所有模型以确保它们被注册
        from app import models  # noqa: F401

        # 创建表（仅适用于开发）
        if settings.DEBUG:
            sync_engine = get_sync_engine()
            if sync_engine:
                Base.metadata.create_all(bind=sync_engine)
                logger.info("Database tables created")

        logger.info("Database initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


async def close_db():
    """关闭数据库连接"""
    global _async_engine, _sync_engine

    if _async_engine:
        await _async_engine.dispose()
        _async_engine = None
        logger.info("Async database engine disposed")

    if _sync_engine:
        _sync_engine.dispose()
        _sync_engine = None
        logger.info("Sync database engine disposed")
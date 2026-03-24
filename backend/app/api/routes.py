"""API路由配置"""

from fastapi import APIRouter

from app.api.endpoints import generation, history, images

# 创建主路由器
api_router = APIRouter()

# 注册子路由
api_router.include_router(generation.router, prefix="/generate", tags=["generation"])
api_router.include_router(history.router, prefix="/history", tags=["history"])
api_router.include_router(images.router, prefix="/images", tags=["images"])
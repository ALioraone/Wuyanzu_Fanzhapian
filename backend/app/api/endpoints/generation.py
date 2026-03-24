"""生成文案和图像的API端点"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field

from app.core.config import settings
from app.agents.workflow_agent import GenerationAgent
from app.services.cache_service import get_cache
from app.services.storage_service import StorageService

logger = logging.getLogger(__name__)

router = APIRouter()


class GenerationRequest(BaseModel):
    """生成请求模型"""
    text: str = Field(..., description="基础词汇或短语", min_length=1, max_length=500)
    style: Optional[str] = Field("abstract", description="文案风格")
    image_style: Optional[str] = Field("artistic", description="图像风格")
    async_mode: Optional[bool] = Field(False, description="是否异步处理")


class GenerationResponse(BaseModel):
    """生成响应模型"""
    request_id: str
    original_text: str
    copywriting: str
    image_prompt: str
    image_url: Optional[str] = None
    status: str
    message: Optional[str] = None


# 初始化Agent和服务
generation_agent = GenerationAgent()
storage_service = StorageService()


@router.post("/", response_model=GenerationResponse)
async def generate_content(
    request: GenerationRequest,
    background_tasks: BackgroundTasks,
    cache=Depends(get_cache),
):
    """
    生成抽象文案和配图

    根据输入的基础词汇，生成抽象文案和相应的配图。
    """
    try:
        # 检查API密钥配置
        if settings.AI_PROVIDER == "claude" and not settings.ANTHROPIC_API_KEY:
            raise HTTPException(
                status_code=400,
                detail="Claude API key not configured. Please set ANTHROPIC_API_KEY in environment variables."
            )

        if settings.IMAGE_GENERATOR == "dalle" and not settings.OPENAI_API_KEY:
            raise HTTPException(
                status_code=400,
                detail="OpenAI API key not configured for DALL-E. Please set OPENAI_API_KEY in environment variables."
            )

        # 生成请求ID
        import uuid
        request_id = str(uuid.uuid4())

        # 异步处理
        if request.async_mode:
            # 将任务加入后台处理
            background_tasks.add_task(
                process_generation_async,
                request_id,
                request.text,
                request.style,
                request.image_style,
                cache
            )

            return GenerationResponse(
                request_id=request_id,
                original_text=request.text,
                copywriting="",
                image_prompt="",
                image_url=None,
                status="processing",
                message="Generation started in background. Use request_id to check status."
            )

        # 同步处理
        result = await process_generation_sync(
            request.text,
            request.style,
            request.image_style,
            cache
        )

        return GenerationResponse(
            request_id=request_id,
            original_text=request.text,
            copywriting=result["copywriting"],
            image_prompt=result["image_prompt"],
            image_url=result["image_url"],
            status="completed",
            message="Generation completed successfully"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Generation failed: {str(e)}"
        )


async def process_generation_sync(
    text: str,
    style: str,
    image_style: str,
    cache
) -> dict:
    """同步处理生成任务"""
    # 检查缓存
    cache_key = f"generation:{text}:{style}:{image_style}"
    cached_result = await cache.get(cache_key)
    if cached_result:
        logger.info(f"Cache hit for key: {cache_key}")
        return cached_result

    # 执行生成流程
    result = await generation_agent.process(
        text=text,
        style=style,
        image_style=image_style
    )

    # 存储结果
    await storage_service.save_generation_result(result)

    # 缓存结果（缓存1小时）
    await cache.set(cache_key, result, expire=3600)

    return result


async def process_generation_async(
    request_id: str,
    text: str,
    style: str,
    image_style: str,
    cache
):
    """异步处理生成任务"""
    try:
        result = await process_generation_sync(text, style, image_style, cache)

        # 存储异步结果
        await cache.set(f"async_result:{request_id}", {
            "status": "completed",
            "result": result
        }, expire=3600)

        logger.info(f"Async generation completed for request_id: {request_id}")

    except Exception as e:
        logger.error(f"Async generation failed for request_id {request_id}: {str(e)}", exc_info=True)
        await cache.set(f"async_result:{request_id}", {
            "status": "failed",
            "error": str(e)
        }, expire=3600)


@router.get("/status/{request_id}")
async def get_generation_status(request_id: str, cache=Depends(get_cache)):
    """获取异步生成任务状态"""
    result = await cache.get(f"async_result:{request_id}")
    if not result:
        raise HTTPException(status_code=404, detail="Request not found")

    return result
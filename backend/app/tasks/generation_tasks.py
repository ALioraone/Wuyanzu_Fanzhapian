"""生成任务定义"""

import logging
import asyncio
from typing import Dict, Any

from celery import shared_task
from app.agents.workflow_agent import GenerationAgent
from app.services.storage_service import StorageService
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def generate_content_task(
    self,
    text: str,
    style: str = "abstract",
    image_style: str = "artistic",
    request_id: str = None,
) -> Dict[str, Any]:
    """
    生成内容的Celery任务

    参数:
        text: 基础词汇
        style: 文案风格
        image_style: 图像风格
        request_id: 请求ID

    返回:
        生成结果
    """
    try:
        logger.info(f"Starting generation task for text: '{text}'")

        # 创建Agent实例
        agent = GenerationAgent()
        storage_service = StorageService()

        # 异步执行生成（在异步任务中运行同步代码）
        async def run_generation():
            return await agent.process(text, style, image_style)

        # 运行异步函数
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(run_generation())
        finally:
            loop.close()

        # 保存结果
        result_id = asyncio.run(storage_service.save_generation_result(result))

        # 更新缓存
        if request_id:
            cache_key = f"async_result:{request_id}"
            asyncio.run(cache_service.set(cache_key, {
                "status": "completed",
                "result": result,
                "result_id": result_id
            }, expire=3600))

        logger.info(f"Generation task completed successfully: {result_id}")
        return {
            "status": "completed",
            "result": result,
            "result_id": result_id
        }

    except Exception as e:
        logger.error(f"Generation task failed: {str(e)}", exc_info=True)

        # 更新缓存为失败状态
        if request_id:
            cache_key = f"async_result:{request_id}"
            asyncio.run(cache_service.set(cache_key, {
                "status": "failed",
                "error": str(e)
            }, expire=3600))

        # 重试（最多3次）
        if self.request.retries < self.max_retries:
            retry_delay = 2 ** self.request.retries  # 指数退避
            logger.info(f"Retrying task in {retry_delay} seconds (attempt {self.request.retries + 1})")
            raise self.retry(exc=e, countdown=retry_delay)
        else:
            logger.error(f"Task failed after {self.max_retries} retries")
            return {
                "status": "failed",
                "error": str(e),
                "retries_exhausted": True
            }


@shared_task
def cleanup_old_results_task(days: int = 7):
    """
    清理旧结果的Celery任务

    参数:
        days: 保留天数
    """
    try:
        logger.info(f"Starting cleanup task for results older than {days} days")

        # 这里需要实现清理逻辑
        # 暂时只记录日志
        logger.info("Cleanup task completed (not implemented)")

        return {
            "status": "completed",
            "message": f"Cleanup task completed for results older than {days} days"
        }
    except Exception as e:
        logger.error(f"Cleanup task failed: {str(e)}", exc_info=True)
        return {
            "status": "failed",
            "error": str(e)
        }


@shared_task
def generate_batch_task(
    texts: list,
    style: str = "abstract",
    image_style: str = "artistic"
) -> Dict[str, Any]:
    """
    批量生成内容的Celery任务

    参数:
        texts: 基础词汇列表
        style: 文案风格
        image_style: 图像风格

    返回:
        批量生成结果
    """
    try:
        logger.info(f"Starting batch generation task for {len(texts)} texts")

        results = []
        for i, text in enumerate(texts):
            try:
                # 调用单个生成任务
                task_result = generate_content_task.apply_async(
                    args=[text, style, image_style],
                    kwargs={"request_id": f"batch_{i}"}
                )
                results.append({
                    "text": text,
                    "task_id": task_result.id,
                    "status": "processing"
                })
            except Exception as e:
                logger.error(f"Failed to create task for text '{text}': {str(e)}")
                results.append({
                    "text": text,
                    "error": str(e),
                    "status": "failed"
                })

        logger.info(f"Batch generation task created {len(results)} subtasks")
        return {
            "status": "processing",
            "total": len(texts),
            "results": results,
            "message": f"Batch generation started for {len(texts)} items"
        }
    except Exception as e:
        logger.error(f"Batch generation task failed: {str(e)}", exc_info=True)
        return {
            "status": "failed",
            "error": str(e)
        }
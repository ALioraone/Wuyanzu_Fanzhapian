"""生成历史记录API端点"""

import logging
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Depends, Query

from app.core.config import settings
from app.services.storage_service import StorageService

logger = logging.getLogger(__name__)

router = APIRouter()
storage_service = StorageService()


@router.get("/")
async def get_generation_history(
    limit: Optional[int] = Query(10, ge=1, le=100),
    offset: Optional[int] = Query(0, ge=0),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    """
    获取生成历史记录

    返回最近的生成结果，支持分页和日期筛选。
    """
    try:
        if not settings.ENABLE_DATABASE:
            raise HTTPException(
                status_code=400,
                detail="Database is not enabled. Enable database to use history features."
            )

        # 设置默认日期范围（最近7天）
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=7)

        history = await storage_service.get_generation_history(
            limit=limit,
            offset=offset,
            start_date=start_date,
            end_date=end_date
        )

        return {
            "metadata": {
                "limit": limit,
                "offset": offset,
                "total": len(history),
                "start_date": start_date,
                "end_date": end_date
            },
            "results": history
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch history: {str(e)}"
        )


@router.get("/{result_id}")
async def get_generation_result(result_id: str):
    """获取特定生成结果的详细信息"""
    try:
        if not settings.ENABLE_DATABASE:
            raise HTTPException(
                status_code=400,
                detail="Database is not enabled. Enable database to use history features."
            )

        result = await storage_service.get_generation_result(result_id)
        if not result:
            raise HTTPException(status_code=404, detail="Result not found")

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch result {result_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch result: {str(e)}"
        )


@router.delete("/{result_id}")
async def delete_generation_result(result_id: str):
    """删除生成结果"""
    try:
        if not settings.ENABLE_DATABASE:
            raise HTTPException(
                status_code=400,
                detail="Database is not enabled. Enable database to use history features."
            )

        success = await storage_service.delete_generation_result(result_id)
        if not success:
            raise HTTPException(status_code=404, detail="Result not found")

        return {"success": True, "message": "Result deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete result {result_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete result: {str(e)}"
        )
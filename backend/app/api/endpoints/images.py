"""图像管理API端点"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.core.config import settings
from app.services.storage_service import StorageService

logger = logging.getLogger(__name__)

router = APIRouter()
storage_service = StorageService()


@router.get("/")
async def list_images(
    limit: Optional[int] = Query(20, ge=1, le=100),
    offset: Optional[int] = Query(0, ge=0),
):
    """
    列出所有生成的图像

    返回图像列表，包含元数据信息。
    """
    try:
        images = await storage_service.list_images(limit=limit, offset=offset)

        return {
            "metadata": {
                "limit": limit,
                "offset": offset,
                "total": len(images)
            },
            "images": images
        }

    except Exception as e:
        logger.error(f"Failed to list images: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list images: {str(e)}"
        )


@router.get("/{image_id}")
async def get_image(image_id: str, download: Optional[bool] = Query(False)):
    """
    获取特定图像

    返回图像文件或URL。
    """
    try:
        image_info = await storage_service.get_image_info(image_id)
        if not image_info:
            raise HTTPException(status_code=404, detail="Image not found")

        # 如果是本地存储，返回文件
        if settings.STORAGE_TYPE == "local" and "local_path" in image_info:
            if download:
                return FileResponse(
                    image_info["local_path"],
                    filename=f"{image_id}.png",
                    media_type="image/png"
                )
            else:
                # 返回图像信息
                return image_info

        # 如果是URL，返回重定向或URL信息
        elif "url" in image_info:
            return image_info

        else:
            raise HTTPException(
                status_code=404,
                detail="Image file not found"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get image {image_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get image: {str(e)}"
        )


@router.delete("/{image_id}")
async def delete_image(image_id: str):
    """删除图像"""
    try:
        success = await storage_service.delete_image(image_id)
        if not success:
            raise HTTPException(status_code=404, detail="Image not found")

        return {"success": True, "message": "Image deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete image {image_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete image: {str(e)}"
        )


@router.get("/{image_id}/thumbnail")
async def get_image_thumbnail(image_id: str, size: Optional[str] = Query("256x256")):
    """
    获取图像缩略图

    返回指定尺寸的缩略图。
    """
    try:
        thumbnail_info = await storage_service.get_image_thumbnail(image_id, size)
        if not thumbnail_info:
            raise HTTPException(status_code=404, detail="Thumbnail not available")

        if "local_path" in thumbnail_info:
            return FileResponse(
                thumbnail_info["local_path"],
                media_type="image/png"
            )
        elif "url" in thumbnail_info:
            return thumbnail_info
        else:
            raise HTTPException(
                status_code=404,
                detail="Thumbnail not found"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get thumbnail for image {image_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get thumbnail: {str(e)}"
        )
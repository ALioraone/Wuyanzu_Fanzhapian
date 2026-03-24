"""存储服务"""

import logging
import os
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path

from app.core.config import settings
from app.database.session import get_async_session

logger = logging.getLogger(__name__)


class StorageService:
    """存储服务类"""

    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.local_storage_path = Path(settings.LOCAL_STORAGE_PATH)

    async def save_generation_result(self, result: Dict[str, Any]) -> str:
        """
        保存生成结果

        返回结果ID
        """
        result_id = str(uuid.uuid4())
        result["id"] = result_id
        result["created_at"] = datetime.now().isoformat()

        # 保存到数据库（如果启用）
        if settings.ENABLE_DATABASE:
            await self._save_to_database(result)

        # 保存图像文件
        if "image_data" in result and result["image_data"]:
            image_id = await self.save_image(result["image_data"], result_id)
            result["image_id"] = image_id
            result["image_url"] = await self.get_image_url(image_id)

        # 保存结果元数据到文件（可选）
        if self.storage_type == "local":
            await self._save_to_local_file(result)

        logger.info(f"Generation result saved: {result_id}")
        return result_id

    async def _save_to_database(self, result: Dict[str, Any]):
        """保存结果到数据库"""
        # 这里需要实现数据库保存逻辑
        # 暂时先记录日志
        logger.info(f"Would save result to database: {result['id']}")
        # TODO: 实现数据库保存

    async def _save_to_local_file(self, result: Dict[str, Any]):
        """保存结果到本地文件"""
        try:
            file_path = self.local_storage_path / "results" / f"{result['id']}.json"
            file_path.parent.mkdir(parents=True, exist_ok=True)

            import json
            import base64
            import copy

            # 创建结果的副本，避免修改原始数据
            result_to_save = copy.deepcopy(result)

            # 将 bytes 字段转换为 base64 字符串
            if "image_data" in result_to_save and isinstance(result_to_save["image_data"], bytes):
                result_to_save["image_data"] = base64.b64encode(result_to_save["image_data"]).decode('utf-8')

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(result_to_save, f, ensure_ascii=False, indent=2)

            logger.debug(f"Result saved to local file: {file_path}")
        except Exception as e:
            logger.error(f"Failed to save result to local file: {str(e)}")

    async def save_image(self, image_data: bytes, result_id: Optional[str] = None) -> str:
        """
        保存图像文件

        返回图像ID
        """
        image_id = str(uuid.uuid4())

        if self.storage_type == "local":
            # 保存到本地文件系统
            file_path = self.local_storage_path / "images" / f"{image_id}.png"
            file_path.parent.mkdir(parents=True, exist_ok=True)

            with open(file_path, 'wb') as f:
                f.write(image_data)

            logger.info(f"Image saved locally: {file_path}")

            # 创建缩略图
            await self._create_thumbnail(file_path, image_id)

        elif self.storage_type == "s3":
            # 保存到S3
            await self._save_to_s3(image_data, image_id)
        else:
            raise ValueError(f"Unsupported storage type: {self.storage_type}")

        # 保存图像元数据到数据库
        if settings.ENABLE_DATABASE:
            await self._save_image_metadata(image_id, result_id)

        return image_id

    async def _save_to_s3(self, image_data: bytes, image_id: str):
        """保存图像到S3"""
        # 这里需要实现S3上传逻辑
        # 暂时先记录日志
        logger.info(f"Would save image to S3: {image_id}")
        # TODO: 实现S3上传

    async def _create_thumbnail(self, image_path: Path, image_id: str):
        """创建缩略图"""
        try:
            from PIL import Image

            with Image.open(image_path) as img:
                # 创建256x256缩略图
                img.thumbnail((256, 256))
                thumbnail_path = self.local_storage_path / "thumbnails" / f"{image_id}.png"
                thumbnail_path.parent.mkdir(parents=True, exist_ok=True)
                img.save(thumbnail_path, "PNG")

                logger.debug(f"Thumbnail created: {thumbnail_path}")
        except Exception as e:
            logger.error(f"Failed to create thumbnail: {str(e)}")

    async def _save_image_metadata(self, image_id: str, result_id: Optional[str]):
        """保存图像元数据到数据库"""
        # TODO: 实现数据库保存
        logger.info(f"Would save image metadata to database: {image_id}")

    async def get_generation_result(self, result_id: str) -> Optional[Dict[str, Any]]:
        """获取生成结果"""
        # 这里需要实现从数据库或文件获取结果的逻辑
        # 暂时返回None
        logger.info(f"Getting generation result: {result_id}")
        return None

    async def get_generation_history(
        self,
        limit: int = 10,
        offset: int = 0,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """获取生成历史"""
        # 这里需要实现从数据库获取历史的逻辑
        # 暂时返回空列表
        logger.info("Getting generation history")
        return []

    async def delete_generation_result(self, result_id: str) -> bool:
        """删除生成结果"""
        logger.info(f"Deleting generation result: {result_id}")
        # TODO: 实现删除逻辑
        return True

    async def get_image_info(self, image_id: str) -> Optional[Dict[str, Any]]:
        """获取图像信息"""
        if self.storage_type == "local":
            image_path = self.local_storage_path / "images" / f"{image_id}.png"
            if image_path.exists():
                return {
                    "id": image_id,
                    "local_path": str(image_path),
                    "url": f"/api/images/{image_id}",
                    "size": image_path.stat().st_size,
                }
        elif self.storage_type == "s3":
            # TODO: 实现S3获取
            return {
                "id": image_id,
                "url": f"https://{settings.S3_BUCKET}.s3.{settings.S3_REGION}.amazonaws.com/images/{image_id}.png"
            }
        return None

    async def list_images(self, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """列出图像"""
        images = []
        if self.storage_type == "local":
            images_dir = self.local_storage_path / "images"
            if images_dir.exists():
                for i, file_path in enumerate(sorted(images_dir.glob("*.png"))):
                    if i >= offset and len(images) < limit:
                        image_id = file_path.stem
                        images.append({
                            "id": image_id,
                            "filename": file_path.name,
                            "size": file_path.stat().st_size,
                            "created_at": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                            "url": f"/api/images/{image_id}"
                        })
        # TODO: 实现S3列表
        return images

    async def delete_image(self, image_id: str) -> bool:
        """删除图像"""
        if self.storage_type == "local":
            image_path = self.local_storage_path / "images" / f"{image_id}.png"
            thumbnail_path = self.local_storage_path / "thumbnails" / f"{image_id}.png"

            try:
                if image_path.exists():
                    image_path.unlink()
                if thumbnail_path.exists():
                    thumbnail_path.unlink()
                logger.info(f"Image deleted: {image_id}")
                return True
            except Exception as e:
                logger.error(f"Failed to delete image {image_id}: {str(e)}")
                return False
        # TODO: 实现S3删除
        return False

    async def get_image_thumbnail(self, image_id: str, size: str = "256x256") -> Optional[Dict[str, Any]]:
        """获取图像缩略图"""
        if self.storage_type == "local":
            thumbnail_path = self.local_storage_path / "thumbnails" / f"{image_id}.png"
            if thumbnail_path.exists():
                return {
                    "id": image_id,
                    "local_path": str(thumbnail_path),
                    "url": f"/api/images/{image_id}/thumbnail",
                    "size": thumbnail_path.stat().st_size,
                }
        # TODO: 实现S3缩略图
        return None

    async def get_image_url(self, image_id: str) -> str:
        """获取图像URL"""
        if self.storage_type == "local":
            return f"/api/images/{image_id}"
        elif self.storage_type == "s3":
            return f"https://{settings.S3_BUCKET}.s3.{settings.S3_REGION}.amazonaws.com/images/{image_id}.png"
        else:
            return f"/api/images/{image_id}"
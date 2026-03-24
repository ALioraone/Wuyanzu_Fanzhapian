"""SQLAlchemy数据库模型"""

from datetime import datetime
from typing import Optional, Dict, Any
import json

from sqlalchemy import Column, String, Text, DateTime, JSON, Integer
from sqlalchemy.sql import func

from app.database.session import Base


class GenerationResultModel(Base):
    """生成结果数据库模型"""
    __tablename__ = "generation_results"

    id = Column(String(36), primary_key=True, index=True)
    original_text = Column(Text, nullable=False)
    copywriting = Column(Text, nullable=False)
    image_prompt = Column(Text, nullable=False)
    image_id = Column(String(36), nullable=True)
    image_url = Column(String(500), nullable=True)
    style = Column(String(100), nullable=True)
    image_style = Column(String(100), nullable=True)
    metadata = Column(JSON, nullable=True, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "original_text": self.original_text,
            "copywriting": self.copywriting,
            "image_prompt": self.image_prompt,
            "image_id": self.image_id,
            "image_url": self.image_url,
            "style": self.style,
            "image_style": self.image_style,
            "metadata": self.metadata or {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ImageModel(Base):
    """图像数据库模型"""
    __tablename__ = "images"

    id = Column(String(36), primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_path = Column(String(500), nullable=True)
    url = Column(String(500), nullable=False)
    thumbnail_url = Column(String(500), nullable=True)
    generation_result_id = Column(String(36), nullable=True, index=True)
    metadata = Column(JSON, nullable=True, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "id": self.id,
            "filename": self.filename,
            "file_size": self.file_size,
            "file_path": self.file_path,
            "url": self.url,
            "thumbnail_url": self.thumbnail_url,
            "generation_result_id": self.generation_result_id,
            "metadata": self.metadata or {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class APILogModel(Base):
    """API日志数据库模型"""
    __tablename__ = "api_logs"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    endpoint = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)
    status_code = Column(Integer, nullable=False)
    request_data = Column(JSON, nullable=True)
    response_data = Column(Text, nullable=True)
    client_ip = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    duration_ms = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
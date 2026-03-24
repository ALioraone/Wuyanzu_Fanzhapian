"""Pydantic数据模型"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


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


class GenerationResult(BaseModel):
    """生成结果模型"""
    id: str
    original_text: str
    copywriting: str
    image_prompt: str
    image_id: Optional[str] = None
    image_url: Optional[str] = None
    style: Optional[str] = None
    image_style: Optional[str] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class ImageInfo(BaseModel):
    """图像信息模型"""
    id: str
    filename: str
    size: int
    url: str
    thumbnail_url: Optional[str] = None
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class HistoryResponse(BaseModel):
    """历史记录响应模型"""
    metadata: Dict[str, Any]
    results: List[GenerationResult]


class ErrorResponse(BaseModel):
    """错误响应模型"""
    detail: str
    error_code: Optional[str] = None


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str
    service: str
    version: str
    timestamp: datetime


class ConfigResponse(BaseModel):
    """配置响应模型"""
    enabled_features: Dict[str, bool]
    ai_provider: str
    image_generator: str
    storage_type: str
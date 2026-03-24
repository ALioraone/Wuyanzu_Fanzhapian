"""应用配置管理"""

from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用设置"""

    # 应用配置
    APP_NAME: str = "Abstract Copywriting Generator"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    LOG_LEVEL: str = "info"

    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost:3000", "http://localhost:8000"]

    # 数据库配置
    ENABLE_DATABASE: bool = True
    DATABASE_URL: str = "sqlite:///./app.db"

    # 缓存配置
    ENABLE_CACHE: bool = True
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI服务配置
    AI_PROVIDER: str = "claude"  # claude, openai, qianwen, deepseek
    ANTHROPIC_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    DASHSCOPE_API_KEY: Optional[str] = None  # 阿里云灵积平台API密钥
    DEEPSEEK_API_KEY: Optional[str] = None  # Deepseek API密钥

    # 图像生成配置
    IMAGE_GENERATOR: str = "dalle"  # dalle, stable_diffusion, wanxiang, seed_dream
    IMAGE_SIZE: str = "1024x1024"
    IMAGE_QUALITY: str = "standard"
    STABLE_DIFFUSION_API_URL: str = "http://localhost:7860"
    SEEDDREAM_API_KEY: Optional[str] = None  # SeedDream 5.0 API密钥
    SEEDDREAM_API_URL: str = "https://api.seeddream.ai/v1"  # SeedDream API地址

    # 存储配置
    STORAGE_TYPE: str = "local"  # local 或 s3
    LOCAL_STORAGE_PATH: str = "./storage"
    S3_BUCKET: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_REGION: str = "us-east-1"

    # 任务队列配置
    ENABLE_CELERY: bool = True
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # 速率限制
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 10
    RATE_LIMIT_PERIOD: int = 60  # 秒

    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """将逗号分隔的字符串转换为列表，或直接返回列表"""
        if isinstance(v, str):
            # 如果是JSON字符串，尝试解析
            if v.startswith('[') and v.endswith(']'):
                import json
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            # 否则按逗号分隔
            return [item.strip() for item in v.split(',') if item.strip()]
        return v

    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局设置实例
settings = Settings()
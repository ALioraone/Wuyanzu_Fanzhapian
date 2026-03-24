"""Celery任务队列配置"""

import os
import logging
from celery import Celery
from celery.signals import after_setup_task_logger, after_setup_logger

from app.core.config import settings

logger = logging.getLogger(__name__)

# 创建Celery应用
celery_app = Celery(
    'abstract_generator',
    broker=settings.CELERY_BROKER_URL if settings.ENABLE_CELERY else 'memory://',
    backend=settings.CELERY_RESULT_BACKEND if settings.ENABLE_CELERY else 'cache+memory://',
    include=['app.tasks.generation_tasks']
)

# 配置Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5分钟超时
    task_soft_time_limit=240,  # 4分钟软超时
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    task_acks_late=True,
    worker_send_task_events=True,
    task_send_sent_event=True,
    broker_connection_retry_on_startup=True,
)

# 配置日志
@after_setup_task_logger.connect
def setup_task_logger(logger, *args, **kwargs):
    """配置任务日志"""
    logger.setLevel(logging.INFO)


@after_setup_logger.connect
def setup_logger(logger, *args, **kwargs):
    """配置Celery日志"""
    logger.setLevel(logging.INFO)


# 只有在启用Celery时才配置Redis
if settings.ENABLE_CELERY:
    celery_app.conf.update(
        broker_connection_retry=True,
        broker_connection_max_retries=10,
        result_expires=3600,  # 结果过期时间1小时
    )
else:
    # 使用内存broker
    celery_app.conf.update(
        broker_url='memory://',
        result_backend='cache+memory://',
        task_always_eager=True,  # 同步执行
    )


if __name__ == '__main__':
    celery_app.start()
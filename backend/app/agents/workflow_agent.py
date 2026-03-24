"""Agent工作流协调器"""

import logging
from typing import Dict, Any, Optional

from app.core.config import settings
from app.agents.copywriting_agent import CopywritingAgent
from app.agents.image_agent import ImageAgent

logger = logging.getLogger(__name__)


class GenerationAgent:
    """生成Agent协调器"""

    def __init__(self):
        self.copywriting_agent = CopywritingAgent()
        self.image_agent = ImageAgent()

    async def process(
        self,
        text: str,
        style: str = "abstract",
        image_style: str = "artistic",
    ) -> Dict[str, Any]:
        """
        处理生成流程

        参数:
            text: 基础词汇
            style: 文案风格
            image_style: 图像风格

        返回:
            生成结果字典
        """
        logger.info(f"Starting generation process for text: '{text}'")

        try:
            # 步骤1: 生成文案
            logger.info("Step 1: Generating copywriting...")
            copywriting = await self.copywriting_agent.generate(
                text=text,
                style=style
            )

            # 步骤2: 生成图像提示词
            logger.info("Step 2: Creating image prompt...")
            image_prompt = await self.copywriting_agent.create_image_prompt(
                copywriting=copywriting,
                image_style=image_style
            )

            # 步骤3: 生成图像
            logger.info("Step 3: Generating image...")
            image_result = await self.image_agent.generate(
                prompt=image_prompt,
                style=image_style
            )

            # 步骤4: 整合结果
            result = {
                "original_text": text,
                "copywriting": copywriting,
                "image_prompt": image_prompt,
                "image_data": image_result.get("image_data"),
                "image_url": image_result.get("image_url"),
                "style": style,
                "image_style": image_style,
                "metadata": {
                    "ai_provider": settings.AI_PROVIDER,
                    "image_generator": settings.IMAGE_GENERATOR,
                    "image_size": settings.IMAGE_SIZE,
                }
            }

            logger.info("Generation process completed successfully")
            return result

        except Exception as e:
            logger.error(f"Generation process failed: {str(e)}", exc_info=True)
            raise


class AsyncGenerationAgent(GenerationAgent):
    """异步生成Agent"""

    async def process_async(
        self,
        text: str,
        style: str = "abstract",
        image_style: str = "artistic",
        callback_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        异步处理生成流程

        参数:
            text: 基础词汇
            style: 文案风格
            image_style: 图像风格
            callback_url: 回调URL（可选）

        返回:
            包含任务ID的字典
        """
        import uuid
        task_id = str(uuid.uuid4())

        # 在实际实现中，这里会将任务发送到任务队列
        # 暂时使用同步处理
        result = await self.process(text, style, image_style)

        # 如果有回调URL，可以发送结果
        if callback_url:
            # 在实际实现中，这里会异步发送HTTP请求
            logger.info(f"Would send result to callback URL: {callback_url}")

        return {
            "task_id": task_id,
            "status": "completed",
            "result": result
        }
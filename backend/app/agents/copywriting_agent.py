"""文案生成Agent"""

import logging
from typing import Optional

from app.core.config import settings
from app.utils.prompts import get_copywriting_prompt, get_image_prompt_prompt

logger = logging.getLogger(__name__)


class CopywritingAgent:
    """文案生成Agent"""

    def __init__(self):
        self.ai_provider = settings.AI_PROVIDER

    async def generate(self, text: str, style: str = "abstract") -> str:
        """
        生成抽象文案

        参数:
            text: 基础词汇
            style: 文案风格

        返回:
            生成的文案
        """
        logger.info(f"Generating copywriting for text: '{text}' with style: {style}")

        if self.ai_provider == "claude":
            return await self._generate_with_claude(text, style)
        elif self.ai_provider == "openai":
            return await self._generate_with_openai(text, style)
        elif self.ai_provider == "qianwen":
            return await self._generate_with_qianwen(text, style)
        elif self.ai_provider == "deepseek":
            return await self._generate_with_deepseek(text, style)
        else:
            raise ValueError(f"Unsupported AI provider: {self.ai_provider}")

    async def create_image_prompt(self, copywriting: str, image_style: str = "artistic") -> str:
        """
        根据文案创建图像提示词

        参数:
            copywriting: 生成的文案
            image_style: 图像风格

        返回:
            图像生成提示词
        """
        logger.info(f"Creating image prompt for copywriting with style: {image_style}")

        if self.ai_provider == "claude":
            return await self._create_image_prompt_with_claude(copywriting, image_style)
        elif self.ai_provider == "openai":
            return await self._create_image_prompt_with_openai(copywriting, image_style)
        elif self.ai_provider == "qianwen":
            return await self._create_image_prompt_with_qianwen(copywriting, image_style)
        elif self.ai_provider == "deepseek":
            return await self._create_image_prompt_with_deepseek(copywriting, image_style)
        else:
            raise ValueError(f"Unsupported AI provider: {self.ai_provider}")

    async def _generate_with_claude(self, text: str, style: str) -> str:
        """使用Claude API生成文案"""
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("Claude API key not configured")

        try:
            import anthropic

            client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

            prompt = get_copywriting_prompt(text, style)

            response = await client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                temperature=0.8,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.content and len(response.content) > 0:
                copywriting = response.content[0].text.strip()
                logger.info(f"Copywriting generated with Claude: {len(copywriting)} characters")
                return copywriting
            else:
                raise ValueError("Empty response from Claude API")

        except Exception as e:
            logger.error(f"Claude API call failed: {str(e)}", exc_info=True)
            raise

    async def _generate_with_openai(self, text: str, style: str) -> str:
        """使用OpenAI API生成文案"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

            prompt = get_copywriting_prompt(text, style)

            response = await client.chat.completions.create(
                model="gpt-4",
                max_tokens=1000,
                temperature=0.8,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.choices and len(response.choices) > 0:
                copywriting = response.choices[0].message.content.strip()
                logger.info(f"Copywriting generated with OpenAI: {len(copywriting)} characters")
                return copywriting
            else:
                raise ValueError("Empty response from OpenAI API")

        except Exception as e:
            logger.error(f"OpenAI API call failed: {str(e)}", exc_info=True)
            raise

    async def _create_image_prompt_with_claude(self, copywriting: str, image_style: str) -> str:
        """使用Claude API创建图像提示词"""
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("Claude API key not configured")

        try:
            import anthropic

            client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

            prompt = get_image_prompt_prompt(copywriting, image_style)

            response = await client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.content and len(response.content) > 0:
                image_prompt = response.content[0].text.strip()
                logger.info(f"Image prompt generated with Claude: {image_prompt}")
                return image_prompt
            else:
                raise ValueError("Empty response from Claude API")

        except Exception as e:
            logger.error(f"Claude API call for image prompt failed: {str(e)}", exc_info=True)
            # 返回一个简单的提示词作为后备
            return f"{image_style} style image representing: {copywriting[:100]}..."

    async def _create_image_prompt_with_openai(self, copywriting: str, image_style: str) -> str:
        """使用OpenAI API创建图像提示词"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

            prompt = get_image_prompt_prompt(copywriting, image_style)

            response = await client.chat.completions.create(
                model="gpt-4",
                max_tokens=500,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.choices and len(response.choices) > 0:
                image_prompt = response.choices[0].message.content.strip()
                logger.info(f"Image prompt generated with OpenAI: {image_prompt}")
                return image_prompt
            else:
                raise ValueError("Empty response from OpenAI API")

        except Exception as e:
            logger.error(f"OpenAI API call for image prompt failed: {str(e)}", exc_info=True)
            # 返回一个简单的提示词作为后备
            return f"{image_style} style image representing: {copywriting[:100]}..."

    async def _generate_with_qianwen(self, text: str, style: str) -> str:
        """使用通义千问API生成文案"""
        if not settings.DASHSCOPE_API_KEY:
            raise ValueError("DashScope API key not configured for Qianwen")

        try:
            import dashscope

            # 设置API密钥
            dashscope.api_key = settings.DASHSCOPE_API_KEY

            prompt = get_copywriting_prompt(text, style)

            # 调用通义千问API
            response = dashscope.Generation.call(
                model="qwen-max",  # 或 qwen-plus, qwen-turbo
                prompt=prompt,
                max_tokens=1000,
                temperature=0.8,
                top_p=0.8,
                result_format="message"
            )

            if response.status_code == 200 and response.output:
                if hasattr(response.output, 'choices') and response.output.choices:
                    copywriting = response.output.choices[0].message.content.strip()
                elif hasattr(response.output, 'text'):
                    copywriting = response.output.text.strip()
                else:
                    raise ValueError("Unexpected response format from Qianwen API")

                logger.info(f"Copywriting generated with Qianwen: {len(copywriting)} characters")
                return copywriting
            else:
                error_msg = response.message if hasattr(response, 'message') else "Unknown error"
                raise ValueError(f"Qianwen API error: {error_msg}")

        except Exception as e:
            logger.error(f"Qianwen API call failed: {str(e)}", exc_info=True)
            raise

    async def _create_image_prompt_with_qianwen(self, copywriting: str, image_style: str) -> str:
        """使用通义千问API创建图像提示词"""
        if not settings.DASHSCOPE_API_KEY:
            raise ValueError("DashScope API key not configured for Qianwen")

        try:
            import dashscope

            # 设置API密钥
            dashscope.api_key = settings.DASHSCOPE_API_KEY

            prompt = get_image_prompt_prompt(copywriting, image_style)

            # 调用通义千问API
            response = dashscope.Generation.call(
                model="qwen-max",
                prompt=prompt,
                max_tokens=500,
                temperature=0.7,
                top_p=0.8,
                result_format="message"
            )

            if response.status_code == 200 and response.output:
                if hasattr(response.output, 'choices') and response.output.choices:
                    image_prompt = response.output.choices[0].message.content.strip()
                elif hasattr(response.output, 'text'):
                    image_prompt = response.output.text.strip()
                else:
                    raise ValueError("Unexpected response format from Qianwen API")

                logger.info(f"Image prompt generated with Qianwen: {image_prompt}")
                return image_prompt
            else:
                error_msg = response.message if hasattr(response, 'message') else "Unknown error"
                raise ValueError(f"Qianwen API error: {error_msg}")

        except Exception as e:
            logger.error(f"Qianwen API call for image prompt failed: {str(e)}", exc_info=True)
            # 返回一个简单的提示词作为后备
            return f"{image_style} style image representing: {copywriting[:100]}..."

    async def _generate_with_deepseek(self, text: str, style: str) -> str:
        """使用Deepseek API生成文案"""
        if not settings.DEEPSEEK_API_KEY:
            raise ValueError("Deepseek API key not configured")

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(
                api_key=settings.DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )

            prompt = get_copywriting_prompt(text, style)

            response = await client.chat.completions.create(
                model="deepseek-chat",
                max_tokens=1000,
                temperature=0.8,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.choices and len(response.choices) > 0:
                copywriting = response.choices[0].message.content.strip()
                logger.info(f"Copywriting generated with Deepseek: {len(copywriting)} characters")
                return copywriting
            else:
                raise ValueError("Empty response from Deepseek API")

        except Exception as e:
            logger.error(f"Deepseek API call failed: {str(e)}", exc_info=True)
            raise

    async def _create_image_prompt_with_deepseek(self, copywriting: str, image_style: str) -> str:
        """使用Deepseek API创建图像提示词"""
        if not settings.DEEPSEEK_API_KEY:
            raise ValueError("Deepseek API key not configured")

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(
                api_key=settings.DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )

            prompt = get_image_prompt_prompt(copywriting, image_style)

            response = await client.chat.completions.create(
                model="deepseek-chat",
                max_tokens=500,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            if response.choices and len(response.choices) > 0:
                image_prompt = response.choices[0].message.content.strip()
                logger.info(f"Image prompt generated with Deepseek: {image_prompt}")
                return image_prompt
            else:
                raise ValueError("Empty response from Deepseek API")

        except Exception as e:
            logger.error(f"Deepseek API call for image prompt failed: {str(e)}", exc_info=True)
            # 返回一个简单的提示词作为后备
            return f"{image_style} style image representing: {copywriting[:100]}..."
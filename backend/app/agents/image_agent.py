"""图像生成Agent"""

import logging
import io
from typing import Dict, Any, Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class ImageAgent:
    """图像生成Agent"""

    def __init__(self):
        self.image_generator = settings.IMAGE_GENERATOR

    async def generate(self, prompt: str, style: str = "artistic") -> Dict[str, Any]:
        """
        生成图像

        参数:
            prompt: 图像提示词
            style: 图像风格

        返回:
            包含图像数据和URL的字典
        """
        logger.info(f"Generating image for prompt: '{prompt[:50]}...' with style: {style}")

        if self.image_generator == "dalle":
            return await self._generate_with_dalle(prompt, style)
        elif self.image_generator == "stable_diffusion":
            return await self._generate_with_stable_diffusion(prompt, style)
        elif self.image_generator == "wanxiang":
            return await self._generate_with_wanxiang(prompt, style)
        elif self.image_generator == "seed_dream":
            return await self._generate_with_seed_dream(prompt, style)
        else:
            raise ValueError(f"Unsupported image generator: {self.image_generator}")

    async def _generate_with_dalle(self, prompt: str, style: str) -> Dict[str, Any]:
        """使用DALL-E生成图像"""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured for DALL-E")

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

            # 根据配置解析图像尺寸
            width, height = self._parse_image_size(settings.IMAGE_SIZE)

            # 增强提示词
            enhanced_prompt = self._enhance_prompt(prompt, style)

            logger.info(f"Calling DALL-E API with prompt: {enhanced_prompt}")

            response = await client.images.generate(
                model="dall-e-3",
                prompt=enhanced_prompt,
                size=f"{width}x{height}",
                quality=settings.IMAGE_QUALITY,
                n=1,
                response_format="url"
            )

            if response.data and len(response.data) > 0:
                image_url = response.data[0].url
                logger.info(f"Image generated with DALL-E: {image_url}")

                # 下载图像数据
                image_data = await self._download_image(image_url)

                return {
                    "image_url": image_url,
                    "image_data": image_data,
                    "generator": "dall-e-3",
                    "size": settings.IMAGE_SIZE,
                    "prompt": enhanced_prompt,
                }
            else:
                raise ValueError("Empty response from DALL-E API")

        except Exception as e:
            logger.error(f"DALL-E API call failed: {str(e)}", exc_info=True)
            raise

    async def _generate_with_stable_diffusion(self, prompt: str, style: str) -> Dict[str, Any]:
        """使用Stable Diffusion生成图像"""
        try:
            import httpx

            # 增强提示词
            enhanced_prompt = self._enhance_prompt(prompt, style)

            logger.info(f"Calling Stable Diffusion API with prompt: {enhanced_prompt}")

            # 根据配置决定使用本地还是云端API
            api_url = settings.STABLE_DIFFUSION_API_URL

            # 准备请求数据
            request_data = {
                "prompt": enhanced_prompt,
                "negative_prompt": self._get_negative_prompt(style),
                "steps": 30,
                "width": 1024,
                "height": 1024,
                "cfg_scale": 7,
                "sampler_name": "DPM++ 2M Karras",
                "seed": -1,
            }

            async with httpx.AsyncClient(timeout=120.0) as client:
                # 调用Stable Diffusion API
                response = await client.post(
                    f"{api_url}/sdapi/v1/txt2img",
                    json=request_data,
                    headers={"Content-Type": "application/json"}
                )

                response.raise_for_status()
                result = response.json()

                if "images" in result and len(result["images"]) > 0:
                    # 提取base64编码的图像数据
                    import base64
                    image_base64 = result["images"][0]
                    image_data = base64.b64decode(image_base64)

                    # 生成图像URL（本地存储的情况下）
                    import uuid
                    image_id = str(uuid.uuid4())
                    image_url = f"/api/images/{image_id}"

                    logger.info(f"Image generated with Stable Diffusion: {image_url}")

                    return {
                        "image_url": image_url,
                        "image_data": image_data,
                        "generator": "stable_diffusion",
                        "size": settings.IMAGE_SIZE,
                        "prompt": enhanced_prompt,
                        "parameters": result.get("parameters", {}),
                    }
                else:
                    raise ValueError("No images in Stable Diffusion response")

        except Exception as e:
            logger.error(f"Stable Diffusion API call failed: {str(e)}", exc_info=True)
            # 返回占位图像作为后备
            return await self._generate_placeholder_image(prompt, style)

    def _parse_image_size(self, size_str: str) -> tuple[int, int]:
        """解析图像尺寸字符串"""
        try:
            width_str, height_str = size_str.split('x')
            return int(width_str), int(height_str)
        except Exception:
            # 默认尺寸
            return 1024, 1024

    def _enhance_prompt(self, prompt: str, style: str) -> str:
        """增强提示词"""
        style_mappings = {
            "artistic": "masterpiece, best quality, artistic, beautiful, detailed",
            "realistic": "photorealistic, realistic, detailed, professional photography",
            "minimalist": "minimalist, simple, clean, elegant, modern",
            "abstract": "abstract art, modern art, creative, expressive, colorful",
            "fantasy": "fantasy art, magical, mystical, epic, imaginative",
            "cyberpunk": "cyberpunk, futuristic, neon, dystopian, high tech",
        }

        style_enhancement = style_mappings.get(style, style_mappings["artistic"])

        return f"{style_enhancement}, {prompt}"

    def _get_negative_prompt(self, style: str) -> str:
        """获取负向提示词"""
        base_negative = "worst quality, low quality, normal quality, watermark, signature, text, error, blurry, jpeg artifacts, ugly, duplicate, morbid, mutilated, extra fingers, mutated hands, poorly drawn hands, poorly drawn face, deformed, bad anatomy, disfigured, extra limbs, cloned face, gross proportions, malformed limbs, missing arms, missing legs, extra arms, extra legs, fused fingers, too many fingers, long neck"

        style_specific = {
            "realistic": "painting, drawing, sketch, cartoon, anime, 3d render",
            "artistic": "photograph, photo, realistic, photorealistic",
            "abstract": "realistic, photorealistic, photograph, clear objects",
        }

        specific = style_specific.get(style, "")
        if specific:
            return f"{base_negative}, {specific}"
        return base_negative

    async def _download_image(self, url: str) -> bytes:
        """下载图像数据"""
        try:
            import httpx

            async with httpx.AsyncClient() as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.content
        except Exception as e:
            logger.error(f"Failed to download image from {url}: {str(e)}")
            # 返回空字节作为后备
            return b""

    async def _generate_placeholder_image(self, prompt: str, style: str) -> Dict[str, Any]:
        """生成占位图像（用于API失败时）"""
        logger.warning(f"Generating placeholder image for prompt: {prompt}")

        try:
            from PIL import Image, ImageDraw, ImageFont
            import io

            # 创建简单图像
            width, height = self._parse_image_size(settings.IMAGE_SIZE)
            image = Image.new('RGB', (width, height), color='#2c3e50')
            draw = ImageDraw.Draw(image)

            # 添加文字
            try:
                # 尝试加载字体
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()

            # 绘制文字
            text = f"Placeholder for:\n{prompt[:50]}..."
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            text_position = ((width - text_width) // 2, (height - text_height) // 2)

            draw.text(text_position, text, fill='#ecf0f1', font=font)

            # 保存到字节流
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            image_data = img_byte_arr.getvalue()

            return {
                "image_url": None,
                "image_data": image_data,
                "generator": "placeholder",
                "size": settings.IMAGE_SIZE,
                "prompt": prompt,
                "note": "This is a placeholder image generated due to API failure",
            }

        except Exception as e:
            logger.error(f"Failed to generate placeholder image: {str(e)}")
            # 返回空数据
            return {
                "image_url": None,
                "image_data": b"",
                "generator": "failed",
                "size": settings.IMAGE_SIZE,
                "prompt": prompt,
                "error": str(e),
            }

    async def _generate_with_seed_dream(self, prompt: str, style: str) -> Dict[str, Any]:
        """使用SeedDream 5.0生成图像"""
        if not settings.SEEDDREAM_API_KEY:
            raise ValueError("SeedDream API key not configured")

        try:
            from openai import AsyncOpenAI

            # SeedDream使用OpenAI兼容的API
            client = AsyncOpenAI(
                api_key=settings.SEEDDREAM_API_KEY,
                base_url=settings.SEEDDREAM_API_URL
            )

            # 增强提示词
            enhanced_prompt = self._enhance_prompt(prompt, style)

            logger.info(f"Calling SeedDream API with prompt: {enhanced_prompt}")

            # SeedDream API 简化参数，只保留 model 和 prompt
            response = await client.images.generate(
                model="claude-4-sonnet",  # 模型名称可能需要调整
                prompt=enhanced_prompt
            )

            if response.data and len(response.data) > 0:
                image_url = response.data[0].url
                logger.info(f"Image generated with SeedDream: {image_url}")

                # 下载图像数据
                image_data = await self._download_image(image_url)

                return {
                    "image_url": image_url,
                    "image_data": image_data,
                    "generator": "seed_dream_5.0",
                    "size": settings.IMAGE_SIZE,
                    "prompt": enhanced_prompt,
                }
            else:
                raise ValueError("Empty response from SeedDream API")

        except Exception as e:
            logger.error(f"SeedDream API call failed: {str(e)}", exc_info=True)
            # 返回占位图像作为后备
            return await self._generate_placeholder_image(prompt, style)

    async def _generate_with_wanxiang(self, prompt: str, style: str) -> Dict[str, Any]:
        """使用阿里云万象生成图像（未实现）"""
        logger.warning("Wanxiang image generator is not implemented, using placeholder")
        # 返回占位图像
        return await self._generate_placeholder_image(prompt, style)
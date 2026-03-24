"""提示词模板"""

def get_copywriting_prompt(text: str, style: str = "abstract") -> str:
    """
    获取文案生成提示词

    参数:
        text: 基础词汇
        style: 文案风格

    返回:
        提示词字符串
    """
    style_descriptions = {
        "abstract": "抽象、富有诗意、充满想象力的",
        "poetic": "诗意的、优美的、有韵律的",
        "professional": "专业的、正式的、商务风格的",
        "creative": "创意的、新颖的、引人注目的",
        "minimalist": "极简的、简洁的、直接的",
        "emotional": "情感的、感人的、有感染力的",
        "humorous": "幽默的、风趣的、轻松的",
        "inspirational": "激励人心的、鼓舞的、积极的",
    }

    style_desc = style_descriptions.get(style, style_descriptions["abstract"])

    return f"""请根据以下基础词汇或短语，创作一段{style_desc}文案。

基础词汇/短语："{text}"

要求：
1. 文案长度为100-300字
2. 保持{style_desc}风格
3. 语言优美、富有感染力
4. 可以适当扩展和发挥，但要与基础词汇相关
5. 避免直接解释或重复基础词汇

请直接输出文案内容，不要添加任何解释或标记。"""


def get_image_prompt_prompt(copywriting: str, image_style: str = "artistic") -> str:
    """
    获取图像提示词生成提示词

    参数:
        copywriting: 生成的文案
        image_style: 图像风格

    返回:
        提示词字符串
    """
    style_descriptions = {
        "artistic": "艺术风格，如油画、水彩画",
        "realistic": "写实风格，如摄影作品",
        "minimalist": "极简风格，简洁的线条和色彩",
        "abstract": "抽象风格，现代艺术",
        "fantasy": "奇幻风格，充满想象力的场景",
        "cyberpunk": "赛博朋克风格，未来科技感",
        "impressionist": "印象派风格，光影效果",
        "surreal": "超现实主义风格，梦幻场景",
    }

    style_desc = style_descriptions.get(image_style, style_descriptions["artistic"])

    return f"""请根据以下文案，创作一个适合图像生成的提示词。

文案内容：
"{copywriting}"

要求：
1. 提示词适合用于AI图像生成（如DALL-E、Stable Diffusion）
2. 体现{style_desc}
3. 包含具体的视觉元素、色彩、构图描述
4. 长度在50-100字之间
5. 使用英文（因为大多数AI图像生成器对英文提示词响应更好）
6. 避免抽象概念，尽量具体描述视觉元素

请直接输出图像生成提示词，不要添加任何解释或标记。"""


def get_style_options() -> dict:
    """获取可用的风格选项"""
    return {
        "copywriting_styles": [
            "abstract", "poetic", "professional", "creative",
            "minimalist", "emotional", "humorous", "inspirational"
        ],
        "image_styles": [
            "artistic", "realistic", "minimalist", "abstract",
            "fantasy", "cyberpunk", "impressionist", "surreal"
        ]
    }


def get_system_prompt() -> str:
    """获取系统提示词"""
    return """你是一个专业的文案创作和图像提示词生成助手。请根据用户提供的基础词汇和风格要求，创作高质量的文案和图像提示词。保持创造性和专业性。"""
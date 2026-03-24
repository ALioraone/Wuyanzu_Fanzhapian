#!/usr/bin/env python3
"""测试所有模块的导入"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试所有主要模块的导入"""
    modules_to_test = [
        ("app.core.config", "settings"),
        ("app.core.events", "create_startup_handler"),
        ("app.database.session", "get_async_session"),
        ("app.services.cache_service", "CacheService"),
        ("app.services.storage_service", "StorageService"),
        ("app.agents.workflow_agent", "GenerationAgent"),
        ("app.agents.copywriting_agent", "CopywritingAgent"),
        ("app.agents.image_agent", "ImageAgent"),
        ("app.utils.prompts", "get_copywriting_prompt"),
        ("app.api.endpoints.generation", "router"),
        ("app.api.endpoints.history", "router"),
        ("app.api.endpoints.images", "router"),
    ]

    print("测试模块导入...")

    errors = []
    for module_name, attr_name in modules_to_test:
        try:
            module = __import__(module_name, fromlist=[attr_name])
            print(f"✓ {module_name} 导入成功")

            # 如果指定了属性名，尝试获取
            if attr_name:
                getattr(module, attr_name)
                print(f"  ✓ 属性 {attr_name} 存在")

        except ImportError as e:
            error_msg = f"✗ {module_name} 导入失败: {e}"
            print(error_msg)
            errors.append(error_msg)
        except AttributeError as e:
            error_msg = f"✗ {module_name} 缺少属性 {attr_name}: {e}"
            print(error_msg)
            errors.append(error_msg)
        except Exception as e:
            error_msg = f"✗ {module_name} 未知错误: {e}"
            print(error_msg)
            errors.append(error_msg)

    print(f"\n总共测试 {len(modules_to_test)} 个模块")
    if errors:
        print(f"发现 {len(errors)} 个错误:")
        for error in errors:
            print(f"  {error}")
        return False
    else:
        print("所有模块导入成功！")
        return True

def test_config():
    """测试配置加载"""
    print("\n测试配置加载...")
    try:
        from app.core.config import settings
        print(f"✓ 配置加载成功")
        print(f"  应用名称: {settings.APP_NAME}")
        print(f"  调试模式: {settings.DEBUG}")
        print(f"  AI提供商: {settings.AI_PROVIDER}")
        print(f"  图像生成器: {settings.IMAGE_GENERATOR}")
        return True
    except Exception as e:
        print(f"✗ 配置加载失败: {e}")
        return False

def test_prompts():
    """测试提示词生成"""
    print("\n测试提示词生成...")
    try:
        from app.utils.prompts import get_copywriting_prompt, get_image_prompt_prompt

        prompt1 = get_copywriting_prompt("梦想与希望", "poetic")
        print(f"✓ 文案提示词生成成功 (长度: {len(prompt1)})")

        prompt2 = get_image_prompt_prompt("这是一段测试文案", "artistic")
        print(f"✓ 图像提示词生成成功 (长度: {len(prompt2)})")

        return True
    except Exception as e:
        print(f"✗ 提示词生成失败: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("抽象文案与配图生成器 - 导入测试")
    print("=" * 60)

    success = True

    if not test_imports():
        success = False

    if not test_config():
        success = False

    if not test_prompts():
        success = False

    print("\n" + "=" * 60)
    if success:
        print("所有测试通过！代码结构完整。")
        print("\n下一步：")
        print("1. 安装依赖: pip install -e .")
        print("2. 配置环境变量: cp .env.example .env")
        print("3. 启动服务: uvicorn app.main:app --reload")
        sys.exit(0)
    else:
        print("测试失败，请检查代码。")
        sys.exit(1)
"""
Deepseek 大模型服务
用于AI菜品推荐
"""

import os
import json
from dotenv import load_dotenv

# 尝试加载环境变量文件
try:
    load_dotenv()
except Exception as e:
    print(f'警告: 无法加载环境变量文件: {e}')
    pass

# 尝试导入OpenAI，如果不可用则提供替代方案
try:
    from openai import OpenAI  # Deepseek SDK 基于 OpenAI SDK 接口
    OPENAI_AVAILABLE = True
except ImportError:
    print('警告: OpenAI 模块不可用，AI推荐功能将被禁用')
    OPENAI_AVAILABLE = False

DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')

# 检查 API Key
if not DEEPSEEK_API_KEY:
    print("警告: DEEPSEEK_API_KEY 未配置，AI推荐功能将不可用")

# 初始化 Deepseek 客户端（仅在有 API Key 和 OpenAI 可用时）
client = None
if DEEPSEEK_API_KEY and OPENAI_AVAILABLE:
    try:
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )
        print("Deepseek 客户端初始化成功")
    except Exception as e:
        print(f"Deepseek 客户端初始化失败: {e}")
        client = None
elif not OPENAI_AVAILABLE:
    print("OpenAI 模块不可用，跳过客户端初始化")
else:
    print("跳过 Deepseek 客户端初始化")


def validate_api_key():
    """
    验证 API Key 是否有效
    :return: (is_valid, error_message)
    """
    if not client:
        return False, 'Deepseek API Key 未配置'

    try:
        # 发送一个简单的测试请求
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "user", "content": "Hello"}
            ],
            max_tokens=10,
            timeout=10
        )
        return True, None
    except Exception as e:
        error_msg = str(e).lower()
        if 'unauthorized' in error_msg or 'invalid' in error_msg:
            return False, 'API Key 无效或无权限访问'
        elif 'timeout' in error_msg:
            return False, 'API 请求超时，请检查网络连接'
        elif 'connection' in error_msg:
            return False, '网络连接失败'
        else:
            return False, f'API Key 验证失败: {str(e)}'


def generate_ai_recommendations(user_preferences):
    """
    使用 Deepseek 大模型生成菜品推荐
    :param user_preferences: 用户偏好字典
    :return: 推荐菜品列表
    """
    # 检查客户端是否初始化
    if not client:
        print("Deepseek API Key 未配置，使用备用推荐方案")
        return get_mock_recommendations(user_preferences)

    # 先验证 API Key
    is_valid, error_msg = validate_api_key()
    if not is_valid:
        print(f"Deepseek API Key 验证失败 ({error_msg})，使用备用推荐方案")
        return get_mock_recommendations(user_preferences)

    prompt = build_recommendation_prompt(user_preferences)

    try:
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system",
                 "content": "你是一个专业的美食推荐助手，擅长根据用户的偏好推荐合适的菜品。请严格按照JSON格式返回推荐结果。"},
                {"role": "user", "content": prompt}
            ],
            stream=False,
            temperature=0.7,
            max_tokens=2000,
            timeout=60  # 增加超时时间到60秒
        )

        # SDK 返回结果解析
        content = response.choices[0].message.content.strip()

        # 如果包含markdown代码块，提取JSON部分
        if '```json' in content:
            start = content.find('```json') + 7
            end = content.find('```', start)
            if end > start:
                content = content[start:end].strip()
        elif '```' in content:
            start = content.find('```') + 3
            end = content.find('```', start)
            if end > start:
                content = content[start:end].strip()

        # 尝试找到JSON对象或数组的开始和结束位置
        json_start = -1
        json_end = -1

        # 查找第一个 { 或 [
        for i, char in enumerate(content):
            if char in ['{', '[']:
                json_start = i
                break

        if json_start >= 0:
            # 从后往前查找匹配的 } 或 ]
            bracket_count = 0
            start_char = content[json_start]
            end_char = '}' if start_char == '{' else ']'

            for i in range(json_start, len(content)):
                if content[i] == start_char:
                    bracket_count += 1
                elif content[i] == end_char:
                    bracket_count -= 1
                    if bracket_count == 0:
                        json_end = i + 1
                        break

            if json_end > json_start:
                content = content[json_start:json_end]

        # 尝试解析JSON
        recommendations = json.loads(content)

        # 校验格式
        if isinstance(recommendations, dict) and 'recipes' in recommendations:
            recipes = recommendations['recipes']
            if isinstance(recipes, list) and len(recipes) > 0:
                return recipes
            else:
                raise Exception('返回的recipes字段为空或不是数组')
        elif isinstance(recommendations, list) and len(recommendations) > 0:
            return recommendations
        else:
            raise Exception('返回格式不正确，应为包含recipes字段的对象或数组，且recipes不为空')

    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        print(f"原始内容: {content[:500]}...")  # 只打印前500字符
        raise Exception(f"无法解析AI返回的JSON格式: {str(e)}。请检查API返回内容。")
    except Exception as e:
        # 捕获所有异常，避免接口直接500
        print(f"Deepseek API 调用异常: {e}")
        raise Exception(f"Deepseek API 调用失败: {str(e)}")


def build_recommendation_prompt(user_preferences):
    """
    构建推荐提示词
    """
    taste = user_preferences.get('tastePreference', '')
    cuisine = user_preferences.get('cuisinePreference', '')
    health_goal = user_preferences.get('healthGoal', '')
    available_ingredients = user_preferences.get('availableIngredients', '')
    max_cook_time = user_preferences.get('maxCookTime')
    dietary_habits = user_preferences.get('dietaryHabits', [])
    fitness_goal = user_preferences.get('fitnessGoal', '')

    prompt_parts = [
        "请根据以下用户偏好，推荐5-8道合适的菜品。",
        "",
        "用户偏好信息："
    ]

    if taste:
        prompt_parts.append(f"- 口味偏好：{taste}")
    if cuisine:
        prompt_parts.append(f"- 菜系偏好：{cuisine}")
    if health_goal:
        prompt_parts.append(f"- 健康目标：{health_goal}")
    if fitness_goal:
        prompt_parts.append(f"- 健身目标：{fitness_goal}")
    if dietary_habits:
        prompt_parts.append(f"- 饮食习惯：{', '.join(dietary_habits)}")
    if available_ingredients:
        ingredients_list = available_ingredients if isinstance(available_ingredients, list) else available_ingredients.split(',')
        prompt_parts.append(f"- 已有食材：{', '.join([ing.strip() for ing in ingredients_list])}")
    if max_cook_time:
        prompt_parts.append(f"- 最大制作时间：{max_cook_time}分钟")

    prompt_parts.extend([
        "",
        "请严格按照以下JSON格式返回推荐结果：",
        "{",
        '  "recipes": [',
        "    {",
        '      "name": "菜品名称",',
        '      "cuisine": "菜系",',
        '      "taste": "口味",',
        '      "ingredients": ["食材1", "食材2"],',
        '      "cookTime": 制作时间（分钟）,',
        '      "difficulty": "难度",',
        '      "nutrition": {',
        '        "calorie": 热量,',
        '        "protein": 蛋白质,',
        '        "fat": 脂肪,',
        '        "carbohydrate": 碳水化合物',
        "      },",
        '      "description": "菜品描述",',
        '      "recommendationReason": "推荐理由"',
        "    }",
        "  ]",
        "}",
        "",
        "要求：",
        "1. 必须符合用户偏好和需求",
        "2. 优先推荐已有食材的菜品",
        "3. 遵守制作时间限制",
        "4. 营养信息合理",
        "5. 推荐理由个性化",
        "6. 返回JSON严格正确",
        "",
        "请开始推荐："
    ])
    return '\n'.join(prompt_parts)


def get_mock_recommendations(user_preferences):
    """
    当 AI 服务不可用时，返回模拟的菜品推荐
    :param user_preferences: 用户偏好字典
    :return: 推荐菜品列表
    """
    print("使用模拟推荐数据（AI服务不可用）")

    # 基于用户偏好返回一些合适的菜品
    mock_recipes = [
        {
            "name": "清蒸鲈鱼",
            "cuisine": "粤菜",
            "taste": "清淡",
            "ingredients": ["鲈鱼", "葱", "姜", "蒸鱼豉油"],
            "cookTime": 15,
            "difficulty": "简单",
            "nutrition": {"calorie": 150, "protein": 20, "fat": 5, "carbohydrate": 2},
            "reason": "根据您的偏好，推荐这款清淡健康的蒸鱼，制作简单营养丰富。"
        },
        {
            "name": "西红柿鸡蛋",
            "cuisine": "家常菜",
            "taste": "清淡",
            "ingredients": ["西红柿", "鸡蛋", "葱", "糖", "盐"],
            "cookTime": 10,
            "difficulty": "简单",
            "nutrition": {"calorie": 120, "protein": 8, "fat": 6, "carbohydrate": 10},
            "reason": "家常营养的鸡蛋菜品，适合日常食用，制作快捷。"
        },
        {
            "name": "蒜蓉西兰花",
            "cuisine": "家常菜",
            "taste": "清淡",
            "ingredients": ["西兰花", "蒜", "盐", "油"],
            "cookTime": 8,
            "difficulty": "简单",
            "nutrition": {"calorie": 50, "protein": 4, "fat": 2, "carbohydrate": 6},
            "reason": "蔬菜类菜品，营养均衡，低脂健康，适合健康饮食。"
        }
    ]

    # 如果有特定口味偏好，调整推荐
    if user_preferences.get('tastePreference') == '麻辣':
        mock_recipes[0] = {
            "name": "宫保鸡丁",
            "cuisine": "川菜",
            "taste": "麻辣",
            "ingredients": ["鸡胸肉", "花生", "干辣椒", "花椒", "葱", "姜", "蒜"],
            "cookTime": 25,
            "difficulty": "中等",
            "nutrition": {"calorie": 250, "protein": 25, "fat": 10, "carbohydrate": 18},
            "reason": "经典的川菜，麻辣口味符合您的偏好，蛋白质丰富。"
        }

    return mock_recipes

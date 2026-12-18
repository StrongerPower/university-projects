"""
LLM 服务模块
用于生成推荐理由、菜品描述等文本内容
支持 Qwen（通义千问）模型，可通过环境变量切换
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

# 是否使用 Qwen 模型（通过环境变量控制）
USE_QWEN = os.getenv('USE_QWEN', 'false').lower() == 'true'
QWEN_API_KEY = os.getenv('QWEN_API_KEY', '')
QWEN_MODEL = os.getenv('QWEN_MODEL', 'qwen-turbo')  # 可选: qwen-turbo, qwen-plus, qwen-max

async def generate_recommendation_reason(recipe, user_preference):
    """

    生成推荐理由
    :param recipe: 菜品信息字典
    :param user_preference: 用户偏好字典
    :return: 推荐理由文本
    """
    # 如果启用了 Qwen 且配置了 API Key，使用 Qwen 生成
    if USE_QWEN and QWEN_API_KEY:
        try:
            return await generate_reason_with_qwen(recipe, user_preference)
        except Exception as e:
            print(f'Qwen API 调用失败，使用备用方案: {e}')
            # 如果 Qwen 调用失败，使用 mock 数据作为备用

    # 使用 mock 数据（备用方案）
    reasons = []

    # 解析营养信息
    nutrition = recipe.get('nutrition', {})
    if isinstance(nutrition, str):
        import json
        try:
            nutrition = json.loads(nutrition)
        except:
            nutrition = {}

    # 根据口味匹配生成理由
    if user_preference.get('tastePreference') and recipe.get('taste') == user_preference.get('tastePreference'):
        reasons.append(f"符合你偏好的{recipe.get('taste')}口味")

    # 根据菜系匹配生成理由
    if user_preference.get('cuisinePreference') and recipe.get('cuisine') == user_preference.get('cuisinePreference'):
        reasons.append(f"属于你喜欢的{recipe.get('cuisine')}菜系")

    # 根据健康目标生成理由
    if user_preference.get('healthGoal'):
        health_goal = user_preference.get('healthGoal')
        calorie = nutrition.get('calorie', 0)
        protein = nutrition.get('protein', 0)

        if health_goal == '减脂' and calorie < 300:
            reasons.append('低卡路里，适合减脂目标')
        elif health_goal == '增肌' and protein > 20:
            reasons.append('高蛋白含量，有助于增肌')
        elif health_goal == '均衡':
            reasons.append('营养均衡，符合健康饮食')

    # 根据制作时间生成理由
    cook_time = recipe.get('cookTime', 0)
    if cook_time <= 30:
        reasons.append('制作时间较短，适合快速烹饪')

    # 组合推荐理由
    if reasons:
        return f"根据你的偏好，{recipe.get('name')}是一个不错的选择：{'；'.join(reasons)}。"

    return f"推荐{recipe.get('name')}，这是一道美味的{recipe.get('cuisine')}菜，制作简单，营养丰富。"


async def generate_reason_with_qwen(recipe, user_preference):
    """
    使用 Qwen 模型生成推荐理由
    :param recipe: 菜品信息字典
    :param user_preference: 用户偏好字典
    :return: 推荐理由文本
    """
    import dashscope
    from dashscope import Generation

    # 设置 API Key
    dashscope.api_key = QWEN_API_KEY

    # 解析营养信息
    nutrition = recipe.get('nutrition', {})
    if isinstance(nutrition, str):
        try:
            nutrition = json.loads(nutrition)
        except:
            nutrition = {}

    # 构建提示词
    prompt = f"""你是一个美食推荐助手。请根据以下信息，生成一段个性化的推荐理由（50-100字），要求：
1. 语言自然、亲切
2. 突出菜品与用户偏好的匹配点
3. 可以提及营养、口味、制作时间等优势

菜品信息：
- 名称：{recipe.get('name')}
- 菜系：{recipe.get('cuisine')}
- 口味：{recipe.get('taste')}
- 制作时间：{recipe.get('cookTime')}分钟
- 难度：{recipe.get('difficulty')}
- 热量：{nutrition.get('calorie', 0)}kcal
- 蛋白质：{nutrition.get('protein', 0)}g

用户偏好：
- 口味偏好：{user_preference.get('tastePreference', '无')}
- 菜系偏好：{user_preference.get('cuisinePreference', '无')}
- 健康目标：{user_preference.get('healthGoal', '无')}

请生成推荐理由："""

    try:
        # 调用 Qwen API
        response = Generation.call(
            model=QWEN_MODEL,
            prompt=prompt,
            max_tokens=200,
            temperature=0.7
        )

        if response.status_code == 200:
            result = response.output.text.strip()
            return result
        else:
            print(f'Qwen API 错误: {response.message}')
            raise Exception(f'Qwen API 调用失败: {response.message}')
    except Exception as e:
        print(f'Qwen API 调用异常: {e}')
        raise


async def generate_recipe_description(recipe):
    """
    生成菜品描述
    :param recipe: 菜品信息字典
    :return: 菜品描述文本
    """
    # 如果启用了 Qwen 且配置了 API Key，使用 Qwen 生成
    if USE_QWEN and QWEN_API_KEY:
        try:
            import dashscope
            from dashscope import Generation

            dashscope.api_key = QWEN_API_KEY

            prompt = f"""请为以下菜品生成一段简洁的描述（30-50字）：

菜品名称：{recipe.get('name')}
菜系：{recipe.get('cuisine')}
口味：{recipe.get('taste')}
制作时间：{recipe.get('cookTime')}分钟
难度：{recipe.get('difficulty')}

请生成描述："""

            response = Generation.call(
                model=QWEN_MODEL,
                prompt=prompt,
                max_tokens=100,
                temperature=0.7
            )

            if response.status_code == 200:
                return response.output.text.strip()
        except Exception as e:
            print(f'Qwen API 调用失败，使用备用方案: {e}')

    # 备用方案
    return f"{recipe.get('name')}是一道经典的{recipe.get('cuisine')}菜，口感{recipe.get('taste')}，制作难度{recipe.get('difficulty')}，大约需要{recipe.get('cookTime')}分钟。"

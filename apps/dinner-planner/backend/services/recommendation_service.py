"""
推荐算法服务
使用规则匹配 + 权重打分的方式实现推荐
"""

import json
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import execute_query
from services.llm_service import generate_recommendation_reason


def calculate_score(recipe, user_preference, max_cook_time):
    """
    计算菜品推荐得分
    :param recipe: 菜品信息字典
    :param user_preference: 用户偏好字典
    :param max_cook_time: 最大制作时间（分钟）
    :return: 推荐得分
    """
    score = 0

    # 解析 JSON 字段
    ingredients = recipe.get('ingredients', [])
    if isinstance(ingredients, str):
        try:
            ingredients = json.loads(ingredients)
        except:
            ingredients = []

    nutrition = recipe.get('nutrition', {})
    if isinstance(nutrition, str):
        try:
            nutrition = json.loads(nutrition)
        except:
            nutrition = {}

    # 口味匹配 +30
    if user_preference.get('tastePreference') and recipe.get('taste') == user_preference.get('tastePreference'):
        score += 30

    # 菜系匹配 +20
    if user_preference.get('cuisinePreference') and recipe.get('cuisine') == user_preference.get('cuisinePreference'):
        score += 20

    # 健康目标匹配 +30
    if user_preference.get('healthGoal'):
        health_goal = user_preference.get('healthGoal')
        calorie = nutrition.get('calorie', 0)
        protein = nutrition.get('protein', 0)

        if health_goal == '减脂' and calorie < 300:
            score += 30
        elif health_goal == '增肌' and protein > 20:
            score += 30
        elif health_goal == '均衡':
            score += 30

    # 制作时间符合 +20
    if max_cook_time and recipe.get('cookTime', 0) <= max_cook_time:
        score += 20

    # 检查是否有需要避免的食材
    avoid_ingredients = user_preference.get('avoidIngredients', [])
    if isinstance(avoid_ingredients, str):
        try:
            avoid_ingredients = json.loads(avoid_ingredients)
        except:
            avoid_ingredients = []

    if avoid_ingredients:
        has_avoided = any(ing in ingredients for ing in avoid_ingredients)
        if has_avoided:
            score = 0  # 如果包含需要避免的食材，得分为0

    return score


def filter_by_ingredients(recipes, available_ingredients):
    """
    根据已有食材过滤菜品
    :param recipes: 菜品列表
    :param available_ingredients: 已有食材列表
    :return: 过滤后的菜品列表
    """
    if not available_ingredients or len(available_ingredients) == 0:
        return recipes

    filtered = []
    for recipe in recipes:
        ingredients = recipe.get('ingredients', [])
        if isinstance(ingredients, str):
            try:
                ingredients = json.loads(ingredients)
            except:
                ingredients = []

        # 检查菜品所需食材是否都在已有食材中
        # 如果已有食材为空，不进行过滤
        if len(ingredients) == 0:
            filtered.append(recipe)
        elif all(ing in available_ingredients for ing in ingredients):
            filtered.append(recipe)

    # 如果过滤后没有结果，返回所有菜品（不进行食材过滤）
    if len(filtered) == 0:
        return recipes

    return filtered


async def get_recommendations(user_id=None, max_cook_time=None, available_ingredients=None, limit=5):
    """
    获取推荐菜品
    :param user_id: 用户ID
    :param max_cook_time: 最大制作时间（分钟）
    :param available_ingredients: 已有食材列表
    :param limit: 返回数量限制
    :return: 推荐菜品列表（包含推荐理由）
    """
    try:
        # 1. 获取用户偏好
        user_preference = {
            'tastePreference': None,
            'cuisinePreference': None,
            'healthGoal': None,
            'avoidIngredients': []
        }

        if user_id:
            preference_result = execute_query(
                'SELECT * FROM user_preferences WHERE userId = ?',
                (user_id,),
                user_id=user_id
            )

            if preference_result:
                pref = preference_result[0]
                user_preference = {
                    'tastePreference': pref.get('tastePreference'),
                    'cuisinePreference': pref.get('cuisinePreference'),
                    'healthGoal': pref.get('healthGoal'),
                    'fitnessGoal': pref.get('fitnessGoal'),
                    'dietaryHabits': json.loads(pref.get('dietaryHabits', '[]')) if pref.get('dietaryHabits') else [],
                    'avoidIngredients': json.loads(pref.get('avoidIngredients', '[]')) if pref.get('avoidIngredients') else []
                }

        # 2. 获取所有菜品
        recipes = execute_query('SELECT * FROM recipes', user_id=user_id)

        # 3. 如果有已有食材，先过滤
        if available_ingredients and len(available_ingredients) > 0:
            recipes = filter_by_ingredients(recipes, available_ingredients)

        # 4. 计算每个菜品的得分
        scored_recipes = []
        for recipe in recipes:
            score = calculate_score(recipe, user_preference, max_cook_time)
            # 如果没有设置任何条件，给所有菜品一个基础分，确保有推荐结果
            if score == 0 and not user_preference.get('tastePreference') and not user_preference.get('cuisinePreference') and not user_preference.get('healthGoal') and not max_cook_time:
                score = 10  # 基础分，确保有推荐
            if score > 0:  # 只保留得分大于0的
                scored_recipes.append({
                    **recipe,
                    'score': score
                })

        # 5. 按得分排序，取前N个
        scored_recipes.sort(key=lambda x: x['score'], reverse=True)
        top_recipes = scored_recipes[:limit]

        # 6. 为每个推荐菜品生成推荐理由
        recommendations = []
        for recipe in top_recipes:
            reason = await generate_recommendation_reason(recipe, user_preference)
            recommendations.append({
                **recipe,
                'recommendationReason': reason
            })

        return recommendations
    except Exception as e:
        print(f'获取推荐菜品失败: {e}')
        raise

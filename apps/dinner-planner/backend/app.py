"""
Flask 应用主文件
配置中间件、路由等
"""

from flask import Flask, request, jsonify, session
from flask_cors import CORS
import asyncio
import sys
import os
import json

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.database import execute_query, execute_one, init_user_database
from services.recommendation_service import get_recommendations
from services.deepseek_service import generate_ai_recommendations
import json
import hashlib
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # 生成随机密钥
CORS(app, supports_credentials=True)  # 允许跨域请求和cookies


# ==================== 用户认证 API ====================

def login_required(f):
    """登录验证装饰器"""
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'message': '请先登录',
                'code': 'NOT_LOGGED_IN'
            }), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/api/auth/register', methods=['POST'])
def register():
    """
    用户注册
    POST /api/auth/register
    Body:
      - username: 用户名
      - password: 密码（明文）
      - nickname: 昵称
      - phone: 手机号
      - age: 年龄
      - occupation: 职业
    """
    try:
        data = request.get_json()

        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        nickname = data.get('nickname', '').strip()
        phone = data.get('phone', '').strip()
        age = data.get('age')
        occupation = data.get('occupation', '').strip()

        # 验证必填字段
        if not all([username, password, nickname]):
            return jsonify({
                'success': False,
                'message': '用户名、密码和昵称为必填项'
            }), 400

        # 检查用户名是否已存在
        existing_user = execute_query(
            'SELECT id FROM users WHERE username = ?',
            (username,),
            user_id=None  # 使用主数据库
        )

        if existing_user:
            return jsonify({
                'success': False,
                'message': '用户名已存在'
            }), 400

        # 创建用户（密码明文存储）
        user_id = execute_query(
            '''INSERT INTO users (username, password, nickname, phone, age, occupation)
               VALUES (?, ?, ?, ?, ?, ?)''',
            (username, password, nickname, phone, age, occupation),
            user_id=None  # 使用主数据库
        )

        # 初始化用户数据库
        if init_user_database(user_id):
            # 初始化meal_history表
            if not init_meal_history_table():
                # 删除用户记录
                execute_query(
                    'DELETE FROM users WHERE id = ?',
                    (user_id,),
                    user_id=None
                )
                return jsonify({
                    'success': False,
                    'message': '菜单历史表初始化失败'
                }), 500

            # 设置用户偏好默认值
            execute_query(
                'INSERT INTO user_preferences (userId) VALUES (?)',
                (user_id,)
            )

            return jsonify({
                'success': True,
                'message': '注册成功',
                'data': {
                    'userId': user_id,
                    'username': username,
                    'nickname': nickname
                }
            })
        else:
            # 删除用户记录
            execute_query(
                'DELETE FROM users WHERE id = ?',
                (user_id,),
                user_id=None
            )
            return jsonify({
                'success': False,
                'message': '用户数据库初始化失败'
            }), 500

    except Exception as e:
        print(f'用户注册失败: {e}')
        return jsonify({
            'success': False,
            'message': '注册失败',
            'error': str(e)
        }), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    用户登录
    POST /api/auth/login
    Body:
      - username: 用户名
      - password: 密码（明文）
    """
    try:
        data = request.get_json()

        username = data.get('username', '').strip()
        password = data.get('password', '').strip()

        if not username or not password:
            return jsonify({
                'success': False,
                'message': '用户名和密码不能为空'
            }), 400

        # 验证用户名和密码
        user = execute_one(
            'SELECT * FROM users WHERE username = ? AND password = ?',
            (username, password),
            user_id=None  # 使用主数据库
        )

        if user:
            # 设置session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['nickname'] = user['nickname']

            # 用户已通过session记录，不需要额外的设置

            return jsonify({
                'success': True,
                'message': '登录成功',
                'data': {
                    'userId': user['id'],
                    'username': user['username'],
                    'nickname': user['nickname']
                }
            })
        else:
            return jsonify({
                'success': False,
                'message': '用户名或密码错误'
            }), 401

    except Exception as e:
        print(f'用户登录失败: {e}')
        return jsonify({
            'success': False,
            'message': '登录失败',
            'error': str(e)
        }), 500

@app.route('/api/auth/logout', methods=['POST'])
@login_required
def logout():
    """
    用户登出
    POST /api/auth/logout
    """
    try:
        # 清除session
        session.clear()

        return jsonify({
            'success': True,
            'message': '登出成功'
        })
    except Exception as e:
        print(f'用户登出失败: {e}')
        return jsonify({
            'success': False,
            'message': '登出失败',
            'error': str(e)
        }), 500

@app.route('/api/auth/current', methods=['GET'])
def get_current_user_info():
    """
    获取当前用户信息
    GET /api/auth/current
    """
    try:
        if 'user_id' not in session:
            return jsonify({
                'success': True,
                'data': None,
                'message': '未登录'
            })

        user_id = session['user_id']

        # 获取用户信息
        user = execute_one(
            'SELECT id, username, nickname, phone, age, occupation, createdAt FROM users WHERE id = ?',
            (user_id,),
            user_id=None  # 使用主数据库
        )

        if user:
            return jsonify({
                'success': True,
                'data': user,
                'message': '获取用户信息成功'
            })
        else:
            # 用户不存在，清除session
            session.clear()
            return jsonify({
                'success': False,
                'message': '用户不存在'
            }), 404

    except Exception as e:
        print(f'获取用户信息失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取用户信息失败',
            'error': str(e)
        }), 500

@app.route('/api/auth/update', methods=['PUT'])
@login_required
def update_user_info():
    """
    更新用户信息
    PUT /api/auth/update
    Body:
      - nickname: 昵称
      - password: 密码
      - phone: 手机号
      - age: 年龄
      - occupation: 职业
    """
    try:
        user_id = session['user_id']
        data = request.get_json()

        nickname = data.get('nickname', '').strip()
        password = data.get('password', '').strip()
        phone = data.get('phone', '').strip()
        age = data.get('age')
        occupation = data.get('occupation', '').strip()

        if not nickname:
            return jsonify({
                'success': False,
                'message': '昵称不能为空'
            }), 400

        # 更新用户信息
        execute_query(
            '''UPDATE users
               SET nickname = ?, password = ?, phone = ?, age = ?, occupation = ?
               WHERE id = ?''',
            (nickname, password, phone, age, occupation, user_id),
            user_id=None  # 使用主数据库
        )

        # 更新session中的昵称
        session['nickname'] = nickname

        return jsonify({
            'success': True,
            'message': '用户信息更新成功'
        })
    except Exception as e:
        print(f'更新用户信息失败: {e}')
        return jsonify({
            'success': False,
            'message': '更新失败',
            'error': str(e)
        }), 500

@app.route('/api/auth/delete', methods=['DELETE'])
@login_required
def delete_user():
    """
    删除用户及其所有数据
    DELETE /api/auth/delete
    """
    try:
        user_id = session['user_id']

        # 删除用户数据库文件
        import os
        db_file = os.path.join(os.path.dirname(__file__), f'user_{user_id}.db')
        if os.path.exists(db_file):
            os.remove(db_file)
            print(f"已删除用户数据库文件: {db_file}")

        # 删除主数据库中的用户记录（级联删除会自动删除相关记录）
        execute_query(
            'DELETE FROM users WHERE id = ?',
            (user_id,),
            user_id=None  # 使用主数据库
        )

        # 清除session
        session.clear()

        return jsonify({
            'success': True,
            'message': '账户删除成功'
        })
    except Exception as e:
        print(f'删除用户失败: {e}')
        return jsonify({
            'success': False,
            'message': '删除失败',
            'error': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'message': '服务运行正常'
    })

@app.route('/api/health', methods=['GET'])
def api_health_check():
    """API健康检查接口（用于前端代理测试）"""
    return jsonify({
        'success': True,
        'message': 'API服务运行正常',
        'status': 'ok'
    })

@app.route('/debug/db', methods=['GET'])
def debug_database():
    """
    数据库调试接口
    GET /debug/db
    """
    try:
        # 测试数据库连接
        conn = get_db_connection(user_id=None)
        cursor = conn.cursor()

        # 检查users表
        cursor.execute("SELECT COUNT(*) as count FROM users")
        result = cursor.fetchone()
        user_count = result['count']

        # 获取所有用户（不包含密码）
        cursor.execute("SELECT id, username, nickname, phone, age, occupation FROM users")
        users = cursor.fetchall()

        conn.close()

        return jsonify({
            'success': True,
            'database': {
                'connection': 'ok',
                'user_count': user_count,
                'users': users
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'database': {
                'connection': 'failed'
            }
        }), 500

@app.route('/api/recommend', methods=['GET'])
@login_required
def get_recommendations_route():
    """
    获取推荐菜品
    GET /api/recommend
    参数：
      - maxCookTime: 最大制作时间（分钟，可选）
      - availableIngredients: 已有食材（逗号分隔的字符串，可选）
    """
    try:
        user_id = session['user_id']
        max_cook_time = request.args.get('maxCookTime', type=int)
        available_ingredients_str = request.args.get('availableIngredients', '')

        # 解析已有食材
        available_ingredients = None
        if available_ingredients_str:
            available_ingredients = [ing.strip() for ing in available_ingredients_str.split(',') if ing.strip()]

        # 调用异步函数
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        recommendations = loop.run_until_complete(
            get_recommendations(user_id, max_cook_time, available_ingredients, 5)
        )
        loop.close()

        return jsonify({
            'success': True,
            'data': recommendations,
            'message': '获取推荐成功'
        })
    except Exception as e:
        print(f'获取推荐失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取推荐失败',
            'error': str(e)
        }), 500


@app.route('/api/preference', methods=['GET'])
@login_required
def get_user_preference():
    """
    获取用户偏好
    GET /api/preference
    """
    try:
        user_id = session['user_id']
        result = execute_query(
            'SELECT * FROM user_preferences WHERE userId = ?',
            (user_id,),
            user_id=user_id
        )

        if not result:
            return jsonify({
                'success': True,
                'data': None,
                'message': '用户偏好不存在'
            })

        preference = result[0]
        # 解析 JSON 字段
        preference['avoidIngredients'] = json.loads(preference.get('avoidIngredients', '[]')) if preference.get('avoidIngredients') else []

        return jsonify({
            'success': True,
            'data': preference,
            'message': '获取用户偏好成功'
        })
    except Exception as e:
        print(f'获取用户偏好失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取用户偏好失败',
            'error': str(e)
        }), 500


@app.route('/api/preference', methods=['POST'])
@login_required
def save_user_preference():
    """
    创建或更新用户偏好
    POST /api/preference
    Body:
      - tastePreference: 口味偏好
      - cuisinePreference: 菜系偏好
      - healthGoal: 健康目标
      - fitnessGoal: 健身目标
      - dietaryHabits: 饮食习惯
      - avoidIngredients: 需要避免的食材（数组）
    """
    try:
        user_id = session['user_id']
        data = request.get_json()

        taste_preference = data.get('tastePreference')
        cuisine_preference = data.get('cuisinePreference')
        health_goal = data.get('healthGoal')
        fitness_goal = data.get('fitnessGoal')
        dietary_habits = data.get('dietaryHabits', [])
        avoid_ingredients = data.get('avoidIngredients', [])

        avoid_ingredients_json = json.dumps(avoid_ingredients) if isinstance(avoid_ingredients, list) else '[]'
        dietary_habits_json = json.dumps(dietary_habits) if isinstance(dietary_habits, list) else '[]'

        # 检查是否已存在
        existing = execute_query(
            'SELECT * FROM user_preferences WHERE userId = ?',
            (user_id,),
            user_id=user_id
        )

        if existing:
            # 更新
            execute_query(
                '''UPDATE user_preferences
                   SET tastePreference = ?, cuisinePreference = ?, healthGoal = ?, fitnessGoal = ?, dietaryHabits = ?, avoidIngredients = ?
                   WHERE userId = ?''',
                (taste_preference, cuisine_preference, health_goal, fitness_goal, dietary_habits_json, avoid_ingredients_json, user_id),
                user_id=user_id
            )
        else:
            # 插入
            execute_query(
                '''INSERT INTO user_preferences (userId, tastePreference, cuisinePreference, healthGoal, fitnessGoal, dietaryHabits, avoidIngredients)
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (user_id, taste_preference, cuisine_preference, health_goal, fitness_goal, dietary_habits_json, avoid_ingredients_json),
                user_id=user_id
            )

        return jsonify({
            'success': True,
            'message': '保存用户偏好成功'
        })
    except Exception as e:
        print(f'保存用户偏好失败: {e}')
        return jsonify({
            'success': False,
            'message': '保存用户偏好失败',
            'error': str(e)
        }), 500


@app.route('/api/history', methods=['GET'])
@login_required
def get_user_history():
    """
    获取用户历史记录
    GET /api/history
    """
    try:
        user_id = session['user_id']
        limit = request.args.get('limit', 10, type=int)

        results = execute_query(
            '''SELECT h.*, r.name as recipeName, r.cuisine, r.taste
               FROM user_history h
               LEFT JOIN recipes r ON h.recipeId = r.id
               WHERE h.userId = ?
               ORDER BY h.chooseTime DESC
               LIMIT ?''',
            (user_id, limit),
            user_id=user_id
        )

        return jsonify({
            'success': True,
            'data': results,
            'message': '获取历史记录成功'
        })
    except Exception as e:
        print(f'获取历史记录失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取历史记录失败',
            'error': str(e)
        }), 500


@app.route('/api/history', methods=['POST'])
@login_required
def add_user_history():
    """
    添加历史记录
    POST /api/history
    Body:
      - recipeId: 菜品ID
    """
    try:
        user_id = session['user_id']
        data = request.get_json()
        recipe_id = data.get('recipeId')

        if not recipe_id:
            return jsonify({
                'success': False,
                'message': '菜品ID不能为空'
            }), 400

        execute_query(
            'INSERT INTO user_history (userId, recipeId, chooseTime) VALUES (?, ?, CURRENT_TIMESTAMP)',
            (user_id, recipe_id),
            user_id=user_id
        )

        return jsonify({
            'success': True,
            'message': '添加历史记录成功'
        })
    except Exception as e:
        print(f'添加历史记录失败: {e}')
        return jsonify({
            'success': False,
            'message': '添加历史记录失败',
            'error': str(e)
        }), 500


# ==================== 菜单管理 API ====================

@app.route('/api/recipes', methods=['GET'])
@login_required
def get_recipes():
    """
    获取菜品列表（支持筛选）
    GET /api/recipes
    查询参数：
      - cuisine: 菜系筛选
      - taste: 口味筛选
      - difficulty: 难度筛选
      - maxCookTime: 最大制作时间
      - search: 搜索关键词（菜品名称）
    """
    try:
        cuisine = request.args.get('cuisine')
        taste = request.args.get('taste')
        difficulty = request.args.get('difficulty')
        max_cook_time = request.args.get('maxCookTime', type=int)
        search = request.args.get('search', '').strip()

        # 构建查询条件
        conditions = []
        params = []

        if cuisine:
            conditions.append('cuisine = ?')
            params.append(cuisine)

        if taste:
            conditions.append('taste = ?')
            params.append(taste)

        if difficulty:
            conditions.append('difficulty = ?')
            params.append(difficulty)

        if max_cook_time:
            conditions.append('cookTime <= ?')
            params.append(max_cook_time)

        if search:
            conditions.append('name LIKE ?')
            params.append(f'%{search}%')

        where_clause = ''
        if conditions:
            where_clause = 'WHERE ' + ' AND '.join(conditions)

        sql = f'SELECT * FROM recipes {where_clause} ORDER BY id DESC'

        user_id = session['user_id']
        results = execute_query(sql, tuple(params) if params else None, user_id=user_id)

        # 解析 JSON 字段
        for recipe in results:
            if recipe.get('ingredients'):
                try:
                    recipe['ingredients'] = json.loads(recipe['ingredients']) if isinstance(recipe['ingredients'], str) else recipe['ingredients']
                except:
                    recipe['ingredients'] = []
            if recipe.get('nutrition'):
                try:
                    recipe['nutrition'] = json.loads(recipe['nutrition']) if isinstance(recipe['nutrition'], str) else recipe['nutrition']
                except:
                    recipe['nutrition'] = {}

        return jsonify({
            'success': True,
            'data': results,
            'message': '获取菜品列表成功'
        })
    except Exception as e:
        print(f'获取菜品列表失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取菜品列表失败',
            'error': str(e)
        }), 500


@app.route('/api/recipes/<int:recipe_id>', methods=['GET'])
@login_required
def get_recipe(recipe_id):
    """
    获取单个菜品详情
    GET /api/recipes/:id
    """
    try:
        user_id = session['user_id']
        result = execute_one(
            'SELECT * FROM recipes WHERE id = ?',
            (recipe_id,),
            user_id=user_id
        )

        if not result:
            return jsonify({
                'success': False,
                'message': '菜品不存在'
            }), 404

        # 解析 JSON 字段
        if result.get('ingredients'):
            try:
                result['ingredients'] = json.loads(result['ingredients']) if isinstance(result['ingredients'], str) else result['ingredients']
            except:
                result['ingredients'] = []
        if result.get('nutrition'):
            try:
                result['nutrition'] = json.loads(result['nutrition']) if isinstance(result['nutrition'], str) else result['nutrition']
            except:
                result['nutrition'] = {}

        return jsonify({
            'success': True,
            'data': result,
            'message': '获取菜品详情成功'
        })
    except Exception as e:
        print(f'获取菜品详情失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取菜品详情失败',
            'error': str(e)
        }), 500


@app.route('/api/recipes', methods=['POST'])
@login_required
def create_recipe():
    """
    创建菜品
    POST /api/recipes
    Body:
      - name: 菜品名称
      - cuisine: 菜系
      - taste: 口味
      - ingredients: 食材列表（数组）
      - cookTime: 制作时间（分钟）
      - difficulty: 难度
      - nutrition: 营养信息（对象）
    """
    try:
        data = request.get_json()

        name = data.get('name')
        cuisine = data.get('cuisine')
        taste = data.get('taste')
        ingredients = data.get('ingredients', [])
        cook_time = data.get('cookTime')
        difficulty = data.get('difficulty')
        nutrition = data.get('nutrition', {})

        # 验证必填字段
        if not all([name, cuisine, taste, cook_time, difficulty]):
            return jsonify({
                'success': False,
                'message': '菜品名称、菜系、口味、制作时间和难度为必填项'
            }), 400

        # 转换为 JSON 字符串
        ingredients_json = json.dumps(ingredients) if isinstance(ingredients, list) else '[]'
        nutrition_json = json.dumps(nutrition) if isinstance(nutrition, dict) else '{}'

        # 插入数据
        user_id = session['user_id']
        execute_query(
            '''INSERT INTO recipes (userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (user_id, name, cuisine, taste, ingredients_json, cook_time, difficulty, nutrition_json),
            user_id=user_id
        )

        return jsonify({
            'success': True,
            'message': '创建菜品成功'
        })
    except Exception as e:
        print(f'创建菜品失败: {e}')
        return jsonify({
            'success': False,
            'message': '创建菜品失败',
            'error': str(e)
        }), 500


@app.route('/api/recipes/<int:recipe_id>', methods=['PUT'])
@login_required
def update_recipe(recipe_id):
    """
    更新菜品
    PUT /api/recipes/:id
    Body: 同创建菜品
    """
    try:
        # 检查菜品是否存在
        user_id = session['user_id']
        existing = execute_one(
            'SELECT * FROM recipes WHERE id = ?',
            (recipe_id,),
            user_id=user_id
        )

        if not existing:
            return jsonify({
                'success': False,
                'message': '菜品不存在'
            }), 404

        data = request.get_json()

        name = data.get('name')
        cuisine = data.get('cuisine')
        taste = data.get('taste')
        ingredients = data.get('ingredients', [])
        cook_time = data.get('cookTime')
        difficulty = data.get('difficulty')
        nutrition = data.get('nutrition', {})

        # 验证必填字段
        if not all([name, cuisine, taste, cook_time, difficulty]):
            return jsonify({
                'success': False,
                'message': '菜品名称、菜系、口味、制作时间和难度为必填项'
            }), 400

        # 转换为 JSON 字符串
        ingredients_json = json.dumps(ingredients) if isinstance(ingredients, list) else '[]'
        nutrition_json = json.dumps(nutrition) if isinstance(nutrition, dict) else '{}'

        # 更新数据
        execute_query(
            '''UPDATE recipes
               SET name = ?, cuisine = ?, taste = ?, ingredients = ?, cookTime = ?, difficulty = ?, nutrition = ?
               WHERE id = ?''',
            (name, cuisine, taste, ingredients_json, cook_time, difficulty, nutrition_json, recipe_id),
            user_id=user_id
        )

        return jsonify({
            'success': True,
            'message': '更新菜品成功'
        })
    except Exception as e:
        print(f'更新菜品失败: {e}')
        return jsonify({
            'success': False,
            'message': '更新菜品失败',
            'error': str(e)
        }), 500


@app.route('/api/recipes/<int:recipe_id>', methods=['DELETE'])
@login_required
def delete_recipe(recipe_id):
    """
    删除菜品
    DELETE /api/recipes/:id
    """
    try:
        # 检查菜品是否存在
        user_id = session['user_id']
        existing = execute_one(
            'SELECT * FROM recipes WHERE id = ?',
            (recipe_id,),
            user_id=user_id
        )

        if not existing:
            return jsonify({
                'success': False,
                'message': '菜品不存在'
            }), 404

        # 删除菜品
        execute_query(
            'DELETE FROM recipes WHERE id = ?',
            (recipe_id,),
            user_id=user_id
        )

        return jsonify({
            'success': True,
            'message': '删除菜品成功'
        })
    except Exception as e:
        print(f'删除菜品失败: {e}')
        return jsonify({
            'success': False,
            'message': '删除菜品失败',
            'error': str(e)
        }), 500


# ==================== AI 推荐 API ====================

@app.route('/api/ai/recommend', methods=['POST'])
@login_required
def ai_recommend():
    """
    AI 菜品推荐
    POST /api/ai/recommend
    Body:
      - tastePreference: 口味偏好
      - cuisinePreference: 菜系偏好
      - healthGoal: 健康目标
      - fitnessGoal: 健身目标
      - dietaryHabits: 饮食习惯（数组）
      - availableIngredients: 已有食材（字符串或数组）
      - maxCookTime: 最大制作时间（分钟）
    """
    try:
        data = request.get_json()

        # 构建用户偏好
        user_preferences = {
            'tastePreference': data.get('tastePreference', ''),
            'cuisinePreference': data.get('cuisinePreference', ''),
            'healthGoal': data.get('healthGoal', ''),
            'fitnessGoal': data.get('fitnessGoal', ''),
            'dietaryHabits': data.get('dietaryHabits', []),
            'availableIngredients': data.get('availableIngredients', ''),
            'maxCookTime': data.get('maxCookTime')
        }

        # 调用 Deepseek 生成推荐
        recommendations = generate_ai_recommendations(user_preferences)

        # 验证和格式化返回数据
        formatted_recipes = []
        for recipe in recommendations:
            # 确保所有必需字段存在
            formatted_recipe = {
                'name': recipe.get('name', '未知菜品'),
                'cuisine': recipe.get('cuisine', '家常菜'),
                'taste': recipe.get('taste', '清淡'),
                'ingredients': recipe.get('ingredients', []),
                'cookTime': int(recipe.get('cookTime', 30)),
                'difficulty': recipe.get('difficulty', '中等'),
                'nutrition': recipe.get('nutrition', {
                    'calorie': 0,
                    'protein': 0,
                    'fat': 0,
                    'carbohydrate': 0
                }),
                'description': recipe.get('description', ''),
                'recommendationReason': recipe.get('recommendationReason', '')
            }
            formatted_recipes.append(formatted_recipe)

        return jsonify({
            'success': True,
            'data': formatted_recipes,
            'message': 'AI推荐成功'
        })
    except Exception as e:
        print(f'AI推荐失败: {e}')
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'AI推荐失败',
            'error': str(e)
        }), 500


# 404 处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': '接口不存在'
    }), 404


# 错误处理中间件
@app.errorhandler(500)
# ==================== 菜单生成 API ====================

@app.route('/api/meal/recipes', methods=['GET'])
@login_required
def get_meal_recipes():
    """
    获取用户的所有菜品（用于菜单生成）
    GET /api/meal/recipes
    返回简化的菜品信息：id, name, ingredients
    """
    try:
        # 确保meal_history表存在（为后续操作做准备）
        ensure_meal_history_table()

        user_id = session.get('user_id')

        sql = 'SELECT id, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition FROM recipes WHERE userId = ? ORDER BY name ASC'
        recipes = execute_query(sql, (user_id,), user_id=user_id)

        return jsonify({
            'success': True,
            'data': recipes,
            'message': '获取菜品列表成功'
        })

    except Exception as e:
        print(f'获取菜品列表失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取菜品列表失败',
            'error': str(e)
        }), 500

@app.route('/api/meal/generate', methods=['POST'])
@login_required
def generate_meal():
    """
    生成菜单和食材清单
    POST /api/meal/generate
    Body:
      - recipeIds: 菜品ID列表
    """
    try:
        # 确保meal_history表存在（为后续保存操作做准备）
        ensure_meal_history_table()

        user_id = session.get('user_id')
        data = request.get_json()
        recipe_ids = data.get('recipeIds', [])

        if not recipe_ids:
            return jsonify({
                'success': False,
                'message': '请选择至少一个菜品'
            }), 400

        # 获取选中的菜品信息
        placeholders = ','.join(['?' for _ in recipe_ids])
        sql = f'SELECT id, name, ingredients FROM recipes WHERE userId = ? AND id IN ({placeholders})'
        params = [user_id] + recipe_ids
        selected_recipes = execute_query(sql, params, user_id=user_id)

        # 收集所有食材（去重）
        all_ingredients = set()
        for recipe in selected_recipes:
            ingredients = json.loads(recipe['ingredients'])
            all_ingredients.update(ingredients)

        ingredients_list = sorted(list(all_ingredients))

        return jsonify({
            'success': True,
            'data': {
                'recipes': selected_recipes,
                'ingredients': ingredients_list
            },
            'message': '菜单生成成功'
        })

    except Exception as e:
        print(f'生成菜单失败: {e}')
        return jsonify({
            'success': False,
            'message': '生成菜单失败',
            'error': str(e)
        }), 500

@app.route('/api/meal/save', methods=['POST'])
@login_required
def save_meal():
    """
    保存菜单到历史
    POST /api/meal/save
    Body:
      - mealName: 菜单名称
      - recipeIds: 菜品ID列表
      - selectedIngredients: 选择的食材列表
    """
    try:
        # 确保meal_history表存在
        if not ensure_meal_history_table():
            return jsonify({
                'success': False,
                'message': '数据库初始化失败'
            }), 500

        user_id = session.get('user_id')
        data = request.get_json()
        meal_name = data.get('mealName', '未命名菜单')
        recipe_ids = data.get('recipeIds', [])
        selected_ingredients = data.get('selectedIngredients', [])

        if not recipe_ids:
            return jsonify({
                'success': False,
                'message': '请选择至少一个菜品'
            }), 400

        # 获取选中的菜品信息来收集所有食材
        placeholders = ','.join(['?' for _ in recipe_ids])
        sql = f'SELECT ingredients FROM recipes WHERE userId = ? AND id IN ({placeholders})'
        params = [user_id] + recipe_ids
        selected_recipes = execute_query(sql, params, user_id=user_id)

        # 收集所有食材
        all_ingredients = set()
        for recipe in selected_recipes:
            ingredients = json.loads(recipe['ingredients'])
            all_ingredients.update(ingredients)

        ingredients_list = sorted(list(all_ingredients))

        # 保存到历史表（使用主数据库，因为meal_history表在主数据库中）
        sql = '''
            INSERT INTO meal_history (userId, mealName, recipes, ingredients, selectedIngredients)
            VALUES (?, ?, ?, ?, ?)
        '''
        params = (
            user_id,
            meal_name,
            json.dumps(recipe_ids),
            json.dumps(ingredients_list),
            json.dumps(selected_ingredients)
        )

        # 使用主数据库连接
        execute_query(sql, params, user_id=None)

        return jsonify({
            'success': True,
            'message': '菜单保存成功'
        })

    except Exception as e:
        print(f'保存菜单失败: {e}')
        return jsonify({
            'success': False,
            'message': '保存菜单失败',
            'error': str(e)
        }), 500

@app.route('/api/meal/history', methods=['GET'])
@login_required
def get_meal_history():
    """
    获取用户的菜单历史
    GET /api/meal/history
    """
    try:
        # 确保meal_history表存在
        if not ensure_meal_history_table():
            return jsonify({
                'success': False,
                'message': '数据库初始化失败'
            }), 500

        user_id = session.get('user_id')

        sql = '''
            SELECT id, mealName, recipes, ingredients, selectedIngredients, createdAt
            FROM meal_history
            WHERE userId = ?
            ORDER BY createdAt DESC
        '''
        history = execute_query(sql, (user_id,), user_id=None)

        # 解析JSON字段
        for item in history:
            item['recipes'] = json.loads(item['recipes'])
            item['ingredients'] = json.loads(item['ingredients'])
            item['selectedIngredients'] = json.loads(item['selectedIngredients'])

        return jsonify({
            'success': True,
            'data': history,
            'message': '获取菜单历史成功'
        })

    except Exception as e:
        print(f'获取菜单历史失败: {e}')
        return jsonify({
            'success': False,
            'message': '获取菜单历史失败',
            'error': str(e)
        }), 500

@app.route('/api/meal/history/<int:meal_id>', methods=['DELETE'])
@login_required
def delete_meal_history(meal_id):
    """
    删除历史菜单
    DELETE /api/meal/history/{meal_id}
    """
    try:
        # 确保meal_history表存在
        if not ensure_meal_history_table():
            return jsonify({
                'success': False,
                'message': '数据库初始化失败'
            }), 500

        user_id = session.get('user_id')
        print(f"删除历史菜单: meal_id={meal_id}, user_id={user_id}, session_keys={list(session.keys())}")

        if not user_id:
            print("错误: 用户未登录，session中没有user_id")
            return jsonify({
                'success': False,
                'message': '请先登录'
            }), 401

        # 首先检查该历史菜单是否属于当前用户
        sql = 'SELECT id, userId FROM meal_history WHERE id = ?'
        result = execute_one(sql, (meal_id,), user_id=None)
        print(f"查询结果: {result}")

        if not result:
            print(f"历史菜单不存在: meal_id={meal_id}")
            return jsonify({
                'success': False,
                'message': '历史菜单不存在'
            }), 404

        if result['userId'] != user_id:
            print(f"无权限删除: meal_user_id={result['userId']}, current_user_id={user_id}")
            return jsonify({
                'success': False,
                'message': '无权限删除此历史菜单'
            }), 403

        # 删除历史菜单
        sql = 'DELETE FROM meal_history WHERE id = ?'
        execute_query(sql, (meal_id,), user_id=None)
        print(f"成功删除历史菜单: meal_id={meal_id}")

        return jsonify({
            'success': True,
            'message': '历史菜单删除成功'
        })

    except Exception as e:
        print(f'删除历史菜单失败: {e}')
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': '删除历史菜单失败',
            'error': str(e)
        }), 500

def init_meal_history_table():
    """
    初始化meal_history表（如果不存在）
    """
    try:
        from config.database import get_db_connection
        conn = get_db_connection(user_id=None)  # 主数据库连接
        cursor = conn.cursor()

        # 检查meal_history表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='meal_history'")
        table_exists = cursor.fetchone()

        if not table_exists:
            print("创建meal_history表...")

            # 创建meal_history表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS meal_history (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  userId INTEGER NOT NULL,
                  mealName TEXT NOT NULL,
                  recipes TEXT NOT NULL,
                  ingredients TEXT NOT NULL,
                  selectedIngredients TEXT NOT NULL,
                  createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')

            # 创建索引
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_meal_history_userId ON meal_history (userId)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_meal_history_createdAt ON meal_history (createdAt)')

            conn.commit()
            print("✅ meal_history表创建成功")
        else:
            print("meal_history表已存在")

        conn.close()
        return True

    except Exception as e:
        print(f"初始化meal_history表失败: {e}")
        return False

def ensure_meal_history_table():
    """
    确保meal_history表存在（每次访问相关API时调用）
    """
    return init_meal_history_table()

# ==================== 社区功能 API ====================

@app.route('/api/community/posts/<int:post_id>', methods=['GET'])
@login_required
def get_post_detail(post_id):
    """
    获取单个帖子详情
    GET /api/community/posts/{post_id}
    """
    try:
        user_id = session['user_id']

        # 获取帖子详情，包含点赞数和评论数
        post_query = '''
            SELECT
                p.id, p.content, p.createdAt, p.updatedAt,
                u.nickname, u.id as userId,
                COUNT(DISTINCT l.id) as likeCount,
                COUNT(DISTINCT c.id) as commentCount,
                EXISTS(SELECT 1 FROM likes WHERE postId = p.id AND userId = ?) as isLiked
            FROM posts p
            LEFT JOIN users u ON p.userId = u.id
            LEFT JOIN likes l ON p.id = l.postId
            LEFT JOIN comments c ON p.id = c.postId
            WHERE p.id = ?
            GROUP BY p.id, p.content, p.createdAt, p.updatedAt, u.nickname, u.id
        '''

        post = execute_one(post_query, (user_id, post_id), user_id=None)

        if not post:
            return jsonify({
                'success': False,
                'message': '帖子不存在'
            }), 404

        # 为帖子获取菜品信息
        # 由于无法跨数据库JOIN，我们需要分两步查询
        # 1. 获取帖子的菜品关联信息
        post_recipes_query = 'SELECT recipeId, userId FROM post_recipes WHERE postId = ?'
        post_recipe_entries = execute_query(post_recipes_query, (post_id,), user_id=None)

        # 2. 为每个菜品从对应用户的数据库获取详细信息
        recipes = []
        for entry in post_recipe_entries:
            recipe_id = entry['recipeId']
            recipe_user_id = entry['userId']

            # 从菜品所有者的数据库获取菜品信息
            recipe = execute_one(
                'SELECT id, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition FROM recipes WHERE id = ?',
                (recipe_id,),
                user_id=recipe_user_id
            )
            if recipe:
                recipes.append(recipe)

        post['recipes'] = recipes

        return jsonify({
            'success': True,
            'data': post
        })

    except Exception as e:
        print(f"获取帖子详情失败: {e}")
        return jsonify({
            'success': False,
            'message': '获取帖子详情失败'
        }), 500

@app.route('/api/community/posts', methods=['GET'])
@login_required
def get_posts():
    """
    获取社区帖子列表
    GET /api/community/posts?page=1&limit=20
    """
    try:
        user_id = session['user_id']
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        offset = (page - 1) * limit

        # 获取帖子列表，包含点赞数和评论数
        posts_query = '''
            SELECT
                p.id, p.content, p.createdAt, p.updatedAt,
                u.nickname,
                COUNT(DISTINCT l.id) as likeCount,
                COUNT(DISTINCT c.id) as commentCount,
                EXISTS(SELECT 1 FROM likes WHERE postId = p.id AND userId = ?) as isLiked
            FROM posts p
            LEFT JOIN users u ON p.userId = u.id
            LEFT JOIN likes l ON p.id = l.postId
            LEFT JOIN comments c ON p.id = c.postId
            GROUP BY p.id, p.content, p.createdAt, p.updatedAt, u.nickname
            ORDER BY p.createdAt DESC
            LIMIT ? OFFSET ?
        '''

        posts = execute_query(posts_query, (user_id, limit, offset))
        print(f"Debug: Found {len(posts)} posts")

        # 为每个帖子获取菜品信息
        for post in posts:
            # 获取帖子的菜品关联信息
            post_recipe_entries = execute_query(
                'SELECT recipeId, userId FROM post_recipes WHERE postId = ?',
                (post['id'],)
            )

            # 为每个菜品从对应用户的数据库获取详细信息
            recipes = []
            for entry in post_recipe_entries:
                recipe_id = entry['recipeId']
                recipe_user_id = entry['userId']

                # 从菜品所有者的数据库获取菜品信息
                recipe = execute_one(
                    'SELECT id, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition FROM recipes WHERE id = ?',
                    (recipe_id,),
                    user_id=recipe_user_id
                )
                if recipe:
                    recipes.append(recipe)

            # 如果没有找到菜品，使用默认菜品
            if not recipes:
                recipes = [{'id': 1, 'name': '菜品加载中...', 'cuisine': '中餐', 'taste': '未知', 'ingredients': '未知', 'cookTime': 30, 'difficulty': '未知', 'nutrition': '{}'}]

            post['recipes'] = recipes

        return jsonify({
            'success': True,
            'data': posts,
            'pagination': {
                'page': page,
                'limit': limit
            }
        })

    except Exception as e:
        print(f"获取帖子列表失败: {e}")
        return jsonify({
            'success': False,
            'message': '获取帖子列表失败'
        }), 500

@app.route('/api/community/posts', methods=['POST'])
@login_required
def create_post():
    """
    发布新帖子
    POST /api/community/posts
    Body:
      - content: 文案内容
      - recipeIds: 菜品ID数组
    """
    try:
        user_id = session['user_id']
        data = request.get_json()

        content = data.get('content', '').strip()
        recipe_ids = data.get('recipeIds', [])

        if not content:
            return jsonify({
                'success': False,
                'message': '文案内容不能为空'
            }), 400

        if not recipe_ids:
            return jsonify({
                'success': False,
                'message': '至少要选择一个菜品'
            }), 400

        # 验证菜品ID是否属于当前用户，并收集菜品信息
        recipe_info_map = {}
        for recipe_id in recipe_ids:
            recipe = execute_one(
                'SELECT id FROM recipes WHERE id = ? AND userId = ?',
                (recipe_id, user_id),
                user_id=user_id
            )
            if not recipe:
                return jsonify({
                    'success': False,
                    'message': f'菜品ID {recipe_id} 不存在或不属于您'
                }), 400
            recipe_info_map[recipe_id] = user_id  # 存储菜品ID和其所属用户ID的映射

        # 创建帖子（插入到主数据库）
        post_result = execute_one(
            'INSERT INTO posts (userId, content) VALUES (?, ?) RETURNING id',
            (user_id, content),
            user_id=None
        )

        post_id = post_result['id']

        # 添加菜品关联（插入到主数据库）
        for recipe_id in recipe_ids:
            recipe_owner_id = recipe_info_map[recipe_id]
            execute_query(
                'INSERT INTO post_recipes (postId, recipeId, userId) VALUES (?, ?, ?)',
                (post_id, recipe_id, recipe_owner_id),
                user_id=None  # 明确指定使用主数据库
            )

        return jsonify({
            'success': True,
            'message': '发布成功',
            'data': {'postId': post_id}
        })

    except Exception as e:
        print(f"发布帖子失败: {e}")
        return jsonify({
            'success': False,
            'message': '发布失败'
        }), 500

@app.route('/api/community/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    """
    删除帖子（只有发布者可以删除）
    DELETE /api/community/posts/{post_id}
    """
    try:
        user_id = session['user_id']

        # 验证帖子是否存在且属于当前用户
        post = execute_one(
            'SELECT id FROM posts WHERE id = ? AND userId = ?',
            (post_id, user_id),
            user_id=None
        )

        if not post:
            return jsonify({
                'success': False,
                'message': '帖子不存在或无权限删除'
            }), 404

        # 删除帖子（级联删除会自动删除相关记录）
        execute_query('DELETE FROM posts WHERE id = ?', (post_id,), user_id=None)

        return jsonify({
            'success': True,
            'message': '删除成功'
        })

    except Exception as e:
        print(f"删除帖子失败: {e}")
        return jsonify({
            'success': False,
            'message': '删除失败'
        }), 500

@app.route('/api/community/posts/<int:post_id>/comments', methods=['GET'])
@login_required
def get_comments(post_id):
    """
    获取帖子的评论列表
    GET /api/community/posts/{post_id}/comments
    """
    try:
        user_id = session['user_id']

        # 验证帖子是否存在
        post = execute_one('SELECT id FROM posts WHERE id = ?', (post_id,))
        if not post:
            return jsonify({
                'success': False,
                'message': '帖子不存在'
            }), 404

        # 获取评论列表，包含点赞数
        comments_query = '''
            SELECT
                c.id, c.content, c.createdAt, c.updatedAt,
                u.nickname,
                COUNT(l.id) as likeCount,
                EXISTS(SELECT 1 FROM likes WHERE commentId = c.id AND userId = ?) as isLiked
            FROM comments c
            LEFT JOIN users u ON c.userId = u.id
            LEFT JOIN likes l ON c.id = l.commentId
            WHERE c.postId = ?
            GROUP BY c.id, c.content, c.createdAt, c.updatedAt, u.nickname
            ORDER BY c.createdAt ASC
        '''

        comments = execute_query(comments_query, (user_id, post_id), user_id=None)

        return jsonify({
            'success': True,
            'data': comments
        })

    except Exception as e:
        print(f"获取评论失败: {e}")
        return jsonify({
            'success': False,
            'message': '获取评论失败'
        }), 500

@app.route('/api/community/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def create_comment(post_id):
    """
    发表评论
    POST /api/community/posts/{post_id}/comments
    Body:
      - content: 评论内容
    """
    try:
        user_id = session['user_id']
        data = request.get_json()

        content = data.get('content', '').strip()

        if not content:
            return jsonify({
                'success': False,
                'message': '评论内容不能为空'
            }), 400

        # 验证帖子是否存在
        post = execute_one('SELECT id FROM posts WHERE id = ?', (post_id,))
        if not post:
            return jsonify({
                'success': False,
                'message': '帖子不存在'
            }), 404

        # 创建评论
        execute_query(
            'INSERT INTO comments (postId, userId, content) VALUES (?, ?, ?)',
            (post_id, user_id, content),
            user_id=None
        )

        return jsonify({
            'success': True,
            'message': '评论成功'
        })

    except Exception as e:
        print(f"发表评论失败: {e}")
        return jsonify({
            'success': False,
            'message': '评论失败'
        }), 500

@app.route('/api/community/comments/<int:comment_id>', methods=['DELETE'])
@login_required
def delete_comment(comment_id):
    """
    删除评论（只有评论者可以删除）
    DELETE /api/community/comments/{comment_id}
    """
    try:
        user_id = session['user_id']

        # 验证评论是否存在且属于当前用户
        comment = execute_one(
            'SELECT id FROM comments WHERE id = ? AND userId = ?',
            (comment_id, user_id),
            user_id=None
        )

        if not comment:
            return jsonify({
                'success': False,
                'message': '评论不存在或无权限删除'
            }), 404

        # 删除评论
        execute_query('DELETE FROM comments WHERE id = ?', (comment_id,), user_id=None)

        return jsonify({
            'success': True,
            'message': '删除成功'
        })

    except Exception as e:
        print(f"删除评论失败: {e}")
        return jsonify({
            'success': False,
            'message': '删除失败'
        }), 500

@app.route('/api/community/posts/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    """
    点赞/取消点赞帖子
    POST /api/community/posts/{post_id}/like
    """
    try:
        user_id = session['user_id']

        # 验证帖子是否存在
        post = execute_one('SELECT id FROM posts WHERE id = ?', (post_id,))
        if not post:
            return jsonify({
                'success': False,
                'message': '帖子不存在'
            }), 404

        # 检查是否已经点赞
        existing_like = execute_one(
            'SELECT id FROM likes WHERE postId = ? AND userId = ?',
            (post_id, user_id),
            user_id=None
        )

        if existing_like:
            # 取消点赞
            execute_query(
                'DELETE FROM likes WHERE postId = ? AND userId = ?',
                (post_id, user_id),
                user_id=None
            )
            action = 'unlike'
        else:
            # 点赞
            execute_query(
                'INSERT INTO likes (userId, postId) VALUES (?, ?)',
                (user_id, post_id),
                user_id=None
            )
            action = 'like'

        return jsonify({
            'success': True,
            'action': action
        })

    except Exception as e:
        print(f"点赞操作失败: {e}")
        return jsonify({
            'success': False,
            'message': '操作失败'
        }), 500

@app.route('/api/community/comments/<int:comment_id>/like', methods=['POST'])
@login_required
def like_comment(comment_id):
    """
    点赞/取消点赞评论
    POST /api/community/comments/{comment_id}/like
    """
    try:
        user_id = session['user_id']

        # 验证评论是否存在
        comment = execute_one('SELECT id FROM comments WHERE id = ?', (comment_id,))
        if not comment:
            return jsonify({
                'success': False,
                'message': '评论不存在'
            }), 404

        # 检查是否已经点赞
        existing_like = execute_one(
            'SELECT id FROM likes WHERE commentId = ? AND userId = ?',
            (comment_id, user_id),
            user_id=None
        )

        if existing_like:
            # 取消点赞
            execute_query(
                'DELETE FROM likes WHERE commentId = ? AND userId = ?',
                (comment_id, user_id),
                user_id=None
            )
            action = 'unlike'
        else:
            # 点赞
            execute_query(
                'INSERT INTO likes (userId, commentId) VALUES (?, ?)',
                (user_id, comment_id),
                user_id=None
            )
            action = 'like'

        return jsonify({
            'success': True,
            'action': action
        })

    except Exception as e:
        print(f"点赞评论失败: {e}")
        return jsonify({
            'success': False,
            'message': '操作失败'
        }), 500

@app.route('/api/community/recipes/add', methods=['POST'])
@login_required
def add_recipes_to_user():
    """
    将其他用户的菜品添加到自己的数据库
    POST /api/community/recipes/add
    Body:
      - recipeIds: 要添加的菜品ID数组
    """
    try:
        user_id = session['user_id']
        data = request.get_json()

        recipe_ids = data.get('recipeIds', [])

        if not recipe_ids:
            return jsonify({
                'success': False,
                'message': '请选择要添加的菜品'
            }), 400

        added_count = 0
        skipped_count = 0

        for recipe_id in recipe_ids:
            # 获取菜品信息
            recipe = execute_one('SELECT * FROM recipes WHERE id = ?', (recipe_id,))
            if not recipe:
                continue

            # 检查用户是否已经有这个菜品（根据名称检查）
            existing_recipe = execute_one(
                'SELECT id FROM recipes WHERE userId = ? AND name = ?',
                (user_id, recipe['name']),
                user_id=user_id
            )

            if existing_recipe:
                skipped_count += 1
                continue

            # 添加菜品到用户数据库
            execute_query(
                '''INSERT INTO recipes (userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (user_id, recipe['name'], recipe['cuisine'], recipe['taste'],
                 recipe['ingredients'], recipe['cookTime'], recipe['difficulty'], recipe['nutrition']),
                user_id=user_id
            )
            added_count += 1

        return jsonify({
            'success': True,
            'message': f'成功添加 {added_count} 个菜品，跳过 {skipped_count} 个重复菜品',
            'data': {
                'added': added_count,
                'skipped': skipped_count
            }
        })

    except Exception as e:
        print(f"添加菜品失败: {e}")
        return jsonify({
            'success': False,
            'message': '添加失败'
        }), 500

def internal_error(error):
    return jsonify({
        'success': False,
        'message': '服务器内部错误',
        'error': str(error)
    }), 500


if __name__ == '__main__':
    # 开发模式运行
    import os
    os.environ['FLASK_SKIP_DOTENV'] = '1'  # 禁用 Flask 自动加载 dotenv
    app.run(host='127.0.0.1', port=3000, debug=False)

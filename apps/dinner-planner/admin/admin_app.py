#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后台管理系统 - 吃什么决策器
用于管理用户信息、菜品数据、菜单历史和社区帖子
"""

import os
import sqlite3
import json
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session
from flask_cors import CORS
from functools import wraps
import hashlib

app = Flask(__name__)
app.secret_key = os.environ.get("ADMIN_SESSION_KEY") or os.urandom(32)
ADMIN_PASSWORD = os.environ["DINNER_ADMIN_PASSWORD"]
if not ADMIN_PASSWORD:
    raise RuntimeError("DINNER_ADMIN_PASSWORD must be set")
CORS(app, origins=['http://localhost:8080'])  # 允许前端访问

# 数据库路径
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'main.db')

def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
@admin_required
def index():
    """后台管理首页"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """管理员登录 (表单方式)"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 简单的管理员验证 (实际项目中应该使用更安全的方式)
        if username == "admin" and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误')

    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    """管理员登录 (API方式)"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        # 简单的管理员验证
        if username == "admin" and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return jsonify({
                'success': True,
                'message': '登录成功',
                'token': 'admin_logged_in'  # 简化处理，实际应该生成JWT
            })
        else:
            return jsonify({
                'success': False,
                'message': '用户名或密码错误'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': '登录失败，请稍后重试'
        })

@app.route('/logout')
def logout():
    """管理员登出"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('login'))

# ==================== 用户管理 ====================

@app.route('/api/users')
@admin_required
def get_users():
    """获取用户列表"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 获取分页参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page

        # 查询用户总数
        cursor.execute('SELECT COUNT(*) as total FROM users')
        total = cursor.fetchone()['total']

        # 查询用户列表
        cursor.execute('''
            SELECT id, username, nickname, phone, age, occupation,
                   createdAt, updatedAt
            FROM users
            ORDER BY createdAt DESC
            LIMIT ? OFFSET ?
        ''', (per_page, offset))

        users = []
        for row in cursor.fetchall():
            user = dict(row)
            # 获取用户的偏好信息
            cursor.execute('SELECT * FROM user_preferences WHERE userId = ?', (user['id'],))
            preference = cursor.fetchone()
            user['preference'] = dict(preference) if preference else None

            # 获取用户的菜品数量
            cursor.execute('SELECT COUNT(*) as recipe_count FROM recipes WHERE userId = ?', (user['id'],))
            user['recipe_count'] = cursor.fetchone()['recipe_count']

            # 获取用户的菜单历史数量
            cursor.execute('SELECT COUNT(*) as meal_count FROM meal_history WHERE userId = ?', (user['id'],))
            user['meal_count'] = cursor.fetchone()['meal_count']

            # 获取用户的帖子数量
            cursor.execute('SELECT COUNT(*) as post_count FROM posts WHERE userId = ?', (user['id'],))
            user['post_count'] = cursor.fetchone()['post_count']

            users.append(user)

        conn.close()

        return jsonify({
            'success': True,
            'data': users,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """删除用户及其所有关联数据"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 检查用户是否存在
        cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': '用户不存在'})

        # 删除用户的所有关联数据（外键约束会自动删除）
        # 1. 删除用户历史记录 (user_history)
        # 2. 删除菜单历史 (meal_history)
        # 3. 删除用户偏好 (user_preferences)
        # 4. 删除帖子相关数据 (comments, likes, post_recipes, posts)
        # 5. 删除菜品 (recipes)
        # 6. 最后删除用户 (users)

        # 删除操作会通过外键约束自动级联删除
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '用户及其所有关联数据已删除'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """更新用户信息"""
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # 更新用户信息
        cursor.execute('''
            UPDATE users
            SET nickname = ?, phone = ?, age = ?, occupation = ?, updatedAt = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (data['nickname'], data.get('phone'), data.get('age'), data.get('occupation'), user_id))

        # 更新用户偏好
        if 'preference' in data:
            pref = data['preference']
            cursor.execute('''
                INSERT OR REPLACE INTO user_preferences
                (userId, tastePreference, cuisinePreference, healthGoal, fitnessGoal, dietaryHabits, avoidIngredients)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                pref.get('tastePreference'),
                pref.get('cuisinePreference'),
                pref.get('healthGoal'),
                pref.get('fitnessGoal'),
                json.dumps(pref.get('dietaryHabits', [])),
                json.dumps(pref.get('avoidIngredients', []))
            ))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '用户信息已更新'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 菜品管理 ====================

@app.route('/api/recipes')
@admin_required
def get_recipes():
    """获取菜品列表（从所有用户数据库中查询）"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 获取分页参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page

        # 获取用户ID筛选
        user_id_filter = request.args.get('user_id')

        # 获取所有用户
        if user_id_filter:
            cursor.execute('SELECT id, username, nickname FROM users WHERE id = ?', (user_id_filter,))
        else:
            cursor.execute('SELECT id, username, nickname FROM users')

        users = cursor.fetchall()
        conn.close()

        # 从每个用户的数据库中收集菜品数据
        all_recipes = []
        for user in users:
            try:
                # 连接用户数据库
                user_conn = sqlite3.connect(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', f'user_{user["id"]}.db'))
                user_conn.row_factory = sqlite3.Row
                user_cursor = user_conn.cursor()

                # 查询用户的菜品
                user_cursor.execute('''
                    SELECT id, userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition, createdAt, updatedAt
                    FROM recipes
                    ORDER BY createdAt DESC
                ''')

                user_recipes = user_cursor.fetchall()
                for recipe in user_recipes:
                    recipe_dict = dict(recipe)
                    # 添加用户信息
                    recipe_dict['username'] = user['username']
                    recipe_dict['nickname'] = user['nickname']
                    # 解析JSON字段
                    recipe_dict['ingredients'] = json.loads(recipe_dict['ingredients']) if recipe_dict['ingredients'] else []
                    recipe_dict['nutrition'] = json.loads(recipe_dict['nutrition']) if recipe_dict['nutrition'] else {}
                    all_recipes.append(recipe_dict)

                user_conn.close()
            except Exception as e:
                print(f"查询用户 {user['username']} 的菜品失败: {e}")
                continue

        # 按创建时间排序
        all_recipes.sort(key=lambda x: x['createdAt'], reverse=True)

        # 分页
        total = len(all_recipes)
        start_index = offset
        end_index = offset + per_page
        paginated_recipes = all_recipes[start_index:end_index]

        return jsonify({
            'success': True,
            'data': paginated_recipes,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })

    except Exception as e:
        print(f"获取菜品列表失败: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/recipes/<int:recipe_id>', methods=['DELETE'])
@admin_required
def delete_recipe(recipe_id):
    """删除菜品及其关联数据"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 首先需要找到这个菜品属于哪个用户
        # 从所有用户数据库中查找这个菜品
        cursor.execute('SELECT id, username FROM users')
        users = cursor.fetchall()
        conn.close()

        recipe_found = False
        recipe_owner = None

        for user in users:
            try:
                user_conn = sqlite3.connect(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', f'user_{user["id"]}.db'))
                user_conn.row_factory = sqlite3.Row
                user_cursor = user_conn.cursor()

                # 检查菜品是否存在于这个用户的数据库中
                user_cursor.execute('SELECT id FROM recipes WHERE id = ?', (recipe_id,))
                if user_cursor.fetchone():
                    recipe_found = True
                    recipe_owner = user['id']
                    # 删除菜品
                    user_cursor.execute('DELETE FROM recipes WHERE id = ?', (recipe_id,))
                    user_conn.commit()
                    break

                user_conn.close()
            except Exception as e:
                print(f"查询用户 {user['username']} 的数据库失败: {e}")
                continue

        if not recipe_found:
            return jsonify({'success': False, 'message': '菜品不存在'})

        return jsonify({'success': True, 'message': '菜品已删除'})

    except Exception as e:
        print(f"删除菜品失败: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/recipes', methods=['POST'])
@admin_required
def create_recipe():
    """创建菜品"""
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # 检查用户是否存在
        cursor.execute('SELECT id FROM users WHERE id = ?', (data['userId'],))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': '用户不存在'})

        conn.close()

        # 在用户数据库中创建菜品
        try:
            user_conn = sqlite3.connect(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', f'user_{data["userId"]}.db'))
            user_cursor = user_conn.cursor()

            # 插入菜品
            user_cursor.execute('''
                INSERT INTO recipes
                (userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['userId'],
                data['name'],
                data['cuisine'],
                data['taste'],
                json.dumps(data['ingredients']),
                data['cookTime'],
                data['difficulty'],
                json.dumps(data['nutrition'])
            ))

            user_conn.commit()
            user_conn.close()

        except Exception as e:
            print(f"在用户数据库中创建菜品失败: {e}")
            return jsonify({'success': False, 'message': '创建菜品失败'})

        return jsonify({'success': True, 'message': '菜品已创建'})

    except Exception as e:
        print(f"创建菜品失败: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/recipes/<int:recipe_id>', methods=['PUT'])
@admin_required
def update_recipe(recipe_id):
    """更新菜品"""
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # 首先需要找到这个菜品属于哪个用户
        cursor.execute('SELECT id, username FROM users')
        users = cursor.fetchall()
        conn.close()

        recipe_found = False
        recipe_owner = None

        for user in users:
            try:
                user_conn = sqlite3.connect(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', f'user_{user["id"]}.db'))
                user_conn.row_factory = sqlite3.Row
                user_cursor = user_conn.cursor()

                # 检查菜品是否存在于这个用户的数据库中
                user_cursor.execute('SELECT id FROM recipes WHERE id = ?', (recipe_id,))
                if user_cursor.fetchone():
                    recipe_found = True
                    recipe_owner = user['id']
                    # 更新菜品
                    user_cursor.execute('''
                        UPDATE recipes
                        SET name = ?, cuisine = ?, taste = ?, ingredients = ?,
                            cookTime = ?, difficulty = ?, nutrition = ?, updatedAt = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (
                        data['name'],
                        data['cuisine'],
                        data['taste'],
                        json.dumps(data['ingredients']),
                        data['cookTime'],
                        data['difficulty'],
                        json.dumps(data['nutrition']),
                        recipe_id
                    ))
                    user_conn.commit()
                    break

                user_conn.close()
            except Exception as e:
                print(f"查询用户 {user['username']} 的数据库失败: {e}")
                continue

        if not recipe_found:
            return jsonify({'success': False, 'message': '菜品不存在'})

        return jsonify({'success': True, 'message': '菜品已更新'})

    except Exception as e:
        print(f"更新菜品失败: {e}")
        return jsonify({'success': False, 'message': str(e)})

# ==================== 菜单历史管理 ====================

@app.route('/api/meal-history')
@admin_required
def get_meal_history():
    """获取菜单历史列表"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 获取分页参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page

        # 获取用户ID筛选
        user_id = request.args.get('user_id')
        where_clause = 'WHERE 1=1'
        params = []

        if user_id:
            where_clause += ' AND mh.userId = ?'
            params.append(user_id)

        # 查询菜单历史总数
        cursor.execute(f'SELECT COUNT(*) as total FROM meal_history mh {where_clause}', params)
        total = cursor.fetchone()['total']

        # 查询菜单历史列表
        query = f'''
            SELECT mh.*, u.username, u.nickname
            FROM meal_history mh
            LEFT JOIN users u ON mh.userId = u.id
            {where_clause}
            ORDER BY mh.createdAt DESC
            LIMIT ? OFFSET ?
        '''
        cursor.execute(query, params + [per_page, offset])

        meals = []
        for row in cursor.fetchall():
            meal = dict(row)
            # 解析JSON字段
            meal['recipes'] = json.loads(meal['recipes'])
            meal['ingredients'] = json.loads(meal['ingredients'])
            meal['selectedIngredients'] = json.loads(meal['selectedIngredients'])
            meals.append(meal)

        conn.close()

        return jsonify({
            'success': True,
            'data': meals,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/meal-history/<int:meal_id>', methods=['DELETE'])
@admin_required
def delete_meal_history(meal_id):
    """删除菜单历史"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 检查菜单历史是否存在
        cursor.execute('SELECT id FROM meal_history WHERE id = ?', (meal_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': '菜单历史不存在'})

        # 删除菜单历史
        cursor.execute('DELETE FROM meal_history WHERE id = ?', (meal_id,))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '菜单历史已删除'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 评论管理 ====================

@app.route('/api/comments')
@admin_required
def get_comments():
    """获取评论列表"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 获取分页参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page

        # 获取帖子ID筛选
        post_id = request.args.get('post_id')
        # 获取用户ID筛选
        user_id = request.args.get('user_id')
        where_clause = 'WHERE 1=1'
        params = []

        if post_id:
            where_clause += ' AND c.postId = ?'
            params.append(post_id)
        if user_id:
            where_clause += ' AND c.userId = ?'
            params.append(user_id)

        # 查询评论总数
        cursor.execute(f'SELECT COUNT(*) as total FROM comments c {where_clause}', params)
        total = cursor.fetchone()['total']

        # 查询评论列表
        query = f'''
            SELECT c.*, u.username, u.nickname, p.content as post_content
            FROM comments c
            LEFT JOIN users u ON c.userId = u.id
            LEFT JOIN posts p ON c.postId = p.id
            {where_clause}
            ORDER BY c.createdAt DESC
            LIMIT ? OFFSET ?
        '''
        cursor.execute(query, params + [per_page, offset])

        comments = []
        for row in cursor.fetchall():
            comment = dict(row)
            # 获取该评论的点赞数
            cursor.execute('SELECT COUNT(*) as like_count FROM likes WHERE commentId = ?', (comment['id'],))
            comment['like_count'] = cursor.fetchone()['like_count']
            comments.append(comment)

        conn.close()

        return jsonify({
            'success': True,
            'data': comments,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/comments/<int:comment_id>', methods=['DELETE'])
@admin_required
def delete_comment(comment_id):
    """删除评论及其关联数据"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 检查评论是否存在
        cursor.execute('SELECT id FROM comments WHERE id = ?', (comment_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': '评论不存在'})

        # 删除评论（外键约束会自动删除关联的likes记录）
        cursor.execute('DELETE FROM comments WHERE id = ?', (comment_id,))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '评论已删除'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/comments/<int:comment_id>', methods=['PUT'])
@admin_required
def update_comment(comment_id):
    """更新评论内容"""
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # 更新评论
        cursor.execute('''
            UPDATE comments
            SET content = ?, updatedAt = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (data['content'], comment_id))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '评论已更新'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 社区帖子管理 ====================

@app.route('/api/posts')
@admin_required
def get_posts():
    """获取帖子列表"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 获取分页参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page

        # 获取用户ID筛选
        user_id = request.args.get('user_id')
        where_clause = 'WHERE 1=1'
        params = []

        if user_id:
            where_clause += ' AND p.userId = ?'
            params.append(user_id)

        # 查询帖子总数
        cursor.execute(f'SELECT COUNT(*) as total FROM posts p {where_clause}', params)
        total = cursor.fetchone()['total']

        # 查询帖子列表
        query = f'''
            SELECT p.*, u.username, u.nickname,
                   (SELECT COUNT(*) FROM likes WHERE postId = p.id) as like_count,
                   (SELECT COUNT(*) FROM comments WHERE postId = p.id) as comment_count,
                   (SELECT COUNT(*) FROM post_recipes WHERE postId = p.id) as recipe_count
            FROM posts p
            LEFT JOIN users u ON p.userId = u.id
            {where_clause}
            ORDER BY p.createdAt DESC
            LIMIT ? OFFSET ?
        '''
        cursor.execute(query, params + [per_page, offset])

        posts = []
        for row in cursor.fetchall():
            post = dict(row)
            # 获取帖子的菜品信息
            cursor.execute('''
                SELECT pr.*, r.name as recipe_name, r.cuisine, r.taste
                FROM post_recipes pr
                LEFT JOIN recipes r ON pr.recipeId = r.id
                WHERE pr.postId = ?
            ''', (post['id'],))
            post['recipes'] = [dict(row) for row in cursor.fetchall()]
            posts.append(post)

        conn.close()

        return jsonify({
            'success': True,
            'data': posts,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
@admin_required
def delete_post(post_id):
    """删除帖子及其所有关联数据"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 检查帖子是否存在
        cursor.execute('SELECT id FROM posts WHERE id = ?', (post_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': '帖子不存在'})

        # 删除帖子（外键约束会自动删除关联的comments, likes, post_recipes记录）
        cursor.execute('DELETE FROM posts WHERE id = ?', (post_id,))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '帖子及其所有关联数据已删除'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
@admin_required
def update_post(post_id):
    """更新帖子内容"""
    try:
        data = request.get_json()
        conn = get_db_connection()
        cursor = conn.cursor()

        # 更新帖子
        cursor.execute('''
            UPDATE posts
            SET content = ?, updatedAt = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (data['content'], post_id))

        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '帖子已更新'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# ==================== 统计信息 ====================

@app.route('/api/stats')
@admin_required
def get_stats():
    """获取系统统计信息"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        stats = {}

        # 用户统计
        cursor.execute('SELECT COUNT(*) as count FROM users')
        stats['user_count'] = cursor.fetchone()['count']

        # 菜品统计
        cursor.execute('SELECT COUNT(*) as count FROM recipes')
        stats['recipe_count'] = cursor.fetchone()['count']

        # 菜单历史统计
        cursor.execute('SELECT COUNT(*) as count FROM meal_history')
        stats['meal_count'] = cursor.fetchone()['count']

        # 帖子统计
        cursor.execute('SELECT COUNT(*) as count FROM posts')
        stats['post_count'] = cursor.fetchone()['count']

        # 评论统计
        cursor.execute('SELECT COUNT(*) as count FROM comments')
        stats['comment_count'] = cursor.fetchone()['count']

        # 点赞统计
        cursor.execute('SELECT COUNT(*) as count FROM likes')
        stats['like_count'] = cursor.fetchone()['count']

        conn.close()

        return jsonify({'success': True, 'data': stats})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    print("后台管理系统启动中...")
    print("访问地址: http://localhost:8080")
    app.run(host='127.0.0.1', port=8080, debug=False)

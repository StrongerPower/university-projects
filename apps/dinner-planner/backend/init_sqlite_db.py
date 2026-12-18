import sqlite3
import os

# 配置路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_DB_FILE = os.path.join(BASE_DIR, 'main.db')  # 主数据库存储用户信息
SCHEMA_FILE = os.path.join(os.path.dirname(BASE_DIR), 'database', 'schema_sqlite.sql')

def init_main_db():
    """初始化主数据库（从schema文件读取所有表结构）"""
    print(f"正在初始化主数据库: {MAIN_DB_FILE}")

    try:
        # 连接数据库
        conn = sqlite3.connect(MAIN_DB_FILE)
        cursor = conn.cursor()

        # 手动创建所有表结构（避免直接执行整个schema文件）
        print("创建数据库表结构...")

        # 用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                nickname TEXT NOT NULL,
                phone TEXT,
                age INTEGER,
                occupation TEXT,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_users_timestamp
            AFTER UPDATE ON users
            BEGIN
                UPDATE users SET updatedAt = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END
        ''')

        # 菜品表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                name TEXT NOT NULL,
                cuisine TEXT NOT NULL,
                taste TEXT NOT NULL,
                ingredients TEXT NOT NULL,
                cookTime INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                nutrition TEXT NOT NULL,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_recipes_timestamp
            AFTER UPDATE ON recipes
            BEGIN
                UPDATE recipes SET updatedAt = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END
        ''')

        # 用户偏好表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL UNIQUE,
                tastePreference TEXT,
                cuisinePreference TEXT,
                healthGoal TEXT,
                fitnessGoal TEXT,
                dietaryHabits TEXT,
                avoidIngredients TEXT,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_user_preferences_timestamp
            AFTER UPDATE ON user_preferences
            BEGIN
                UPDATE user_preferences SET updatedAt = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END
        ''')

        # 用户历史记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                recipeId INTEGER NOT NULL,
                chooseTime DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (recipeId) REFERENCES recipes(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_userId ON user_history (userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_chooseTime ON user_history (chooseTime)')

        # 用户菜单历史表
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

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_meal_history_userId ON meal_history (userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_meal_history_createdAt ON meal_history (createdAt)')

        # 社区帖子表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                content TEXT NOT NULL,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # 帖子菜品关联表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS post_recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                postId INTEGER NOT NULL,
                recipeId INTEGER NOT NULL,
                userId INTEGER NOT NULL,
                FOREIGN KEY (postId) REFERENCES posts(id) ON DELETE CASCADE,
                FOREIGN KEY (recipeId) REFERENCES recipes(id) ON DELETE CASCADE,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # 评论表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                postId INTEGER NOT NULL,
                userId INTEGER NOT NULL,
                content TEXT NOT NULL,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (postId) REFERENCES posts(id) ON DELETE CASCADE,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # 点赞表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                postId INTEGER NULL,
                commentId INTEGER NULL,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (postId) REFERENCES posts(id) ON DELETE CASCADE,
                FOREIGN KEY (commentId) REFERENCES comments(id) ON DELETE CASCADE,
                UNIQUE(userId, postId),
                UNIQUE(userId, commentId)
            )
        ''')

        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_userId ON posts (userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_createdAt ON posts (createdAt)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_post_recipes_postId ON post_recipes (postId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_post_recipes_recipeId ON post_recipes (recipeId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_postId ON comments (postId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_userId ON comments (userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_createdAt ON comments (createdAt)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_likes_postId ON likes (postId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_likes_commentId ON likes (commentId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_likes_userId ON likes (userId)')

        print("✅ 数据库表结构创建完成")

        # 仅在显式指定演示口令时创建样例用户
        demo_password = os.getenv("DINNER_DEMO_PASSWORD")
        test_users = [("demo", demo_password, "演示用户")] if demo_password else []
        user_ids = []
        for username, password, nickname in test_users:
            try:
                cursor.execute('''
                    INSERT INTO users (username, password, nickname)
                    VALUES (?, ?, ?)
                ''', (username, password, nickname))
                user_id = cursor.lastrowid
                user_ids.append(user_id)
                print(f"  ✅ 添加用户: {username} (ID: {user_id})")
            except Exception as e:
                print(f"  ❌ 添加用户失败 {username}: {e}")

        print("✅ 测试用户数据添加完成")

        # 为刚添加的用户添加示例菜品数据
        if user_ids:
            print(f"正在为 {len(user_ids)} 个用户添加示例菜品数据...")

            # 示例菜品数据
            sample_recipes = [
                ('麻婆豆腐', '川菜', '麻辣', '["豆腐", "牛肉末", "豆瓣酱", "花椒", "葱", "姜", "蒜"]', 20, '中等', '{"calorie": 180, "protein": 12, "fat": 8, "carbohydrate": 15}'),
                ('宫保鸡丁', '川菜', '麻辣', '["鸡胸肉", "花生", "干辣椒", "花椒", "葱", "姜", "蒜"]', 25, '中等', '{"calorie": 250, "protein": 25, "fat": 10, "carbohydrate": 18}'),
                ('清蒸鲈鱼', '粤菜', '清淡', '["鲈鱼", "葱", "姜", "蒸鱼豉油"]', 15, '简单', '{"calorie": 150, "protein": 20, "fat": 5, "carbohydrate": 2}'),
                ('白切鸡', '粤菜', '清淡', '["鸡", "姜", "葱", "蒜"]', 30, '简单', '{"calorie": 200, "protein": 22, "fat": 8, "carbohydrate": 3}'),
                ('糖醋里脊', '鲁菜', '酸甜', '["猪里脊", "鸡蛋", "面粉", "糖", "醋", "番茄酱"]', 30, '中等', '{"calorie": 280, "protein": 18, "fat": 12, "carbohydrate": 25}'),
                ('西红柿鸡蛋', '家常菜', '清淡', '["西红柿", "鸡蛋", "葱", "糖", "盐"]', 10, '简单', '{"calorie": 120, "protein": 8, "fat": 6, "carbohydrate": 10}'),
                ('蒜蓉西兰花', '家常菜', '清淡', '["西兰花", "蒜", "盐", "油"]', 8, '简单', '{"calorie": 50, "protein": 4, "fat": 2, "carbohydrate": 6}'),
                ('红烧肉', '家常菜', '咸鲜', '["五花肉", "冰糖", "生抽", "老抽", "料酒", "葱", "姜"]', 60, '中等', '{"calorie": 350, "protein": 15, "fat": 25, "carbohydrate": 12}'),
                ('酸辣土豆丝', '川菜', '酸辣', '["土豆", "干辣椒", "醋", "花椒", "葱"]', 10, '简单', '{"calorie": 100, "protein": 2, "fat": 3, "carbohydrate": 18}'),
                ('水煮鱼', '川菜', '麻辣', '["鱼片", "豆芽", "干辣椒", "花椒", "豆瓣酱", "葱", "姜", "蒜"]', 30, '困难', '{"calorie": 220, "protein": 22, "fat": 10, "carbohydrate": 8}'),
                ('蒸蛋羹', '家常菜', '清淡', '["鸡蛋", "水", "盐", "香油"]', 10, '简单', '{"calorie": 80, "protein": 6, "fat": 5, "carbohydrate": 2}'),
                ('凉拌黄瓜', '家常菜', '清淡', '["黄瓜", "蒜", "醋", "香油", "盐"]', 5, '简单', '{"calorie": 30, "protein": 1, "fat": 1, "carbohydrate": 4}'),
            ]

            # 为每个用户分配一些菜品
            for i, user_id in enumerate(user_ids):
                # 每个用户分配3-4个菜品
                recipes_per_user = 4
                start_idx = (i * recipes_per_user) % len(sample_recipes)

                assigned_recipes = []
                for j in range(recipes_per_user):
                    recipe_idx = (start_idx + j) % len(sample_recipes)
                    assigned_recipes.append(sample_recipes[recipe_idx])

                for recipe in assigned_recipes:
                    try:
                        cursor.execute('''
                            INSERT INTO recipes (userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (user_id, *recipe))
                        print(f"  ✅ 为用户 {user_id} 添加菜品: {recipe[0]}")
                    except Exception as e:
                        print(f"  ❌ 为用户 {user_id} 添加菜品失败 {recipe[0]}: {e}")

            print("✅ 示例菜品数据添加完成")

            # 添加一些测试帖子数据
            print("正在添加测试帖子数据...")

            test_posts = [
                (1, "今天做了超级好吃的麻婆豆腐，大家快来试试！", "2024-12-30 10:00:00"),
                (2, "分享我的糖醋里脊做法，酸甜可口！", "2024-12-30 11:00:00"),
                (3, "酸辣土豆丝超级下饭，推荐给大家", "2024-12-30 12:00:00"),
                (4, "白切鸡的做法分享，清淡又美味", "2024-12-30 13:00:00"),
            ]

            post_ids = []
            for user_id, content, created_at in test_posts:
                try:
                    cursor.execute('''
                        INSERT INTO posts (userId, content, createdAt)
                        VALUES (?, ?, ?)
                    ''', (user_id, content, created_at))
                    post_id = cursor.lastrowid
                    post_ids.append((post_id, user_id))
                    print(f"  ✅ 添加帖子: {content[:20]}... (ID: {post_id})")
                except Exception as e:
                    print(f"  ❌ 添加帖子失败: {e}")

            # 为帖子添加菜品关联
            print("正在添加帖子菜品关联...")
            for post_id, user_id in post_ids:
                try:
                    # 为每个帖子关联1-2个菜品
                    cursor.execute('SELECT id, name FROM recipes WHERE userId = ? LIMIT 2', (user_id,))
                    user_recipes = cursor.fetchall()

                    for recipe in user_recipes:
                        cursor.execute('''
                            INSERT INTO post_recipes (postId, recipeId, userId)
                            VALUES (?, ?, ?)
                        ''', (post_id, recipe[0], user_id))  # recipe[0]是id, recipe[1]是name
                        print(f"  ✅ 为帖子 {post_id} 关联菜品: {recipe[1]}")

                except Exception as e:
                    print(f"  ❌ 添加帖子菜品关联失败: {e}")

            # 添加一些评论数据
            print("正在添加测试评论数据...")
            test_comments = [
                (1, 2, "看起来好好吃！", "2024-12-30 10:30:00"),
                (1, 3, "做法是什么？", "2024-12-30 10:45:00"),
                (2, 1, "谢谢分享！", "2024-12-30 11:30:00"),
                (3, 4, "下次试试", "2024-12-30 12:30:00"),
            ]

            for post_id, user_id, content, created_at in test_comments:
                try:
                    cursor.execute('''
                        INSERT INTO comments (postId, userId, content, createdAt)
                        VALUES (?, ?, ?, ?)
                    ''', (post_id, user_id, content, created_at))
                    print(f"  ✅ 添加评论: {content}")
                except Exception as e:
                    print(f"  ❌ 添加评论失败: {e}")

            # 添加一些点赞数据
            print("正在添加测试点赞数据...")
            test_likes = [
                (2, 1, None),  # 用户2给帖子1点赞
                (3, 1, None),  # 用户3给帖子1点赞
                (1, 2, None),  # 用户1给帖子2点赞
                (4, 3, None),  # 用户4给帖子3点赞
                (1, None, 1),  # 用户1给评论1点赞
            ]

            for user_id, post_id, comment_id in test_likes:
                try:
                    cursor.execute('''
                        INSERT INTO likes (userId, postId, commentId)
                        VALUES (?, ?, ?)
                    ''', (user_id, post_id, comment_id))
                    target = f"帖子{post_id}" if post_id else f"评论{comment_id}"
                    print(f"  ✅ 用户{user_id}给{target}点赞")
                except Exception as e:
                    print(f"  ❌ 添加点赞失败: {e}")

            print("✅ 测试社区数据添加完成")
        else:
            print("ℹ️  没有用户数据，跳过添加示例菜品")

        conn.commit()
        conn.close()
        print("✅ 主数据库初始化成功！")
        return True

    except Exception as e:
        print(f"❌ 主数据库初始化失败: {e}")
        return False

def init_user_db(user_id):
    """为用户初始化个人数据库"""
    user_db_file = os.path.join(BASE_DIR, f'user_{user_id}.db')
    print(f"正在初始化用户数据库: {user_db_file}")

    try:
        # 连接数据库
        conn = sqlite3.connect(user_db_file)
        cursor = conn.cursor()

        # 创建菜品表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                name TEXT NOT NULL,
                cuisine TEXT NOT NULL,
                taste TEXT NOT NULL,
                ingredients TEXT NOT NULL,
                cookTime INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                nutrition TEXT NOT NULL,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # 创建触发器
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_recipes_timestamp
            AFTER UPDATE ON recipes
            BEGIN
                UPDATE recipes SET updatedAt = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END
        ''')

        # 创建用户偏好表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL UNIQUE,
                tastePreference TEXT,
                cuisinePreference TEXT,
                healthGoal TEXT,
                fitnessGoal TEXT,
                dietaryHabits TEXT,
                avoidIngredients TEXT,
                createdAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                updatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # 创建触发器
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_user_preferences_timestamp
            AFTER UPDATE ON user_preferences
            BEGIN
                UPDATE user_preferences SET updatedAt = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END
        ''')

        # 创建历史记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userId INTEGER NOT NULL,
                recipeId INTEGER NOT NULL,
                chooseTime DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (userId) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (recipeId) REFERENCES recipes(id) ON DELETE CASCADE
            )
        ''')

        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_userId ON user_history (userId)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_chooseTime ON user_history (chooseTime)')

        # 创建用户菜单历史表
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

        # 插入初始菜品数据
        initial_recipes = [
            ('麻婆豆腐', '川菜', '麻辣', '["豆腐", "牛肉末", "豆瓣酱", "花椒", "葱", "姜", "蒜"]', 20, '中等', '{"calorie": 180, "protein": 12, "fat": 8, "carbohydrate": 15}'),
            ('宫保鸡丁', '川菜', '麻辣', '["鸡胸肉", "花生", "干辣椒", "花椒", "葱", "姜", "蒜"]', 25, '中等', '{"calorie": 250, "protein": 25, "fat": 10, "carbohydrate": 18}'),
            ('清蒸鲈鱼', '粤菜', '清淡', '["鲈鱼", "葱", "姜", "蒸鱼豉油"]', 15, '简单', '{"calorie": 150, "protein": 20, "fat": 5, "carbohydrate": 2}'),
            ('白切鸡', '粤菜', '清淡', '["鸡", "姜", "葱", "蒜"]', 30, '简单', '{"calorie": 200, "protein": 22, "fat": 8, "carbohydrate": 3}'),
            ('糖醋里脊', '鲁菜', '酸甜', '["猪里脊", "鸡蛋", "面粉", "糖", "醋", "番茄酱"]', 30, '中等', '{"calorie": 280, "protein": 18, "fat": 12, "carbohydrate": 25}'),
            ('西红柿鸡蛋', '家常菜', '清淡', '["西红柿", "鸡蛋", "葱", "糖", "盐"]', 10, '简单', '{"calorie": 120, "protein": 8, "fat": 6, "carbohydrate": 10}'),
            ('蒜蓉西兰花', '家常菜', '清淡', '["西兰花", "蒜", "盐", "油"]', 8, '简单', '{"calorie": 50, "protein": 4, "fat": 2, "carbohydrate": 6}'),
            ('红烧肉', '家常菜', '咸鲜', '["五花肉", "冰糖", "生抽", "老抽", "料酒", "葱", "姜"]', 60, '中等', '{"calorie": 350, "protein": 15, "fat": 25, "carbohydrate": 12}'),
            ('酸辣土豆丝', '川菜', '酸辣', '["土豆", "干辣椒", "醋", "花椒", "葱"]', 10, '简单', '{"calorie": 100, "protein": 2, "fat": 3, "carbohydrate": 18}'),
            ('水煮鱼', '川菜', '麻辣', '["鱼片", "豆芽", "干辣椒", "花椒", "豆瓣酱", "葱", "姜", "蒜"]', 30, '困难', '{"calorie": 220, "protein": 22, "fat": 10, "carbohydrate": 8}'),
            ('蒸蛋羹', '家常菜', '清淡', '["鸡蛋", "水", "盐", "香油"]', 10, '简单', '{"calorie": 80, "protein": 6, "fat": 5, "carbohydrate": 2}'),
            ('凉拌黄瓜', '家常菜', '清淡', '["黄瓜", "蒜", "醋", "香油", "盐"]', 5, '简单', '{"calorie": 30, "protein": 1, "fat": 1, "carbohydrate": 4}'),
        ]

        for recipe in initial_recipes:
            cursor.execute('''
                INSERT INTO recipes (userId, name, cuisine, taste, ingredients, cookTime, difficulty, nutrition)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, *recipe))

        conn.commit()
        conn.close()
        print(f"✅ 用户数据库初始化成功: {user_db_file}")
        return True

    except Exception as e:
        print(f"❌ 用户数据库初始化失败: {e}")
        return False

def get_db_connection(user_id=None):
    """
    获取数据库连接
    :param user_id: 用户ID，如果为None则连接主数据库
    :return: 数据库连接对象
    """
    if user_id is None:
        # 主数据库
        db_file = MAIN_DB_FILE
    else:
        # 用户数据库
        db_file = os.path.join(BASE_DIR, f'user_{user_id}.db')

    try:
        connection = sqlite3.connect(db_file)
        # 设置 row_factory 以返回字典类型的行
        connection.row_factory = lambda cursor, row: {
            col[0]: row[idx] for idx, col in enumerate(cursor.description)
        }
        return connection
    except Exception as e:
        print(f'数据库连接错误: {e}')
        raise

if __name__ == '__main__':
    import sys

    # 检查命令行参数
    if len(sys.argv) > 1:
        choice = sys.argv[1]
    else:
        # 默认初始化主数据库
        choice = '1'

    if choice == '1':
        # 初始化主数据库
        if os.path.exists(MAIN_DB_FILE):
            print(f"主数据库文件 {MAIN_DB_FILE} 已存在，跳过初始化")
        else:
            init_main_db()

    elif choice == '2':
        # 初始化用户数据库
        if len(sys.argv) > 2:
            user_id = sys.argv[2]
        else:
            print("请提供用户ID")
            exit(1)

        if not user_id:
            print("用户ID不能为空")
            exit(1)

        init_user_db(user_id)

    elif choice == '3':
        # 初始化所有
        if os.path.exists(MAIN_DB_FILE):
            print(f"主数据库文件 {MAIN_DB_FILE} 已存在，将覆盖...")
            os.remove(MAIN_DB_FILE)
            print("已删除旧主数据库文件。")

        if init_main_db():
            print("\n主数据库初始化完成！")
            print("现在可以开始注册用户了。")

    else:
        print("无效选择")

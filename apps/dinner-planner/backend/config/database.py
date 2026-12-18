"""
数据库连接配置
使用 sqlite3 连接 SQLite 数据库
支持多用户数据库隔离
"""

import sqlite3
import os
from dotenv import load_dotenv

# 确保从 backend 目录加载 .env 文件
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
try:
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        # 如果找不到，尝试当前目录
        load_dotenv()
except Exception as e:
    # 如果加载.env文件失败，继续运行（不强制要求）
    print(f'警告: 无法加载环境变量文件: {e}')
    pass

# 数据库文件路径
# 使用当前文件所在目录的父目录作为BASE_DIR，确保路径正确
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))  # config目录
BACKEND_DIR = os.path.dirname(CURRENT_DIR)  # backend目录
BASE_DIR = BACKEND_DIR  # backend目录
MAIN_DB_FILE = os.path.join(BASE_DIR, 'main.db')  # 主数据库（用户信息）

def get_db_connection(user_id=None):
    """
    获取数据库连接
    :param user_id: 用户ID，如果为None则使用主数据库
    :return: 数据库连接对象
    """
    if user_id is None:
        # 主数据库（用户信息）
        db_file = MAIN_DB_FILE
    else:
        # 用户数据库（菜品数据）
        db_file = os.path.join(BASE_DIR, f'user_{user_id}.db')

    try:
        connection = sqlite3.connect(db_file)
        # 设置 row_factory 以返回字典类型的行
        connection.row_factory = dict_factory
        return connection
    except Exception as e:
        print(f'数据库连接错误: {e}')
        raise

def dict_factory(cursor, row):
    """
    将 SQLite 行转换为字典
    """
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def init_user_database(user_id):
    """
    初始化用户的数据库
    :param user_id: 用户ID
    """
    from init_sqlite_db import init_user_db
    return init_user_db(user_id)

def execute_query(sql, params=None, user_id=None):
    """
    执行查询
    :param sql: SQL 语句
    :param params: 参数元组或列表
    :param user_id: 用户ID（可选）
    :return: 查询结果列表
    """
    connection = get_db_connection(user_id)
    try:
        # 将 MySQL 的 %s 占位符转换为 SQLite 的 ?
        sql = sql.replace('%s', '?')

        with connection:
            cursor = connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)

            # 如果是 SELECT 语句，返回结果
            if sql.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                return result
            else:
                # 对于 INSERT/UPDATE/DELETE，返回受影响的行数或 ID
                return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    except Exception as e:
        print(f'查询执行错误: {e}')
        raise
    finally:
        connection.close()

def execute_one(sql, params=None, user_id=None):
    """
    执行查询，返回单条记录
    :param sql: SQL 语句
    :param params: 参数元组或列表
    :param user_id: 用户ID（可选）
    :return: 查询结果字典或 None
    """
    connection = get_db_connection(user_id)
    try:
        # 将 MySQL 的 %s 占位符转换为 SQLite 的 ?
        sql = sql.replace('%s', '?')

        with connection:
            cursor = connection.cursor()
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            result = cursor.fetchone()
            return result
    except Exception as e:
        print(f'查询执行错误: {e}')
        raise
    finally:
        connection.close()

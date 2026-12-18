"""
服务器启动文件
用于生产环境启动（使用 gunicorn 等 WSGI 服务器）
"""

from app import app

if __name__ == '__main__':
    import os
    port = int(os.getenv('PORT', 3000))
    app.run(host='127.0.0.1', port=port, debug=False)

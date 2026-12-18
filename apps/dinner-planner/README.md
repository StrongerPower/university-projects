[返回项目目录](../../README.md)　/　桌面、Web 与交互原型

# 今晚吃什么 · 菜谱与用餐决策

按口味和饮食偏好挑选菜品，安排一日用餐，并在社区分享和管理菜谱。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 应用项目 | Vue 3 · Vite · Flask · SQLite | [backend/app.py](backend/app.py) |

## 用户端

[Flask 接口](backend/app.py) 连接主库和用户独立数据库。[推荐服务](backend/services/recommendation_service.py) 与 [AI 推荐](backend/services/deepseek_service.py) 分开。先使用普通菜谱功能，无需模型密钥。

在第一个终端启动后端，在第二个终端从本目录启动前端。前端的 /api 代理转发到本机 3000 端口。

~~~sh
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python init_sqlite_db.py
python app.py
~~~

~~~sh
cd frontend
npm ci
npm run dev
~~~

打开 [用户端](http://localhost:5173)，用虚构的昵称和一次性密码注册，再创建菜谱。需要模型功能时，将 backend/.env.example 复制为 backend/.env，在本机填入服务配置。模型请求会将相应输入发往外部服务。

## 管理端

在已激活上述 Python 环境的终端执行下列命令。管理员用户名为 admin。另开终端，在 admin/frontend 中执行 npm ci 和 npm run dev，打开 [管理界面](http://localhost:3001)。管理 API 使用 8080 端口。

~~~sh
cd admin
read -r -s DINNER_ADMIN_PASSWORD
export DINNER_ADMIN_PASSWORD
python admin_app.py
~~~

开发模式通过 Vite 代理访问 API。使用端和管理端可分别在不同浏览器配置文件中试用，避免本地会话相互影响。原型的普通用户口令保存在本地 SQLite 中，仅适合隔离环境和测试数据。未携带历史登录信息、Cookie、数据库和调试脚本。

## 归档核对

前台和管理端构建通过。空库注册、用户登录、会话查询、后台登录与用户列表测试通过。

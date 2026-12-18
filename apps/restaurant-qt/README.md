[返回项目目录](../../README.md)　/　桌面、Web 与交互原型

# 餐厅餐位预约与点餐

从预约登记、电话查询到点餐和结算，用多个窗口维护用户、预约与菜品。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 应用项目 | C++17 · Qt Widgets · Qt SQL · SQLite | [untitled.pro](untitled.pro) |

## 打开工程

用 Qt Creator 打开 [untitled.pro](untitled.pro)，选择带 Widgets、SQL 和 QSQLITE 驱动的桌面套件，执行 qmake 后构建。也可从已载入 Qt 环境的终端执行以下命令。

~~~sh
mkdir build
cd build
qmake ../untitled.pro
make
~~~

[main.cpp](main.cpp) 在运行目录中建立 Login.db。通过 [预约窗口](reservation.cpp) 提交模拟姓名、电话和时间，再从 [查询窗口](search.cpp) 查找。菜品维护和订单处理分别位于 [foodadmin.cpp](foodadmin.cpp) 和 [food.cpp](food.cpp)。

如需管理员入口，请在运行环境中设置 RESTAURANT_ADMIN_PASSWORD，用户名为 admin。原型使用字符串拼接查询，限本机演示，请勿录入真实顾客资料或常用密码。

## 归档核对

检查了工程清单和 8 份 UI XML，未在 Qt 中构建。

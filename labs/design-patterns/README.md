[返回项目目录](../../README.md)　/　课程实验与练习

# C++ 设计模式三个案例

从实验报告恢复点餐工厂、目录树和播放列表三个可独立运行的程序。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | C++17 · 工厂 · 组合 · 迭代器 | [factory.cpp](factory.cpp) |

## 执行

~~~sh
c++ -std=c++17 factory.cpp -o factory && ./factory
c++ -std=c++17 composite.cpp -o composite && ./composite
c++ -std=c++17 iterator.cpp -o iterator && ./iterator
~~~

[工厂案例](factory.cpp) 用菜品类型选择具体对象。[组合案例](composite.cpp) 用相同接口递归显示文件与目录。[迭代器案例](iterator.cpp) 将歌曲存储与顺序遍历分离。每个文件都有独立 main，不能同时链接到同一个可执行程序中。

## 归档核对

三份代码均编译并运行通过，原文档未上传。

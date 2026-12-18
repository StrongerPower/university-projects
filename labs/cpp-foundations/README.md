[返回项目目录](../../README.md)　/　课程实验与练习

# C++ 数据结构、算法与图形练习

把七个单文件练习按知识点合并，涵盖邻接表、链表反转、快排、调度、多态及两份 GLUT 图形程序。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 练习合集 | C++17 · 链表 · 图 · 排序 · GLUT | [graph.cpp](graph.cpp) |

## 选择一个入口

每个程序有自己的 main。图的顶点编号从 1 开始。下面构造一条从 1 经 2 到 3 的无向路径，查询顶点 2 的度数和边 1–2。

~~~sh
c++ -std=c++17 graph.cpp -o graph
printf '0\n3 2\n1 2\n2 3\n2\n1 2\n' | ./graph
c++ -std=c++17 list.cpp -o list
printf '1 2 3\n' | ./list
~~~

[quicksort.cpp](quicksort.cpp) 与 [schedule.cpp](schedule.cpp) 先读数量再读数组。前者打印排序结果和计时，后者按时长升序计算累计完成时间的均值。[polymorphism.cpp](polymorphism.cpp) 演示员工报表和三角形面积。macOS 上可用下列参数编译图形练习。

~~~sh
c++ -std=c++17 glut-circle.cpp -framework GLUT -framework OpenGL -o circle
c++ -std=c++17 glut-shapes.cpp -framework GLUT -framework OpenGL -o shapes
~~~

## 归档核对

七个文件均已编译。五个终端示例运行通过，两个 GLUT 窗口未启动。

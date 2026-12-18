[返回项目目录](../../README.md)　/　课程实验与练习

# Linux 内核模块入门

实现最小模块的初始化和退出回调，用内核日志记录生命周期。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | C · Kbuild | [hello.c](hello.c) |

## 构建

在装有匹配当前内核版本的开发头文件和构建工具的 Linux 实验环境中进入本目录。

~~~sh
make
modinfo hello.ko
make clean
~~~

[Makefile](Makefile) 通过当前内核的 build 目录调用 Kbuild。[hello.c](hello.c) 注册 hello_init 和 hello_exit 两个回调。只查看模块元信息无需将它装入内核。仓库仅保留这个实验的源文件和 Makefile。

## 归档核对

检查了模块源文件和 Makefile，macOS 环境未构建或加载内核模块。

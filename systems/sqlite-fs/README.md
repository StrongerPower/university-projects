[返回项目目录](../../README.md)　/　系统与编译原理

# 多用户文件系统模拟器

在命令行模拟目录树、用户、读写权限和打开状态，使用 SQLite 持久化节点及内容。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 系统项目 | C · SQLite · inode | [main.c](main.c) |

## 两次启动验证

需要 C 编译器及 SQLite 开发库。程序在当前目录写入 fs.db，演示请使用空目录。

~~~sh
cc -std=c11 main.c -lsqlite3 -o fs
printf 'pwd\nmkdir docs\ncd docs\ntouch journal\nls\nexit\n' | ./fs
printf 'tree\nexit\n' | ./fs
~~~

第二次输出应包含 docs 和 journal。输入 help 查看命令。可以继续试验 useradd、su、chmod、open、read、write、close 和 stat。

[main.c](main.c) 把节点关系、inode 元数据和内容拆表保存。整理时修正空数据库首次启动没有根目录的问题，并在输入结束时退出。fs_init 会重建模拟库。该程序只处理模拟目录和本地测试数据。

## 归档核对

编译通过。在空库创建目录和文件后退出，第二次运行 tree 能读取上次的文件。

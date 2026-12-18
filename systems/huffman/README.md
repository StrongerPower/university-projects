[返回项目目录](../../README.md)　/　系统与编译原理

# 霍夫曼编解码器

从字符频率建立编码树，保存树结构，并在独立操作中编码和解码文本。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 系统项目 | C++ · 最小堆 · 二叉树 | [main.cpp](main.cpp) |

## 运行样例

在本目录编译，使用 [频率表](freq.txt) 和 [输入文本](sample.txt)。交互菜单只接受文件主名，程序自动附加 .txt。下列输入依次建树、编码、解码并退出。

~~~sh
c++ -std=c++17 main.cpp -o codec
printf '1\nfreq\ntree\n2\ntree\nsample\nencoded\n3\ntree\nencoded\ndecoded\n0\n' | ./codec
cmp sample.txt decoded.txt
~~~

[main.cpp](main.cpp) 以最小堆选择两个低频结点。树结构写入 tree.txt，编码结果以文本 0 和 1 写入 encoded.txt。样例通过时 cmp 无输出。原绝对路径已改为当前目录。字符表为 128 项，适合短 ASCII 文本，不能直接处理多字节中文或大型文件。

## 归档核对

已编译，并用 ABACABAD 完成逐字节一致的编解码往返。

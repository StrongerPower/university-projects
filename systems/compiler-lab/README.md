[返回项目目录](../../README.md)　/　系统与编译原理

# 词法扫描与 LL(1) 预测分析

包含词法扫描器和独立的预测分析器，可查看词法单元、FIRST 与 FOLLOW 集和分析栈变化。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 系统项目 | Flex · C · C++17 | [parser.cpp](parser.cpp) |

## 分别运行两个实验

~~~sh
flex -o lexer.c lexer.l
cc lexer.c -o lexer
printf 'int sample := 3;\n' | ./lexer
c++ -std=c++17 parser.cpp -o parser
./parser
~~~

[词法规则](lexer.l) 以标准输入或文件为输入。[语法分析器](parser.cpp) 读取当前目录的 [grammar2.txt](grammar2.txt)，对 main 中的空格分隔符号串进行预测分析。二者各自有独立入口。

原资料缺失文法文件，随附示例为 S→aAd 与 A→acb。成功时最后一行显示“分析成功！”。整理时修正了 UTF-8 箭头的字节偏移。符号切分仍以单字符为主，复杂文法、空产生式和多字节终结符须另行验证。

## 归档核对

Flex 扫描示例通过。预测分析程序编译并接受样例输入 a a c b d。

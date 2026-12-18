[返回项目目录](../../README.md)　/　课程实验与练习

# 几何类和电话号码单元测试

对圆与点的状态、几何计算和电话号码格式做等价类与边界测试。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | Java 23 · Maven · JUnit 4 / 5 | [phone/src/test/java/PhoneValidatorTest.java](phone/src/test/java/PhoneValidatorTest.java) |

## 分别运行

使用 JDK 23 和 Maven。两套测试的 JUnit 版本不同，分别在各自模块执行。

~~~sh
mvn -f geometry/pom.xml test
mvn -f phone/pom.xml test
~~~

[几何模块](geometry/src/) 使用 JUnit Jupiter，测试构造方法、圆心和半径等行为。[号码模块](phone/src/) 使用 JUnit 4，按长度和首位等规则判断去除分隔符后的数字串。测试号码为课堂构造的边界样例。判定规则只用于本题。

## 归档核对

历史 Surefire 报告记录电话 14 项、几何 8 项通过。本次检查了项目描述文件，未复跑 Maven。

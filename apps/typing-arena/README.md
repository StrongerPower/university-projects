[返回项目目录](../../README.md)　/　桌面、Web 与交互原型

# 单机与联机打字练习

在桌面窗口中输入屏幕单词，可切换单机和局域网比赛模式，另有成绩存储模块。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 应用项目 | Java Swing · Socket · Maven · MySQL | [src/main/java/com/Good/GameLauncher.java](src/main/java/com/Good/GameLauncher.java) |

## 运行

使用 JDK 18 或更高版本和 Maven。导入 [pom.xml](pom.xml)，以 [GameLauncher](src/main/java/com/Good/GameLauncher.java) 为主类启动。命令行也可以使用 Maven Exec 插件。

~~~sh
mvn compile
mvn exec:java -Dexec.mainClass=com.Good.GameLauncher
~~~

单机模式直接输入昵称。联机模式先在一端启动 [GameServer](src/main/java/com/Good/server/GameServer.java)，客户端填入服务地址。服务默认使用 TCP 8888。请限于可信的本地网络。

## 数据和资源

[DatabaseUtil](src/main/java/com/Good/DatabaseUtil.java) 使用 TYPING_DB_URL、TYPING_DB_USER 和 TYPING_DB_PASSWORD。启用成绩存储前创建独立的 MySQL 库，默认库名 typing_game，表名 game_db。原始数据库凭据及背景图片未发布。绘图组件提供纯色回退，也可将自备图片放到 images/bg3.jpg 与 images/bg4.jpg。

## 归档核对

两份目录内的 14 个 Java 文件逐一散列相同。检查了 Maven 描述，未在 JVM 中运行。

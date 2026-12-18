[返回项目目录](../../README.md)　/　桌面、Web 与交互原型

# Windows 控制台贪吃蛇

用 20 × 20 的网格、蛇身坐标和控制台光标实现移动、食物生成和碰撞判断。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 应用项目 | C++ · Win32 Console | [snake.cpp](snake.cpp) |

## 构建与操作

在 Visual Studio 的开发者命令提示符中执行下列命令，或新建控制台工程并加入 [snake.cpp](snake.cpp)。

~~~bat
cl /EHsc /utf-8 snake.cpp
snake.exe
~~~

菜单用 W、S 选择，回车确认。游戏中用 W、A、S、D 转向。若菜单未完整显示，请增大终端窗口。代码直接使用 windows.h、conio.h 和控制台颜色接口。排行榜和设置在这版中是预留菜单。

## 归档核对

核对了源文件和 Windows 依赖，本机未运行 Win32 程序。

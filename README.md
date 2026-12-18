# 大学项目与课程实验

2023–2026 年的编程和设计作品，按研究、应用、系统、移动端、课程实验和作品记录归类。共 24 个源码、实验或原型目录，另有 5 份作品记录。每个目录都有独立的运行说明或材料说明。

## 从这里开始

| 想了解的内容 | 建议先看 | 可以观察什么 |
| --- | --- | --- |
| 算法如何被验证 | [遥感语义分割](research/loveda-segmentation/) | 用合成张量检查标签、指标和反向梯度，再看子集对照结果 |
| 完整的用户流程 | [今晚吃什么](apps/dinner-planner/) | 从空库注册、创建菜谱到管理端查询 |
| 数据如何持久化 | [多用户文件系统](systems/sqlite-fs/) | 建立目录后重启，再读出原先的文件树 |
| 原始数据能否还原 | [霍夫曼编解码器](systems/huffman/) | 对照编码前后的样例文本，检查字节是否一致 |

## 一次运行五个离线检查

在 macOS 或 Linux 上准备 Python 3、C/C++17 编译工具、Flex 与 SQLite 开发库。在仓库根目录运行下列命令。测试在临时目录执行，不访问网络。

~~~sh
python3 scripts/check_examples.py
~~~

测试覆盖编解码往返、目录持久化、LL(1) 分析、词法扫描和主存申请。其他项目的依赖、平台和验证范围在各自的 README 中说明。各项目独立运行，部分本地 Web 服务使用相同端口。

## 目录

[视觉与数据分析](#research) · [桌面、Web 与交互原型](#apps) · [系统与编译原理](#systems) · [Android 源码](#mobile) · [课程实验与练习](#labs) · [作品记录](#cases)

<a id="research"></a>

### 视觉与数据分析（3）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [LoveDA 遥感地物语义分割](research/loveda-segmentation/) | Python · PyTorch · DeepLabV3+ | 对比不同分割头在城乡影像七类地物上的表现，提供消融训练、滑窗推理和逐图指标复核。 |
| [车牌检测与中文字符识别](research/plate-recognition/) | Python · OpenCV · YOLOv8 · PaddleOCR · Tkinter | 通过检测框、HSV 颜色与梯度筛选候选区域，合并重叠框后执行 OCR 和格式校正。 |
| [实习岗位与技能需求分析](research/internship-analysis/) | Python · Pandas · Matplotlib · Seaborn | 清洗岗位名称和薪资单位，统计类别、技能频率与平均薪资，生成图表和 Markdown 报告。 |

<a id="apps"></a>

### 桌面、Web 与交互原型（6）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [今晚吃什么 · 菜谱与用餐决策](apps/dinner-planner/) | Vue 3 · Vite · Flask · SQLite | 按口味和饮食偏好挑选菜品，安排一日用餐，并在社区分享和管理菜谱。 |
| [人力资源管理系统](apps/hr-system/) | JavaScript · Express · SQLite · Bootstrap | 管理部门、岗位、员工、试用期、调岗与离职流程。 |
| [餐厅餐位预约与点餐](apps/restaurant-qt/) | C++17 · Qt Widgets · Qt SQL · SQLite | 从预约登记、电话查询到点餐和结算，用多个窗口维护用户、预约与菜品。 |
| [单机与联机打字练习](apps/typing-arena/) | Java Swing · Socket · Maven · MySQL | 在桌面窗口中输入屏幕单词，可切换单机和局域网比赛模式，另有成绩存储模块。 |
| [Windows 控制台贪吃蛇](apps/console-snake/) | C++ · Win32 Console | 用 20 × 20 的网格、蛇身坐标和控制台光标实现移动、食物生成和碰撞判断。 |
| [大学生职业发展平台原型](apps/career-landing/) | HTML · CSS · JavaScript | 用一个响应式页面展示职业规划、实习推荐、技能评估和导师匹配的产品设想。 |

<a id="systems"></a>

### 系统与编译原理（3）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [霍夫曼编解码器](systems/huffman/) | C++ · 最小堆 · 二叉树 | 从字符频率建立编码树，保存树结构，并在独立操作中编码和解码文本。 |
| [多用户文件系统模拟器](systems/sqlite-fs/) | C · SQLite · inode | 在命令行模拟目录树、用户、读写权限和打开状态，使用 SQLite 持久化节点及内容。 |
| [词法扫描与 LL(1) 预测分析](systems/compiler-lab/) | Flex · C · C++17 | 包含词法扫描器和独立的预测分析器，可查看词法单元、FIRST 与 FOLLOW 集和分析栈变化。 |

<a id="mobile"></a>

### Android 源码（2）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [Android 温湿度监测](mobile/mqtt-monitor/) | Java · AndroidX · Eclipse Paho · Gson · MPAndroidChart | 通过 MQTT 订阅和发送温湿度消息，在 Android 页面中滚动绘制双折线。 |
| [Android 城市天气预报](mobile/weather-android/) | Java · AndroidX · Jackson · 高德天气接口 | 按城市查询天气，后台解析多日预报并用 RecyclerView 展示。 |

<a id="labs"></a>

### 课程实验与练习（10）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [主存分配与回收模拟](labs/memory-partitions/) | C++ · 最佳适应算法 | 用分区表模拟作业申请、释放、相邻空闲块合并和内存状态显示。 |
| [Linux 内核模块入门](labs/linux-module/) | C · Kbuild | 实现最小模块的初始化和退出回调，用内核日志记录生命周期。 |
| [TEC-2 指令与微程序设计](labs/tec2-microcode/) | TEC-2 · 微指令 · 寄存器传送 | 整理双字指令、访存和地址传送步骤，把寄存器操作与十六进制控制字并列记录。 |
| [Go 区块链基础实验](labs/blockchain-go/) | Go · SHA-256 · Merkle 树 | 将测试网地址编码、Merkle 包含证明和带工作量条件的内存区块链分成三个命令行示例。 |
| [动物孵化与所有权合约](labs/animal-contracts/) | Solidity 0.4.x · 合约继承 | 以虚拟动物演示所有权映射、等级条件、喂养和按地址查询。 |
| [手工灰度直方图均衡化](labs/histogram-equalization/) | Python · NumPy · OpenCV · Matplotlib | 按 256 个灰度级计算直方图和累计分布，建立映射并输出均衡结果与对照图。 |
| [Fashion-MNIST 全连接分类](labs/fashion-mnist/) | Python · PyTorch · torchvision | 把 28 × 28 灰度图展平，经两层 512 单元的 ReLU 隐藏层输出 10 类分数。 |
| [几何类和电话号码单元测试](labs/java-tests/) | Java 23 · Maven · JUnit 4 / 5 | 对圆与点的状态、几何计算和电话号码格式做等价类与边界测试。 |
| [C++ 设计模式三个案例](labs/design-patterns/) | C++17 · 工厂 · 组合 · 迭代器 | 从实验报告恢复点餐工厂、目录树和播放列表三个可独立运行的程序。 |
| [C++ 数据结构、算法与图形练习](labs/cpp-foundations/) | C++17 · 链表 · 图 · 排序 · GLUT | 把七个单文件练习按知识点合并，涵盖邻接表、链表反转、快排、调度、多态及两份 GLUT 图形程序。 |

<a id="cases"></a>

### 作品记录（5）

| 项目 | 技术 | 内容 |
| --- | --- | --- |
| [四人竞赛抢答器](cases/quiz-lockout/) | 数字电路 · Multisim · 74LS 系列 | 用主持人复位、十秒倒计时和四路锁存信号判定首位抢答者。 |
| [《深夜图书馆》交互短篇](cases/midnight-library/) | Flash · 时间轴 · 视频与交互 | 以闭馆后的图书馆为场景，用按钮选择、视频播放和分支汇合推进故事。 |
| [Android 多媒体备忘录](cases/android-memo/) | Java · SQLite · Firebase · 自定义绘图 | 记录集成文字、图片、手绘输入和云同步的笔记应用设计。 |
| [Android 新闻浏览器](cases/news-reader/) | Java · Fragment · RecyclerView | 从组合控件作业中恢复主界面布局和底部导航切换逻辑。 |
| [Packet Tracer 路由互联实验](cases/network-routing/) | Packet Tracer · VLAN · RIP · OSPF | 记录远程配置、静态路由、RIP 和 OSPF 四项网络模拟任务。 |

## 归档说明

- 该仓库以整理日期提交，各项目保留独立目录。重复副本和简短练习按主题合并，保留有代表性的源文件。
- 公开版本移除了个人信息、真实业务数据和固定凭据。模型权重、训练数据、课件、答辩材料、编译产物与 IDE 缓存不随仓库提供。
- 部分工程补充了样例、相对路径或启动入口。历史结果和本次复测分开记录。移动端源码需要恢复构建环境，作品记录中注明了哪些材料没有完整工程。
- 所有案例均为课程或研究试验。使用本地测试数据，实际应用前请重新评估输入校验、身份验证、依赖版本和配置。

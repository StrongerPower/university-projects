[返回项目目录](../../README.md)　/　作品记录

# Android 新闻浏览器

从组合控件作业中恢复主界面布局和底部导航切换逻辑。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 作品记录 | Java · Fragment · RecyclerView | [MainActivity.java](MainActivity.java) |

## 片段说明

[activity_main.xml](activity_main.xml) 定义内容容器与底部 RadioGroup。[MainActivity.java](MainActivity.java) 处理选项变化，通过 FragmentTransaction 替换首页、收藏和个人中心。原设计在首页以 TabLayout 和 ViewPager2 切换频道，列表由 RecyclerView 承载。

这两个片段来自课程报告。Java 文件缺少包声明、导入与若干 Fragment 实现。阅读时可将布局中的控件 ID 与 initViews 逐一对应，继续沿 setListeners 查看切换逻辑。此目录不能单独构建 APK。

## 归档核对

已提取并核对 Java 片段与布局 XML。缺少各内容页、适配器和完整构建配置。

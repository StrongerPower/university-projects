[返回项目目录](../../README.md)　/　Android 源码

# Android 城市天气预报

按城市查询天气，后台解析多日预报并用 RecyclerView 展示。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 移动源码 | Java · AndroidX · Jackson · 高德天气接口 | [app/src/main/java/com/example/weather/MainActivity.java](app/src/main/java/com/example/weather/MainActivity.java) |

## 恢复方式

在 Android Studio 创建 Java Views 项目，使用 com.example.weather 作为命名空间。合入 [app/src/main](app/src/main/) 并添加 AndroidX Activity、AppCompat、RecyclerView、Material 和 Jackson Databind。原压缩包未包含 Gradle Wrapper 和构建脚本。

[MainActivity](app/src/main/java/com/example/weather/MainActivity.java) 负责发出查询，[WeatherData](app/src/main/java/com/example/weather/WeatherData.java) 描述预报结果，[WeatherAdapter](app/src/main/java/com/example/weather/WeatherAdapter.java) 绑定列表。

API_KEY 在仓库中为空。联调时请通过本地配置或受控代理提供自己的服务凭据，避免把密钥写入版本库。发布时移除了原包中指向缺失备份规则文件的引用。

## 归档核对

恢复了主源集并检查 XML，接口密钥已移除，未执行 Android 构建或在线查询。

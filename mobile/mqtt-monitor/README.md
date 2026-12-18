[返回项目目录](../../README.md)　/　Android 源码

# Android 温湿度监测

通过 MQTT 订阅和发送温湿度消息，在 Android 页面中滚动绘制双折线。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 移动源码 | Java · AndroidX · Eclipse Paho · Gson · MPAndroidChart | [app/src/main/java/com/example/we/MqttActivity.java](app/src/main/java/com/example/we/MqttActivity.java) |

## 恢复方式

在 Android Studio 新建 Java Views 项目，命名空间设为 com.example.we。将本目录 [app/src/main](app/src/main/) 合入工程，配置 AndroidX Activity、AppCompat、Material、Eclipse Paho Java Client、Gson 和 MPAndroidChart。压缩包只保存了 Android 主源集。

[MqttActivity](app/src/main/java/com/example/we/MqttActivity.java) 默认指向模拟器可访问的宿主机测试代理 tcp://10.0.2.2:1883，主题 demo/sensor。原设备地址、账号、密码、主题和客户端标识均已替换。请使用隔离的测试代理。

~~~json
{"requestId":"demo","reported":{"Temperature":23.5,"Humidity":60}}
~~~

[消息结构](app/src/main/java/com/example/we/entity/TempHumidity.java) 区分大小写。原演示将接收的湿度乘以 0.9 后显示，因此示例的湿度读数为 54。若需要原始值，请检查 messageArrived 中的换算。

## 归档核对

从 ZIP 恢复 main 源集，检查了 XML。缺少原始 Gradle 工程，未连接真实设备。

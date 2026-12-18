[返回项目目录](../../README.md)　/　课程实验与练习

# Go 区块链基础实验

将测试网地址编码、Merkle 包含证明和带工作量条件的内存区块链分成三个命令行示例。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | Go · SHA-256 · Merkle 树 | [chain/main.go](chain/main.go) |

## 各自运行

安装能读取各子目录 go.mod 的 Go 工具链。依赖首次安装需要网络。

~~~sh
(cd chain && go run main.go block.go blockchain.go)
(cd merkle && go run .)
(cd address && go run .)
~~~

- [chain](chain/) 连接示例交易记录并搜索使散列十六进制前缀为 0000 的 nonce。输出时间和 nonce 会变化。
- [merkle](merkle/) 构建树、生成路径并验证叶节点。
- [address](address/) 从示例公钥数据演示测试网地址编码，无需钱包或节点。

这些实验不使用真实资金。旧客户端、钱包配置和会输出私钥的扩展示例未纳入目录。

## 归档核对

核对了三个入口和模块依赖，本机没有 Go 编译器。

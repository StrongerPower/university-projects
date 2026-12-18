[返回项目目录](../../README.md)　/　课程实验与练习

# Fashion-MNIST 全连接分类

把 28 × 28 灰度图展平，经两层 512 单元的 ReLU 隐藏层输出 10 类分数。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | Python · PyTorch · torchvision | [train.py](train.py) |

## 运行

~~~sh
python -m pip install torch torchvision
python train.py
~~~

[train.py](train.py) 通过 torchvision 下载数据到 data，批量大小为 64。使用交叉熵与 SGD，学习率为 0.001。每轮运行结束输出平均损失与准确率。脚本优先选择可用 CUDA，否则使用 CPU。原始数据文件未进入仓库。示例不自动保存模型。

## 归档核对

通过语法检查。归档中补入调用已有训练和评测函数的五轮循环，未重新训练。

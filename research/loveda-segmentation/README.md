[返回项目目录](../../README.md)　/　视觉与数据分析

# LoveDA 遥感地物语义分割

对比不同分割头在城乡影像七类地物上的表现，提供消融训练、滑窗推理和逐图指标复核。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 研究项目 | Python · PyTorch · DeepLabV3+ | [checks.py](checks.py) |

## 实验路径

[model.py](model.py) 以 ResNet 为编码器，对比 A0 至 A5、FCN、PSP 和 V3。条带上下文、多尺度权重和特征融合分别由不同开关控制。[data_metrics.py](data_metrics.py) 负责标签映射与混淆矩阵。原始掩膜中的 0 忽略，1 至 7 映射到类别 0 至 6。

~~~sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python checks.py
~~~

[checks.py](checks.py) 使用合成张量检查忽略标签、mIoU、窗口覆盖、梯度和成对增强。只跑这些检查无需影像或预训练权重。依赖文件记录原实验版本，若平台没有相应的包，可改装相互兼容的 PyTorch 与 torchvision 版本。

## 自备数据后复现子集实验

将合法取得的 Train.zip 和 Val.zip 放入 archives，准备匹配的 ResNet-101 权重。每次运行使用新的输出目录。

~~~sh
python prepare_subset.py --archives archives --out dataset
python pilot.py --data dataset --weights weights/resnet101-63fe2227.pth --out runs --variants A0 A5 --seeds 17 29 43
python audit.py --data dataset --runs runs --out audit_output
~~~

[pilot.py](pilot.py) 冻结骨干并缓存特征。[formal.py](formal.py) 另有完整训练、断点恢复和验证入口。原交付包的检查与重放工具依赖独立的实验凭证目录，仓库未随附数据、论文、权重和预测图。

## 如何读历史结果

原实验在城乡域各取 36 幅训练图、16 幅验证图。使用 ResNet-101 的三次重复子集试验中，A0 和 A5 的平均 mIoU 分别约为 15.44% 和 15.76%。按影像配对重抽样得到的差值 95% 区间约为 −0.63 至 +1.21 个百分点。区间跨过零，不能据此认定 A5 稳定优于 A0。这里报告的是小样本试验，完整数据集上的结果仍需另行验证。

## 归档核对

10 项自检通过。使用缓存的 PyTorch 2.8.0 与 torchvision 0.23.0，未重跑完整训练。

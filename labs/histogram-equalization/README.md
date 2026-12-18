[返回项目目录](../../README.md)　/　课程实验与练习

# 手工灰度直方图均衡化

按 256 个灰度级计算直方图和累计分布，建立映射并输出均衡结果与对照图。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 课程实验 | Python · NumPy · OpenCV · Matplotlib | [equalize.py](equalize.py) |

## 运行

准备自有图片并命名为 input_gray.png，放在本目录中。图片按灰度读取。

~~~sh
python -m pip install numpy opencv-python matplotlib
python equalize.py
~~~

[equalize.py](equalize.py) 逐级累加得到 CDF，映射公式为 round(255 × CDF)。打开 output_equalized.png 看新图，打开 comparison_result.png 对照像素分布。重复执行会重写这两个输出。

## 归档核对

通过 Python 语法检查，原输入图片未公开。

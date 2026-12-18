[返回项目目录](../../README.md)　/　视觉与数据分析

# 车牌检测与中文字符识别

通过检测框、HSV 颜色与梯度筛选候选区域，合并重叠框后执行 OCR 和格式校正。

| 类别 | 技术 | 阅读入口 |
| --- | --- | --- |
| 研究项目 | Python · OpenCV · YOLOv8 · PaddleOCR · Tkinter | [plate_recognition.py](plate_recognition.py) |

## 运行

在具备 Tk 和兼容 PaddlePaddle 2.x 的 Python 环境中安装 [依赖](requirements.txt)，再为本机平台安装匹配的 PyTorch 与 torchvision。

~~~sh
python -m pip install -r requirements.txt
python plate_recognition.py --demo
python plate_recognition.py --image example.jpg
~~~

不带参数时打开图形界面。使用 --camera 可从摄像头读取画面。运行时需要 yolov8n.pt 和 PaddleOCR 检测、识别及方向模型，缺少时相关库可能联网下载。

[主程序](plate_recognition.py) 中 detect_plates 合并候选区域，recognize_plate_text 读取文字，post_process_plate 做格式处理。通用检测权重无法保证车牌定位精度。请使用合成或获授权的图片。发布版保留已有模型缓存，加载失败时提示手动检查目录。

## 归档核对

Python 语法检查通过。选取较晚的 PaddleOCR 版本，未下载模型或采集图像。
